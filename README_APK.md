# APK Kaynak Paketi

Bu ZIP, uygulamayı Android APK'ya dönüştürmek için gereken kaynak dosyaları
içerir. **İçinde hazır APK yoktur** — APK oluşturmak için Linux gerekir.

## İçindekiler
- `main.py` — Kivy arayüzü: yapıştır → **Önizle** (kullanıcı, başlık, küçük
  resim) → kullanıcı **İNDİR** derse en yüksek çözünürlükte indirme.
- `buildozer.spec` — paket adı, izinler, bağımlılıklar.
- `build.sh` — Linux'ta tek komutla derleme.
- `requirements.txt` — referans.

## Derleme (Linux / Ubuntu önerilir)

```bash
unzip sosyal_medya_indirici_APK_kaynak.zip
cd apk_source
bash build.sh
```

Elde edilen dosya: `apk_source/bin/socialdownloader-1.0-debug.apk`

Telefona kurulum:
```bash
adb install bin/socialdownloader-1.0-debug.apk
```
veya APK'yı telefona aktarıp açın (Ayarlar → Bilinmeyen kaynaklardan kurulum
izni gerekebilir).

İlk derleme uzun sürer; Buildozer JDK, Android SDK ve NDK'yı otomatik indirir.

## Önemli sınırlamalar

1. **Otomatik pano indirme yok.** Android 10+ arka planda pano okumayı
   yasaklar. Arayüzde "Yapıştır" düğmesi vardır; indirme kararı tamamen
   kullanıcıdadır.
2. **ffmpeg / birleştirme.** Android'de ffmpeg komut satırı yoksa yt-dlp
   video+sesi birleştiremez. Uygulama bu durumda otomatik olarak tek formatlı
   indirmeye geçer (ses gelmeyebilir). Tam sesli birleştirme için APK'ya
   ffmpeg eklemek gerekir (ileri seviye: python-for-android `ffmpeg` recipe).
3. **Dosya konumu.** İndirilenler uygulamanın özel klasörüne
   (`user_data_dir/indirilenler`) kaydedilir.
4. **Özel içerikler.** Instagram/Facebook private gönderileri için oturum
   çerezi gerekir; masaüstündeki `config.json` mantığı bu sürümde yoktur.
5. Platformlar yapıyı değiştirdikçe `yt-dlp` güncellenmesi gerekebilir.

## Yasal uyarı
Yalnızca sahibi olduğunuz veya indirme izniniz olan içerikleri indirin.
Telif hakkı ve platform kullanım koşulları kullanıcının sorumluluğundadır.
