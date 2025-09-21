#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
from datetime import datetime

# Add utils directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from youtube_scraper import YouTubeScraper
from dailymotion_scraper import DailymotionScraper
from vimeo_scraper import VimeoScraper
from twitch_scraper import TwitchScraper
from rumble_scraper import RumbleScraper
from odysee_scraper import OdyseeScraper
from peertube_scraper import PeerTubeScraper
from niconico_scraper import NiconicoScraper
from bilibili_scraper import BilibiliScraper

class ScraperManager:
    """Manager to handle all platform scrapers"""

    def __init__(self, base_dir):
        self.base_dir = base_dir
        self.log_dir = os.path.join(base_dir, 'log')
        self.output_dir = os.path.join(base_dir, 'output')
        self.input_file = os.path.join(base_dir, 'urls.txt')
        self.result_file = os.path.join(base_dir, 'result.m3u')
        
        # Ensure log and output directories exist
        os.makedirs(self.log_dir, exist_ok=True)
        os.makedirs(self.output_dir, exist_ok=True)

        # Timestamp for log files and output
        self.timestamp = datetime.now().strftime("%Y-%m-%dT%H-%M-%S")

        # Initialize all scrapers
        self.scrapers = {
            'youtube': YouTubeScraper(base_dir),
            'dailymotion': DailymotionScraper(base_dir),
            'vimeo': VimeoScraper(base_dir),
            'twitch': TwitchScraper(base_dir),
            'rumble': RumbleScraper(base_dir),
            'odysee': OdyseeScraper(base_dir),
            'peertube': PeerTubeScraper(base_dir),
            'niconico': NiconicoScraper(base_dir),
            'bilibili': BilibiliScraper(base_dir)
        }

    def read_urls(self):
        """Read URLs from input file with stricter validation"""
        urls = []
        try:
            with open(self.input_file, 'r', encoding='utf-8') as f:
                content = f.read()

                # Split by newlines and process each line
                lines = content.split('\n')

                for line in lines:
                    line = line.strip()

                    # Skip empty lines
                    if not line:
                        continue

                    # Skip comments (starting with #)
                    if line.startswith('#'):
                        continue

                    # Skip URLs starting with // (usually comments or references)
                    if line.startswith('//'):
                        continue

                    # Validate that this is a valid URL
                    if self.is_valid_url(line):
                        urls.append(line)
                    else:
                        print(f"⚠️  Invalid URL ignored: {line}")

        except FileNotFoundError:
            print(f"File {self.input_file} not found!")
        except Exception as e:
            print(f"Error reading file: {str(e)}")

        return urls

    def is_valid_url(self, url):
        """Validate if string is a valid URL"""
        import re

        # Pattern for valid URL
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
            r'localhost|'  # localhost
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # IP address
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)

        return bool(url_pattern.match(url))

    def clear_input_file(self):
        """Clear input file after scraping is complete"""
        try:
            with open(self.input_file, 'w', encoding='utf-8') as f:
                f.write("# Enter video URLs below, one URL per line\n")
                f.write("# Support multiple platforms:\n")
                f.write("# YouTube: https://www.youtube.com/watch?v=VIDEO_ID\n")
                f.write("# Dailymotion: https://www.dailymotion.com/video/VIDEO_ID\n")
                f.write("# Vimeo: https://vimeo.com/VIDEO_ID\n")
                f.write("# Twitch: https://www.twitch.tv/videos/VIDEO_ID\n")
                f.write("# Rumble: https://rumble.com/VIDEO_ID\n")
                f.write("# Odysee: https://odysee.com/@CHANNEL/VIDEO\n")
                f.write("# PeerTube: https://peertube.fr/videos/watch/VIDEO_ID\n")
                f.write("# Niconico: https://www.nicovideo.jp/watch/VIDEO_ID\n")
                f.write("# Bilibili: https://www.bilibili.com/video/VIDEO_ID\n")
                f.write("# Playlist/Channel also supported\n")
            print("Input file has been cleared.")
        except Exception as e:
            print(f"Error clearing input file: {str(e)}")

    def log_urls(self, urls_by_platform):
        """Log URLs to be scraped for each platform"""
        for platform, urls in urls_by_platform.items():
            if urls:
                log_file = os.path.join(self.log_dir, f"url-{platform}-{self.timestamp}.log")
                try:
                    with open(log_file, 'w', encoding='utf-8') as f:
                        f.write(f"# URL scraping log {platform} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                        f.write(f"# Total URLs: {len(urls)}\n\n")
                        for i, url in enumerate(urls, 1):
                            f.write(f"{i}. {url}\n")
                    print(f"URL log saved to: {log_file}")
                except Exception as e:
                    print(f"Error logging URLs for {platform}: {str(e)}")

    def log_results(self, results_by_platform):
        """Log scraping results for each platform"""
        for platform, results in results_by_platform.items():
            if results:
                log_file = os.path.join(self.log_dir, f"res-{platform}-{self.timestamp}.log")
                try:
                    with open(log_file, 'w', encoding='utf-8') as f:
                        f.write(f"# Scraping results log {platform} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                        f.write(f"# Total successful: {len(results)}\n\n")

                        for i, result in enumerate(results, 1):
                            f.write(f"{i}. {result['title']} - {result['author_name']}\n")
                            f.write(f"   URL: {result['video_url']}\n")
                            f.write(f"   Thumbnail: {result['thumbnail_url']}\n\n")

                    print(f"Results log saved to: {log_file}")
                except Exception as e:
                    print(f"Error logging results for {platform}: {str(e)}")

    def generate_combined_html_output(self, results_by_platform):
        """Generate combined HTML output for all platforms"""
        html_file = os.path.join(self.output_dir, f"out-{self.timestamp}.html")

        # Count total videos
        total_videos = sum(len(results) for results in results_by_platform.values())

        try:
            html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Multi-Platform Scraper Results - {self.timestamp}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            text-align: center;
            margin-bottom: 30px;
        }}
        .stats {{
            background: #e3f2fd;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
        }}
        .platform-section {{
            margin: 20px 0;
            padding: 15px;
            border: 2px solid #ddd;
            border-radius: 10px;
        }}
        .platform-title {{
            font-size: 18px;
            font-weight: bold;
            color: #1976d2;
            margin-bottom: 10px;
        }}
        .video-item {{
            border: 1px solid #ddd;
            margin: 10px 0;
            padding: 15px;
            border-radius: 5px;
            background: #fafafa;
        }}
        .video-title {{
            font-weight: bold;
            color: #1976d2;
            margin-bottom: 5px;
        }}
        .channel-name {{
            color: #666;
            font-style: italic;
        }}
        .video-url {{
            color: #1976d2;
            text-decoration: none;
            font-size: 12px;
        }}
        .video-url:hover {{
            text-decoration: underline;
        }}
        .thumbnail {{
            max-width: 120px;
            max-height: 90px;
            margin: 10px 0;
            border-radius: 5px;
        }}
        .timestamp {{
            text-align: center;
            color: #666;
            font-size: 12px;
            margin-top: 30px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🎥 Multi-Platform Scraper Results</h1>

        <div class="stats">
            <strong>📊 Combined Statistics:</strong><br>
            • Total videos: {total_videos}<br>
            • Platforms: {', '.join([platform for platform, results in results_by_platform.items() if results])}<br>
            • Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br>
            • M3U File: result.m3u
        </div>
"""

            # Add section for each platform
            for platform, results in results_by_platform.items():
                if results:
                    platform_emoji = {
                        'youtube': '📺',
                        'dailymotion': '🎬',
                        'vimeo': '🎥',
                        'twitch': '🎮',
                        'rumble': '⚡',
                        'odysee': '🔮',
                        'peertube': '🌐',
                        'niconico': '🎌',
                        'bilibili': '📱'
                    }.get(platform, '📹')

                    html_content += f"""
        <div class="platform-section">
            <div class="platform-title">{platform_emoji} {platform.upper()} ({len(results)} videos)</div>
"""

                    for i, result in enumerate(results, 1):
                        html_content += f"""
            <div class="video-item">
                <div class="video-title">{i}. {result['title']}</div>
                <div class="channel-name">📺 Channel: {result['author_name']}</div>
                <a href="{result['video_url']}" target="_blank" class="video-url">🔗 {result['video_url']}</a>
                {f'<br><img src="{result["thumbnail_url"]}" alt="Thumbnail" class="thumbnail">' if result['thumbnail_url'] else ''}
            </div>
"""

                    html_content += "        </div>\n"

            html_content += f"""
        <div class="timestamp">
            Generated by Multi-Platform Scraper M3U - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    </div>
</body>
</html>
"""

            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(html_content)

            print(f"Combined HTML output saved to: {html_file}")

        except Exception as e:
            print(f"Error generating combined HTML: {str(e)}")

    def clean_duplicates_from_m3u(self):
        """Remove duplicate URLs from M3U file"""
        try:
            if not os.path.exists(self.result_file):
                return

            with open(self.result_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            # Parse M3U entries and remove duplicates
            seen_urls = set()
            clean_lines = []
            i = 0

            while i < len(lines):
                line = lines[i].strip()

                # Check if this is an EXTINF line
                if line.startswith('#EXTINF'):
                    # Get the next line which should be the URL
                    if i + 1 < len(lines):
                        url_line = lines[i + 1].strip()

                        # Check if URL is already seen
                        if url_line not in seen_urls:
                            seen_urls.add(url_line)
                            clean_lines.append(lines[i])  # EXTINF line
                            clean_lines.append(lines[i + 1])  # URL line
                        else:
                            print(f"⚠️  Removing duplicate URL: {url_line}")

                        i += 2  # Skip both EXTINF and URL lines
                    else:
                        clean_lines.append(lines[i])
                        i += 1
                else:
                    clean_lines.append(lines[i])
                    i += 1

            # Write cleaned content back to file
            with open(self.result_file, 'w', encoding='utf-8') as f:
                f.writelines(clean_lines)

            print(f"✅ Cleaned duplicates from M3U file")

        except Exception as e:
            print(f"Error cleaning duplicates from M3U: {str(e)}")

    def run(self):
        """Jalankan proses scraping untuk semua platform"""
        print("🚀 Memulai Multi-Platform Scraper M3U...")
        print("=" * 60)

        # Baca URL dari file
        urls = self.read_urls()

        if not urls:
            print("❌ Tidak ada URL untuk di-scrape!")
            return

        # Kelompokkan URL berdasarkan platform
        urls_by_platform = {}
        for platform, scraper in self.scrapers.items():
            supported_urls = [url for url in urls if scraper.is_supported_url(url)]
            if supported_urls:
                urls_by_platform[platform] = supported_urls
                print(f"📝 Ditemukan {len(supported_urls)} URL {platform}")

        if not urls_by_platform:
            print("❌ Tidak ada URL yang didukung oleh platform apapun!")
            return

        # Log URL untuk setiap platform
        self.log_urls(urls_by_platform)

        # Proses setiap platform
        results_by_platform = {}
        total_successful = 0

        for platform, scraper in self.scrapers.items():
            if platform in urls_by_platform:
                print(f"\n🔄 Memproses {platform.upper()}...")
                print("-" * 40)

                # Set URL untuk scraper ini
                scraper_urls = urls_by_platform[platform]

                # Simpan URL asli dan set URL untuk scraper
                original_urls = scraper.read_urls()
                with open(scraper.input_file, 'w', encoding='utf-8') as f:
                    for url in scraper_urls:
                        f.write(url + '\n')

                # Jalankan scraper tanpa generate HTML individual
                results = scraper.run_silent(platform)
                results_by_platform[platform] = results

                if results:
                    total_successful += len(results)
                    print(f"✅ {platform.upper()}: {len(results)} video berhasil")
                else:
                    print(f"❌ {platform.upper()}: Tidak ada video berhasil")

                # Restore URL asli
                with open(scraper.input_file, 'w', encoding='utf-8') as f:
                    for url in original_urls:
                        f.write(url + '\n')

        # Log results for each platform
        self.log_results(results_by_platform)

        # Clean duplicates from M3U file
        self.clean_duplicates_from_m3u()

        # Generate combined HTML output
        self.generate_combined_html_output(results_by_platform)

        # Clear input file
        self.clear_input_file()

        print("\n" + "=" * 60)
        print("🎉 MULTI-PLATFORM SCRAPING COMPLETED!")
        print(f"✅ Total successful: {total_successful} videos")
        print(f"📁 M3U File: {self.result_file}")
        print(f"📊 HTML Output: output/out-{self.timestamp}.html")
        print("=" * 60)

        return results_by_platform

if __name__ == "__main__":
    manager = ScraperManager(os.path.dirname(os.path.abspath(__file__)))
    manager.run()
