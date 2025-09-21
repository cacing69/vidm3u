#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from youtube_scraper import YouTubeScraper

def main():
    """Run YouTube scraper standalone"""
    print("🎬 YouTube Scraper M3U - Standalone Runner")
    print("=" * 50)

    # Get the parent directory (youtube-scrapper-m3u)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # Initialize YouTube scraper
    scraper = YouTubeScraper(base_dir)

    # Run the scraper
    scraper.run("YouTube")

if __name__ == "__main__":
    main()
