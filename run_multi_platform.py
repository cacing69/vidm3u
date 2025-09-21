#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os

# Tambahkan current directory ke Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from scraper_manager import ScraperManager

if __name__ == "__main__":
    print("🎬 Multi-Platform Scraper M3U - Runner")
    print("=" * 50)
    
    # Cek apakah file input ada
    input_file = "urls.txt"
    if not os.path.exists(input_file):
        print(f"❌ File {input_file} tidak ditemukan!")
        print("   Silakan buat file tersebut dan masukkan URL video.")
        sys.exit(1)
    
    # Cek apakah ada URL di file
    with open(input_file, 'r', encoding='utf-8') as f:
        lines = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    
    if not lines:
        print(f"❌ File {input_file} kosong!")
        print("   Silakan masukkan URL video di file tersebut.")
        sys.exit(1)
    
    print(f"✅ Ditemukan {len(lines)} URL untuk di-scrape")
    print()
    
    # Jalankan multi-platform scraper
    manager = ScraperManager(os.path.dirname(os.path.abspath(__file__)))
    manager.run()
