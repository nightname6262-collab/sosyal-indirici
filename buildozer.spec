[app]

title = Sosyal Medya İndirici
package.name = socialdownloader
package.domain = com.example

source.dir = .
source.include_exts = py,png,jpg,jpeg,kv,atlas,json,md,txt,sh

version = 1.0
requirements = python3,kivy,yt-dlp,certifi

orientation = portrait
fullscreen = 0

android.permissions = INTERNET,WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
android.api = 35
android.minapi = 21
android.ndk = 25b

p4a.branch = develop

[buildozer]

log_level = 2
warn_on_root = 1
