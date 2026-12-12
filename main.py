# -*- coding: utf-8 -*-
"""
Android (Kivy) sürümü - Önizlemeli ve onaylı indirme.

Akış: Link yapıştır -> Önizle (kullanıcı, başlık, küçük resim) ->
kullanıcı İNDİR düğmesine basarsa en yüksek çözünürlükte indir.

APK'ya dönüştürmek için buildozer.spec dosyasına bakın.
Yasal: Yalnızca sahibi olduğunuz veya indirme izniniz olan içerikleri indirin.
"""

import json
import re
import threading
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

import yt_dlp

from kivy.app import App
from kivy.clock import Clock
from kivy.core.clipboard import Clipboard
from kivy.core.image import Image as CoreImage
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

try:
    from android.permissions import request_permissions, Permission

    request_permissions(
        [Permission.WRITE_EXTERNAL_STORAGE, Permission.READ_EXTERNAL_STORAGE]
    )
except Exception:
    # Masaüstünde test ederken android modülü bulunmaz, sorun değil.
    pass

URL_RE = re.compile(r"https?://[^\s\"'<>]+")


def sanitize(value):
    return re.sub(r"[^\w\-.]", "_", str(value))[:60] or "bilinmeyen"


class Root(BoxLayout):
    def __init__(self, user_dir, **kwargs):
        super().__init__(orientation="vertical", padding="10dp", spacing="6dp", **kwargs)
        self.user_dir = Path(user_dir)
        self.counter_path = self.user_dir / "counters.json"
        self.info = None
        self.url = None

        self.add_widget(Label(text="Sosyal Medya İndirici", size_hint_y=None, height="34dp"))

        row = BoxLayout(size_hint_y=None, height="44dp", spacing="4dp")
        self.link = TextInput(
            hint_text="Bağlantıyı yapıştır...", multiline=False
        )
        row.add_widget(self.link)
        row.add_widget(Button(text="Yapıştır", size_hint_x=None, width="95dp",
                              on_press=self.paste))
        self.add_widget(row)

        row2 = BoxLayout(size_hint_y=None, height="48dp", spacing="4dp")
        row2.add_widget(Button(text="Önizle", on_press=self.preview))
        row2.add_widget(Button(text="Tarayıcıda Aç", on_press=self.open_browser))
        row2.add_widget(Button(text="Temizle", on_press=self.clear_all))
        self.add_widget(row2)

        download_button = Button(
            text="EN YÜKSEK ÇÖZÜNÜRLÜKTE İNDİR",
            size_hint_y=None, height="52dp",
        )
        download_button.bind(on_press=self.download)
        self.add_widget(download_button)

        self.meta = Label(
            text="Bilgi için Önizle'ye basın.",
            size_hint_y=None, height="110dp",
            text_size=(None, None), halign="left", valign="top",
        )
        self.meta.bind(size=self.meta.setter("text_size"))
        self.add_widget(self.meta)

        self.thumb = Image(size_hint=(1, 0.32), allow_stretch=True, keep_ratio=True)
        self.add_widget(self.thumb)

        self.status = Label(text="Hazır.", size_hint_y=None, height="26dp")
        self.add_widget(self.status)

        scroll = ScrollView(size_hint=(1, 0.22))
        self.log_label = Label(text="", size_hint_y=None, halign="left", valign="top")
        self.log_label.bind(texture_size=self.log_label.setter("size"))
        self.log_label.bind(width=lambda inst, w: setattr(inst, "text_size", (w, None)))
        scroll.add_widget(self.log_label)
        self.add_widget(scroll)

    # -------------------------------------------------------------- yardımcı
    def log(self, message):
        Clock.schedule_once(lambda dt: self._log(str(message)), 0)

    def _log(self, message):
        self.log_label.text += message + "\n"
        self.status.text = message[:110]

    def clear_all(self, *args):
        self.link.text = ""
        self.meta.text = "Bilgi için Önizle'ye basın."
        self.thumb.texture = None
        self.info = None
        self.url = None
        self.log("Temizlendi.")

    def paste(self, *args):
        try:
            self.link.text = Clipboard.paste().strip()
            self.log("Bağlantı yapıştırıldı. Önizle'ye basın.")
        except Exception as exc:
            self.log(f"Pano okunamadı: {exc}")

    # --------------------------------------------------------------- önizleme
    def preview(self, *args):
        match = URL_RE.search(self.link.text.strip())
        if not match:
            self.log("Geçerli bir bağlantı girin.")
            return
        self.url = match.group(0)
        self.link.text = self.url
        self.info = None
        self.thumb.texture = None
        self.meta.text = "Bilgi alınıyor..."
        threading.Thread(target=self.fetch_info, args=(self.url,), daemon=True).start()

    def fetch_info(self, url):
        opts = {"quiet": True, "no_warnings": True, "noplaylist": True}
        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(url, download=False)
            if not info:
                raise RuntimeError("İçerik bilgisi alınamadı.")
            Clock.schedule_once(lambda dt: self.show_info(info), 0)
            if info.get("thumbnail"):
                self.fetch_thumb(info["thumbnail"])
        except Exception as exc:
            self.log(f"Bilgi alma hatası: {exc}")

    def show_info(self, info):
        self.info = info
        user = (
            info.get("uploader_id")
            or info.get("uploader")
            or info.get("channel")
            or "bilinmeyen"
        )
        duration = info.get("duration")
        duration_text = (
            f"{int(duration // 60)}:{int(duration % 60):02d}" if duration else "?"
        )
        self.meta.text = (
            f"Kullanıcı : {user}\n"
            f"Başlık    : {info.get('title') or '-'}\n"
            f"Süre      : {duration_text}\n"
            f"Çözünürlük: {info.get('resolution') or info.get('height') or '-'}\n"
            f"Site      : {info.get('extractor_key') or '-'}\n\n"
            "İndirme için İNDİR düğmesine basın."
        )
        self.log(f"Önizleme hazır: {user}")

    def fetch_thumb(self, url):
        try:
            request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
            data = urlopen(request, timeout=15).read()
            Clock.schedule_once(lambda dt: self.show_thumb(data), 0)
        except Exception as exc:
            self.log(f"Küçük resim alınamadı: {exc}")

    def show_thumb(self, data):
        try:
            ext = "png" if data[:8] == b"\x89PNG\r\n\x1a\n" else "jpg"
            core = CoreImage(BytesIO(data), ext=ext)
            self.thumb.texture = core.texture
            self.log("Önizleme resmi gösterildi.")
        except Exception as exc:
            self.log(f"Resim gösterilemedi: {exc}")

    def open_browser(self, *args):
        import webbrowser

        if not self.info:
            self.log("Önce Önizle'ye basın.")
            return
        webbrowser.open(self.info.get("webpage_url") or self.url)

    # ---------------------------------------------------------------- indirme
    def download(self, *args):
        if not self.info or not self.url:
            self.log("Önce Önizle'ye basın.")
            return
        threading.Thread(
            target=self.do_download, args=(self.url, self.info), daemon=True
        ).start()

    def do_download(self, url, info):
        user = sanitize(
            info.get("uploader_id")
            or info.get("uploader")
            or info.get("channel")
            or "bilinmeyen"
        )
        counters = {}
        if self.counter_path.exists():
            with open(self.counter_path, "r", encoding="utf-8") as f:
                counters = json.load(f)
        number = counters.get(user, 0) + 1

        out_dir = self.user_dir / "indirilenler"
        out_dir.mkdir(parents=True, exist_ok=True)

        base_opts = {
            "quiet": False,
            "no_warnings": False,
            "noplaylist": True,
            "outtmpl": str(out_dir / f"{user}_{number:03d}.%(ext)s"),
        }
        self.log(f"İndiriliyor: {user}_{number:03d}")

        def run(extra):
            with yt_dlp.YoutubeDL({**base_opts, **extra}) as ydl:
                ydl.download([url])

        try:
            run({"format": "bestvideo+bestaudio/best"})
            self.save_counter(counters, user, number)
            self.log("Tamamlandı.")
        except Exception as exc:
            if "ffmpeg" in str(exc).lower():
                self.log("ffmpeg yok; tek formatla tekrar deneniyor (ses olmayabilir).")
                try:
                    run({"format": "best[ext=mp4]/best"})
                    self.save_counter(counters, user, number)
                    self.log("Tamamlandı (tek format).")
                except Exception as exc2:
                    self.log(f"Hata: {exc2}")
            else:
                self.log(f"Hata: {exc}")

    def save_counter(self, counters, user, number):
        counters[user] = number
        with open(self.counter_path, "w", encoding="utf-8") as f:
            json.dump(counters, f, ensure_ascii=False)


class DownloaderApp(App):
    def build(self):
        return Root(self.user_data_dir)


if __name__ == "__main__":
    DownloaderApp().run()
