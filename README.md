# APK Derleme Rehberi (Windows 11)

Bu ZIP'in kökünde şunlar var:

```
main.py                       Kivy arayüzü (önizleme + onaylı indirme)
buildozer.spec                APK ayarları
build.sh                      Linux için derleme betiği
requirements.txt
README_APK.md                 Kısa teknik notlar
.github/workflows/build.yml   GitHub Actions (online derleme)
```

**Önemli:** Windows 11'de APK doğrudan derlenemez. Linux ortamı gerekir.
Aşağıda iki çalışan yol var.

---

## YÖNTEM 1 — Online (GitHub Actions, ücretsiz) — en kolay

1. GitHub'da ücretsiz bir hesap açın: https://github.com
2. Yeni bir **public repository** oluşturun (örneğin `sosyal-indirici`).
   *Private* repo'larda Actions dakikası sınırlı olabilir; public önerilir.
3. Bu ZIP'i çıkarın. **İçindeki tüm dosyaları** (gizli `.github` klasörü
   dahil) repository'ye yükleyin.
   - Web arayüzünde `.github` klasörünü sürükleyip bırakınca bazen
     atlanabilir. Alternatif: klasörü `git` ile yükleyin:
     ```powershell
     cd "çıkarılan_klasör"
     git init
     git add -A
     git commit -m "ilk"
     git branch -M main
     git remote add origin https://github.com/KULLANICI/sosyal-indirici.git
     git push -u origin main
     ```
4. Repository'de **Actions** sekmesine gidin → solda **APK Derle** →
   sağda **Run workflow** → yeşil düğmeye basın.
5. İş bitene kadar bekleyin (ilk derleme 20–60 dakika sürebilir).
6. İşin sayfasına girin, en altta **Artifacts** →
   `sosyal-medya-indirici-apk` dosyasını indirin.
7. ZIP içinden `.apk` dosyasını çıkarıp telefona kurun.

> **Dikkat:** "Online APK converter" siteleri (rastgele dönüştürücü
> siteleri) Kivy + yt-dlp gibi projeleri düzgün derleyemez; kodunuzu
> saklayabilir veya APK'ya zararlı yazılım ekleyebilir. Bunun yerine
> GitHub Actions'ı kullanın — kaynak kodunuz açık ve süreç şeffaf.

---

## YÖNTEM 2 — Bilgisayarınızda WSL2 ile derleme

### 2.1 Ubuntu'yu kurun

PowerShell'i **yönetici olarak** açın:

```powershell
wsl --install -d Ubuntu-22.04
```

Bilgisayarı yeniden başlatın. Ubuntu penceresi açılır; kullanıcı adı ve
şifre belirleyin.

### 2.2 ZIP'i Linux tarafına kopyalayın

PowerShell'de ZIP'in olduğu klasöre gidin ve Ubuntu kabuğunu orada açın:

```powershell
cd "E:\Mobile Master1\Yeni klasör\social_downloader"
wsl
```

Ubuntu içinde:

```bash
cp sosyal_medya_indirici_APK_kaynak.zip ~/
cd ~
unzip sosyal_medya_indirici_APK_kaynak.zip -d apk_source
cd apk_source
```

> Windows diskindeki (`/mnt/e/...`) klasörde derleme yapmayın; yavaş ve
> hata verir. `~` (Linux ev dizini) içinde çalışın.

### 2.3 Gerekli araçları kurun

```bash
sudo apt update
sudo apt install -y python3-pip openjdk-17-jdk git zip unzip \
  autoconf libtool pkg-config zlib1g-dev libncurses5-dev \
  libncursesw5-dev libtinfo6 cmake libffi-dev libssl-dev wget

python3 -m pip install --upgrade pip
python3 -m pip install --user "cython==0.29.36" buildozer
export PATH="$HOME/.local/bin:$PATH"
```

### 2.4 Derleyin

```bash
buildozer -v android debug
```

İlk derleme uzun sürer (SDK/NDK indirmeleri birkaç GB). Çıktı:

```
~/apk_source/bin/socialdownloader-1.0-debug.apk
```

### 2.5 APK'yı Windows'a geri kopyalayın

Ubuntu içinde:

```bash
cp ~/apk_source/bin/*.apk "/mnt/e/Mobile Master1/Yeni klasör/social_downloader/"
```

Sonra Windows'ta APK dosyasını telefona aktarıp açın. Kurulum için
**Bilinmeyen kaynaklardan uygulama yükleme** iznini vermeniz gerekebilir.
Alternatif: `adb install dosya.apk`.

---

## Bilinen sınırlamalar

- Android 10+ panoyu arka planda okumayı yasaklar; otomatik indirme yok,
  **Yapıştır** + **Önizle** + **İNDİR** akışı kullanılır.
- Android'de `ffmpeg` komut satırı yoksa video+ses birleştirilemez;
  uygulama otomatik tek formatlı indirmeye geçer (ses olmayabilir).
- Dosyalar uygulamanın özel `indirilenler` klasörüne kaydedilir.
- Yalnızca sahibi olduğunuz veya indirme izniniz olan içerikleri indirin.
