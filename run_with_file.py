#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import argparse
from datetime import datetime

# Add utils directory to path
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'utils'))

from youtube_scraper import YouTubeScraper
from dailymotion_scraper import DailymotionScraper
from vimeo_scraper import VimeoScraper
from twitch_scraper import TwitchScraper
from rumble_scraper import RumbleScraper
from odysee_scraper import OdyseeScraper
from peertube_scraper import PeerTubeScraper
from niconico_scraper import NiconicoScraper
from bilibili_scraper import BilibiliScraper

def main():
    """Run scraper with custom input file and output options"""
    parser = argparse.ArgumentParser(description='Multi-Platform Video Scraper M3U')
    parser.add_argument('--input', '-i', required=True, help='Input file containing URLs')
    parser.add_argument('--output', '-o', help='Custom output file (optional)')
    parser.add_argument('--platform', '-p', choices=['youtube', 'dailymotion', 'vimeo', 'twitch', 'rumble', 'odysee', 'peertube', 'niconico', 'bilibili', 'all'],
                       default='all', help='Platform to scrape (default: all)')
    parser.add_argument('--username', '-u', help='Username for issue-based naming')
    parser.add_argument('--category', '-c', help='Category name for organizing videos')

    args = parser.parse_args()

    # Check if input file exists
    if not os.path.exists(args.input):
        print(f"Error: Input file '{args.input}' not found!")
        return 1

    # Get base directory
    base_dir = os.path.dirname(os.path.abspath(__file__))

    # Set up output file
    output_file = None
    if args.output:
        output_file = os.path.abspath(args.output)

    # Copy input file to urls.txt
    import shutil
    shutil.copy2(args.input, os.path.join(base_dir, 'urls.txt'))
    print(f"Copied {args.input} to urls.txt")

    # Initialize scrapers
    scrapers = {
        'youtube': YouTubeScraper(base_dir, output_file, args.username, args.category),
        'dailymotion': DailymotionScraper(base_dir, output_file, args.username, args.category),
        'vimeo': VimeoScraper(base_dir, output_file, args.username, args.category),
        'twitch': TwitchScraper(base_dir, output_file, args.username, args.category),
        'rumble': RumbleScraper(base_dir, output_file, args.username, args.category),
        'odysee': OdyseeScraper(base_dir, output_file, args.username, args.category),
        'peertube': PeerTubeScraper(base_dir, output_file, args.username, args.category),
        'niconico': NiconicoScraper(base_dir, output_file, args.username, args.category),
        'bilibili': BilibiliScraper(base_dir, output_file, args.username, args.category),
    }

    if args.platform == 'all':
        # Run all scrapers
        for platform_name, scraper in scrapers.items():
            print(f"\n{'='*60}")
            print(f"Running {platform_name.upper()} scraper...")
            print(f"{'='*60}")
            scraper.run_silent(platform_name.title())
    else:
        # Run specific platform
        if args.platform in scrapers:
            scraper = scrapers[args.platform]
            print(f"\n{'='*60}")
            print(f"Running {args.platform.upper()} scraper...")
            print(f"{'='*60}")
            results = scraper.run_silent(args.platform.title())

            # Generate HTML output for individual platform
            if results:
                print(f"\nGenerating HTML output...")
                from scraper_manager import ScraperManager
                manager = ScraperManager(base_dir)
                manager.generate_combined_html_output({args.platform.title(): results})
                print(f"HTML output saved to: output/out-{manager.timestamp}.html")
        else:
            print(f"Error: Unknown platform '{args.platform}'")
            return 1

    print(f"\n{'='*60}")
    print("SCRAPING COMPLETED!")
    print(f"{'='*60}")

    return 0

if __name__ == "__main__":
    sys.exit(main())
