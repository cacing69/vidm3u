#!/bin/bash

echo "🔧 Installing YouTube Scraper M3U Dependencies..."
echo "=" * 50

# Cek apakah Python 3 terinstall
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 tidak ditemukan! Silakan install Python 3 terlebih dahulu."
    exit 1
fi

echo "✅ Python 3 ditemukan: $(python3 --version)"

# Install dependencies
echo "📦 Installing Python packages..."
pip3 install -r requirements.txt

if [ $? -eq 0 ]; then
    echo "✅ Dependencies berhasil diinstall!"
else
    echo "❌ Error installing dependencies!"
    exit 1
fi

# Buat file executable
chmod +x youtube_scraper.py
chmod +x run.py

echo ""
echo "🎉 Instalasi selesai!"
echo ""
echo "📝 Cara menggunakan:"
echo "1. Edit file youtube-urls.txt dan masukkan URL YouTube"
echo "2. Jalankan: python3 run.py"
echo ""
echo "📁 File yang akan dibuat:"
echo "• result.m3u - Playlist M3U"
echo "• out-<timestamp>.html - HTML output"
echo "• log/url-<timestamp>.log - Log URL"
echo "• log/res-<timestamp>.log - Log hasil"
