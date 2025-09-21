#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def main():
    """Run all scrapers in sequence"""
    print("🎬 All Platform Scrapers M3U - Master Runner")
    print("=" * 60)
    
    # List of all scraper runners
    scrapers = [
        ('YouTube', 'run_youtube.py'),
        ('Dailymotion', 'run_dailymotion.py'),
        ('Vimeo', 'run_vimeo.py'),
        ('Twitch', 'run_twitch.py'),
        ('Rumble', 'run_rumble.py'),
        ('Odysee', 'run_odysee.py'),
        ('PeerTube', 'run_peertube.py'),
        ('Niconico', 'run_niconico.py'),
        ('Bilibili', 'run_bilibili.py')
    ]
    
    for name, script in scrapers:
        print(f"\n🔄 Running {name} Scraper...")
        print("-" * 40)
        
        try:
            # Import and run the scraper
            module_name = script.replace('.py', '')
            module = __import__(module_name)
            module.main()
            print(f"✅ {name} scraper completed successfully")
        except Exception as e:
            print(f"❌ {name} scraper failed: {str(e)}")
    
    print("\n" + "=" * 60)
    print("🎉 All scrapers execution completed!")

if __name__ == "__main__":
    main()
