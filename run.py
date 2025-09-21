#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import argparse

# Add utils directory to path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'utils'))

from scraper_manager import ScraperManager

def main():
    """Run multi-platform scraper with various options"""
    parser = argparse.ArgumentParser(description='Multi-Platform Video Scraper M3U')
    parser.add_argument('--input', '-i', help='Input file containing URLs (default: urls.txt)')
    parser.add_argument('--output', '-o', help='Custom output file (optional)')
    parser.add_argument('--username', '-u', help='Username for issue-based naming')
    parser.add_argument('--platform', '-p', choices=['youtube', 'dailymotion', 'vimeo', 'twitch', 'rumble', 'odysee', 'peertube', 'niconico', 'bilibili', 'all'],
                       default='all', help='Platform to scrape (default: all)')

    args = parser.parse_args()

    # Get base directory
    base_dir = os.path.dirname(os.path.abspath(__file__))

    # Set input file
    input_file = args.input if args.input else os.path.join(base_dir, 'urls.txt')

    # Check if input file exists
    if not os.path.exists(input_file):
        print(f"Error: Input file '{input_file}' not found!")
        print("Please create urls.txt or specify --input file")
        return 1

    # Copy input file to urls.txt if different
    if input_file != os.path.join(base_dir, 'urls.txt'):
        import shutil
        shutil.copy2(input_file, os.path.join(base_dir, 'urls.txt'))
        print(f"Copied {input_file} to urls.txt")

    # Set up output file
    output_file = None
    if args.output:
        output_file = os.path.abspath(args.output)

    # Initialize scraper manager
    if args.platform == 'all':
        scraper_manager = ScraperManager(base_dir, output_file, args.username)
        scraper_manager.run()
    else:
        # Run specific platform
        from youtube_scraper import YouTubeScraper
        from dailymotion_scraper import DailymotionScraper
        from vimeo_scraper import VimeoScraper
        from twitch_scraper import TwitchScraper
        from rumble_scraper import RumbleScraper
        from odysee_scraper import OdyseeScraper
        from peertube_scraper import PeerTubeScraper
        from niconico_scraper import NiconicoScraper
        from bilibili_scraper import BilibiliScraper

        scrapers = {
            'youtube': YouTubeScraper,
            'dailymotion': DailymotionScraper,
            'vimeo': VimeoScraper,
            'twitch': TwitchScraper,
            'rumble': RumbleScraper,
            'odysee': OdyseeScraper,
            'peertube': PeerTubeScraper,
            'niconico': NiconicoScraper,
            'bilibili': BilibiliScraper,
        }

        if args.platform in scrapers:
            scraper = scrapers[args.platform](base_dir, output_file, args.username)
            scraper.run_silent(args.platform.title())
        else:
            print(f"Error: Unknown platform '{args.platform}'")
            return 1

    print(f"\n{'='*60}")
    print("SCRAPING COMPLETED!")
    print(f"{'='*60}")

    return 0

if __name__ == "__main__":
    sys.exit(main())