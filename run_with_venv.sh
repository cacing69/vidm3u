#!/bin/bash

echo "🎬 YouTube Scraper M3U - Running with Virtual Environment"
echo "=" * 60

# Cek apakah virtual environment ada
if [ ! -d "venv" ]; then
    echo "❌ Virtual environment tidak ditemukan!"
    echo "🔧 Membuat virtual environment..."
    python3 -m venv venv
    echo "📦 Installing dependencies..."
    source venv/bin/activate
    pip install -r requirements.txt
    echo "✅ Virtual environment siap!"
else
    echo "✅ Virtual environment ditemukan"
fi

# Aktifkan virtual environment dan jalankan scraper
echo "🚀 Menjalankan scraper..."
source venv/bin/activate
python3 run.py

echo ""
echo "🎉 Selesai! Cek file output di folder ini."
