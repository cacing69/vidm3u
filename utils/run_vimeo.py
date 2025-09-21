#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from vimeo_scraper import VimeoScraper

def main():
    """Run Vimeo scraper standalone"""
    print("🎬 Vimeo Scraper M3U - Standalone Runner")
    print("=" * 50)
    
    # Get the parent directory (youtube-scrapper-m3u)
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Initialize Vimeo scraper
    scraper = VimeoScraper(base_dir)
    
    # Run the scraper
    scraper.run()

if __name__ == "__main__":
    main()
