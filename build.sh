#!/usr/bin/env bash
# Linux üzerinde APK derleme yardımcı betiği.
set -e

echo "Buildozer ve Cython kuruluyor..."
python3 -m pip install --user buildozer "cython==0.29.36"

echo "APK derleniyor (ilk derleme uzun sürebilir)..."
buildozer -v android debug

echo "Bitti. APK: bin/ klasöründe."
