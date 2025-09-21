#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import time
from datetime import datetime
from abc import ABC, abstractmethod
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

class BaseScraper(ABC):
    """Base class untuk semua scraper platform"""

    def __init__(self, base_dir, output_file=None, username=None, category=None):
        self.base_dir = base_dir
        self.log_dir = os.path.join(base_dir, 'log')
        self.m3u_dir = os.path.join(base_dir, 'm3u')
        self.category_dir = os.path.join(base_dir, 'category')
        self.input_file = os.path.join(base_dir, 'urls.txt')
        self.output_file = output_file  # Optional custom output file
        self.username = username  # For issue-based naming
        self.category = category or 'general'  # Category for organizing videos

        # Concurrent processing settings
        self.max_workers = 10  # Jumlah thread untuk concurrent processing
        self.lock = threading.Lock()

        # Smart rate limiting
        self.request_count = 0
        self.last_request_time = 0
        self.adaptive_delay = 1.0  # Start with 1 second delay
        self.min_delay = 0.5
        self.max_delay = 5.0  # Lock untuk thread safety

        # Pastikan folder log, m3u, dan category ada
        os.makedirs(self.log_dir, exist_ok=True)
        os.makedirs(self.m3u_dir, exist_ok=True)
        os.makedirs(self.category_dir, exist_ok=True)

        # Timestamp untuk file log dan output
        self.timestamp = datetime.now().strftime("%Y-%m-%dT%H-%M-%S")

        # Set result file based on output_file parameter
        if self.output_file:
            self.result_file = self.output_file
        else:
            # Default behavior: merge to result.m3u
            self.result_file = os.path.join(base_dir, 'result.m3u')

    @abstractmethod
    def is_supported_url(self, url):
        """Cek apakah URL didukung oleh scraper ini"""
        pass

    @abstractmethod
    def extract_identifier(self, url):
        """Ekstrak identifier dari URL (video ID, playlist ID, channel ID, dll)"""
        pass

    @abstractmethod
    def get_video_info(self, identifier):
        """Ambil informasi video berdasarkan identifier"""
        pass

    @abstractmethod
    def get_playlist_videos(self, identifier):
        """Ambil semua video dari playlist berdasarkan identifier"""
        pass

    @abstractmethod
    def get_channel_videos(self, identifier):
        """Ambil semua video dari channel berdasarkan identifier"""
        pass

    def get_special_page_videos(self, identifier):
        """Ambil video dari special pages (trending, music, etc.) - optional override"""
        return []

    def process_videos_concurrent(self, video_list, process_func):
        """Process videos concurrently using provided function"""
        videos = []

        def process_single_video(video_data):
            try:
                return process_func(video_data)
            except Exception as e:
                print(f"   ⚠️  Error processing video {video_data}: {str(e)}")
                return None

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_video = {
                executor.submit(process_single_video, video_data): video_data
                for video_data in video_list
            }

            # Process completed tasks
            completed = 0
            for future in as_completed(future_to_video):
                video_data = future_to_video[future]
                try:
                    video_info = future.result()
                    if video_info:
                        videos.append(video_info)
                    completed += 1
                    if completed % 10 == 0:  # Progress update setiap 10 video
                        print(f"   🔄 Progress: {completed}/{len(video_list)} video diproses")
                except Exception as e:
                    print(f"   ⚠️  Error processing video {video_data}: {str(e)}")

        return videos

    def save_to_category(self, results, platform_name):
        """Save videos to category folder as JSON"""
        try:
            if not results:
                return

            # Create category filename
            category_filename = f"{self.category}-{self.timestamp}.json"
            category_file_path = os.path.join(self.category_dir, category_filename)

            # Prepare category data
            category_data = {
                "category": self.category,
                "platform": platform_name,
                "timestamp": self.timestamp,
                "username": self.username,
                "source": self.input_file,
                "video_count": len(results),
                "videos": []
            }

            # Add video data
            for result in results:
                if result.get('title') and result.get('author_name') and \
                   result['title'] not in ['Unknown Title', ''] and \
                   result['author_name'] not in ['Unknown Channel', '']:
                    video_data = {
                        "title": result['title'],
                        "author_name": result['author_name'],
                        "video_url": result['video_url'],
                        "thumbnail_url": result.get('thumbnail_url', ''),
                        "platform": platform_name,
                        "scraped_at": datetime.now().isoformat()
                    }
                    category_data["videos"].append(video_data)

            # Write to JSON file
            import json
            with open(category_file_path, 'w', encoding='utf-8') as f:
                json.dump(category_data, f, indent=2, ensure_ascii=False)

            print(f"Category file saved: {category_file_path}")
            print(f"Category: {self.category}, Videos: {len(category_data['videos'])}")

        except Exception as e:
            print(f"Error saving to category: {str(e)}")

    def read_urls(self):
        """Baca URL dari file input dengan validasi yang lebih ketat"""
        urls = []
        try:
            with open(self.input_file, 'r', encoding='utf-8') as f:
                content = f.read()

                # Split berdasarkan baris baru dan proses setiap baris
                lines = content.split('\n')

                for line in lines:
                    line = line.strip()

                    # Skip baris kosong
                    if not line:
                        continue

                    # Skip komentar (dimulai dengan #)
                    if line.startswith('#'):
                        continue

                    # Skip URL yang dimulai dengan // (biasanya komentar atau referensi)
                    if line.startswith('//'):
                        continue

                    # Validasi bahwa ini adalah URL yang valid
                    if self.is_valid_url(line):
                        urls.append(line)
                    else:
                        print(f"WARNING  URL tidak valid diabaikan: {line}")

        except FileNotFoundError:
            print(f"File {self.input_file} tidak ditemukan!")
        except Exception as e:
            print(f"Error membaca file: {str(e)}")

        return urls

    def is_valid_url(self, url):
        """Validasi apakah string adalah URL yang valid"""
        import re

        # Pattern untuk URL yang valid
        url_pattern = re.compile(
            r'^https?://'  # http:// atau https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
            r'localhost|'  # localhost
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # IP address
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)

        return bool(url_pattern.match(url))

    def clear_input_file(self):
        """Kosongkan file input setelah scraping selesai"""
        try:
            with open(self.input_file, 'w', encoding='utf-8') as f:
                f.write("# Masukkan URL video di bawah ini, satu URL per baris\n")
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
                f.write("# Playlist/Channel juga didukung\n")
            print("File input telah dikosongkan.")
        except Exception as e:
            print(f"Error mengosongkan file input: {str(e)}")

    def log_urls(self, urls, platform_name):
        """Log URL yang akan di-scrape"""
        log_file = os.path.join(self.log_dir, f"url-{platform_name}-{self.timestamp}.log")
        try:
            with open(log_file, 'w', encoding='utf-8') as f:
                f.write(f"# Log URL scraping {platform_name} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"# Total URL: {len(urls)}\n\n")
                for i, url in enumerate(urls, 1):
                    f.write(f"{i}. {url}\n")
            print(f"URL log tersimpan di: {log_file}")
        except Exception as e:
            print(f"Error logging URLs: {str(e)}")

    def append_to_m3u(self, video_info, check_duplicates=True):
        """Append entry to M3U file with optional duplicate check"""
        try:
            # Check if video has valid title and channel name
            if not video_info.get('title') or not video_info.get('author_name') or \
               video_info['title'] in ['Unknown Title', ''] or \
               video_info['author_name'] in ['Unknown Channel', '']:
                # Save to failed.txt instead
                self.save_to_failed(video_info)
                print(f"WARNING: Video with missing info saved to failed.txt: {video_info['video_url']}")
                return

            # Smart duplicate detection: only check duplicates if not using custom output file
            if check_duplicates and not self.output_file:
                if self.is_url_exists_in_m3u(video_info['video_url']):
                    print(f"WARNING: Duplicate URL skipped: {video_info['video_url']}")
                    return

            # Check if URL already exists in M3U file (only if check_duplicates is True)
            if check_duplicates and self.is_url_exists_in_m3u(video_info['video_url']):
                print(f"WARNING: Duplicate URL skipped: {video_info['video_url']}")
                return

            # Initialize M3U file with header if it doesn't exist
            if not os.path.exists(self.result_file):
                with open(self.result_file, 'w', encoding='utf-8') as f:
                    f.write("#EXTM3U\n")
                    f.write(f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}\n")
                    f.write(f"# Type: Main Result File (Merged)\n")
                    f.write(f"# Source: {self.input_file}\n")
                    f.write(f"# Session ID: {self.timestamp}\n")
                    f.write("\n")

            # Escape special characters for M3U
            title = video_info['title'].replace(',', '\\,').replace('"', '\\"')
            channel = video_info['author_name'].replace(',', '\\,').replace('"', '\\"')

            # Create M3U entry
            m3u_entry = f"""#EXTINF:-1 tvg-id="" tvg-name="{title}" tvg-logo="{video_info['thumbnail_url']}" group-title="{channel}",{title}
{video_info['video_url']}
"""

            with open(self.result_file, 'a', encoding='utf-8') as f:
                f.write(m3u_entry)

        except Exception as e:
            print(f"Error appending to M3U: {str(e)}")

    def save_to_failed(self, video_info):
        """Save video with missing info to failed folder"""
        try:
            # Create failed directory if it doesn't exist
            failed_dir = os.path.join(self.base_dir, 'failed')
            os.makedirs(failed_dir, exist_ok=True)

            failed_file = os.path.join(failed_dir, f'failed-{self.timestamp}.log')

            # Create header if file doesn't exist
            if not os.path.exists(failed_file):
                with open(failed_file, 'w', encoding='utf-8') as f:
                    f.write(f"# Failed Videos - {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}\n")
                    f.write(f"# Videos with missing title or channel information\n")
                    f.write(f"# Session ID: {self.timestamp}\n")
                    f.write("\n")

            # Append failed video info
            with open(failed_file, 'a', encoding='utf-8') as f:
                f.write(f"# {video_info['video_url']}\n")
                f.write(f"# Title: {video_info.get('title', 'N/A')}\n")
                f.write(f"# Channel: {video_info.get('author_name', 'N/A')}\n")
                f.write(f"# Thumbnail: {video_info.get('thumbnail_url', 'N/A')}\n")
                f.write(f"# Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}\n")
                f.write("\n")

        except Exception as e:
            print(f"Error saving to failed log: {str(e)}")

    def is_url_exists_in_m3u(self, video_url):
        """Check if URL already exists in M3U file"""
        try:
            if not os.path.exists(self.result_file):
                return False

            with open(self.result_file, 'r', encoding='utf-8') as f:
                content = f.read()
                return video_url in content
        except Exception as e:
            print(f"Error checking URL existence: {str(e)}")
            return False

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
                            print(f"WARNING: Removing duplicate URL: {url_line}")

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

            print(f"SUCCESS: Cleaned duplicates from M3U file")

        except Exception as e:
            print(f"Error cleaning duplicates from M3U: {str(e)}")

    def generate_separate_m3u_files(self, results, platform_name):
        """Generate separate M3U files in m3u folder"""
        try:
            # Generate new-<timestamp>.m3u (current session only)
            new_filename = f"new-{self.timestamp}.m3u"
            if self.username:
                new_filename = f"new-{self.timestamp}-{self.username}.m3u"

            new_file_path = os.path.join(self.m3u_dir, new_filename)

            with open(new_file_path, 'w', encoding='utf-8') as f:
                # Write header information
                f.write("#EXTM3U\n")
                f.write(f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S UTC')}\n")
                f.write(f"# Platform: {platform_name}\n")
                f.write(f"# Videos: {len(results)}\n")

                if self.username:
                    f.write(f"# Generated from GitHub Issue by: {self.username}\n")
                    f.write(f"# Issue-based processing\n")
                else:
                    f.write(f"# Generated from local processing\n")

                f.write(f"# Source: {self.input_file}\n")
                f.write(f"# Session ID: {self.timestamp}\n")
                f.write("\n")

                for result in results:
                    # Only include videos with valid title and channel
                    if result.get('title') and result.get('author_name') and \
                       result['title'] not in ['Unknown Title', ''] and \
                       result['author_name'] not in ['Unknown Channel', '']:
                        title = result['title'].replace(',', '\\,').replace('"', '\\"')
                        channel = result['author_name'].replace(',', '\\,').replace('"', '\\"')
                        m3u_entry = f"""#EXTINF:-1 tvg-id="" tvg-name="{title}" tvg-logo="{result['thumbnail_url']}" group-title="{channel}",{title}
{result['video_url']}
"""
                        f.write(m3u_entry)

            print(f"New session M3U saved: {new_file_path}")

        except Exception as e:
            print(f"Error generating separate M3U files: {str(e)}")

    def log_results(self, results, platform_name):
        """Log hasil scraping"""
        log_file = os.path.join(self.log_dir, f"res-{platform_name}-{self.timestamp}.log")
        try:
            with open(log_file, 'w', encoding='utf-8') as f:
                f.write(f"# Log hasil scraping {platform_name} - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"# Total berhasil: {len(results)}\n\n")

                for i, result in enumerate(results, 1):
                    f.write(f"{i}. {result['title']} - {result['author_name']}\n")
                    f.write(f"   URL: {result['video_url']}\n")
                    f.write(f"   Thumbnail: {result['thumbnail_url']}\n\n")

            print(f"Hasil log tersimpan di: {log_file}")
        except Exception as e:
            print(f"Error logging results: {str(e)}")

    def generate_html_output(self, results, platform_name):
        """Generate HTML output dengan data scraping"""
        html_file = os.path.join(self.base_dir, f"out-{platform_name}-{self.timestamp}.html")

        try:
            html_content = f"""<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{platform_name} Scraper Results - {self.timestamp}</title>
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
        <h1>🎥 {platform_name} Scraper Results</h1>

        <div class="stats">
            <strong>STATS Statistik:</strong><br>
            • Total video: {len(results)}<br>
            • Platform: {platform_name}<br>
            • Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}<br>
            • File M3U: result.m3u
        </div>

        <h2>PLAYLIST Daftar Video</h2>
"""

            for i, result in enumerate(results, 1):
                html_content += f"""
        <div class="video-item">
            <div class="video-title">{i}. {result['title']}</div>
            <div class="channel-name">CHANNEL Channel: {result['author_name']}</div>
            <a href="{result['video_url']}" target="_blank" class="video-url">🔗 {result['video_url']}</a>
            {f'<br><img src="{result["thumbnail_url"]}" alt="Thumbnail" class="thumbnail">' if result['thumbnail_url'] else ''}
        </div>
"""

            html_content += f"""
        <div class="timestamp">
            Generated by {platform_name} Scraper M3U - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    </div>
</body>
</html>
"""

            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(html_content)

            print(f"HTML output tersimpan di: {html_file}")

        except Exception as e:
            print(f"Error generating HTML: {str(e)}")

    def run(self, platform_name):
        """Jalankan proses scraping"""
        print(f"STARTING Memulai {platform_name} Scraper M3U...")
        print("=" * 50)

        # Baca URL dari file
        urls = self.read_urls()

        if not urls:
            print("ERROR Tidak ada URL untuk di-scrape!")
            return

        # Filter URL yang didukung oleh scraper ini
        supported_urls = [url for url in urls if self.is_supported_url(url)]

        if not supported_urls:
            print(f"ERROR Tidak ada URL {platform_name} yang didukung!")
            return

        print(f"INFO Ditemukan {len(supported_urls)} URL {platform_name} untuk di-scrape")

        # Log URL yang akan di-scrape
        self.log_urls(supported_urls, platform_name)

        # Proses setiap URL
        results = []
        successful = 0

        for i, url in enumerate(supported_urls, 1):
            print(f"\nPROCESSING Memproses {i}/{len(supported_urls)}: {url}")

            # Cek tipe URL dan proses sesuai
            identifier = self.extract_identifier(url)
            if not identifier:
                print(f"ERROR Tidak dapat mengekstrak identifier dari: {url}")
                continue

            if identifier['type'] == 'playlist':
                print(f"   PLAYLIST Playlist ID: {identifier['id']}")
                videos = self.get_playlist_videos(identifier)

                if videos:
                    print(f"   SUCCESS Berhasil mengambil {len(videos)} video dari playlist")
                    for video_info in videos:
                        # For separate output, don't check duplicates in new file
                        check_duplicates = not bool(self.output_file)
                        self.append_to_m3u(video_info, check_duplicates)
                        results.append(video_info)
                        successful += 1
                else:
                    print(f"   ERROR Tidak ada video ditemukan dalam playlist")

            elif identifier['type'] == 'channel':
                print(f"   CHANNEL Channel ID: {identifier['id']}")
                videos = self.get_channel_videos(identifier)

                if videos:
                    print(f"   SUCCESS Berhasil mengambil {len(videos)} video dari channel")
                    for video_info in videos:
                        # For separate output, don't check duplicates in new file
                        check_duplicates = not bool(self.output_file)
                        self.append_to_m3u(video_info, check_duplicates)
                        results.append(video_info)
                        successful += 1
                else:
                    print(f"   ERROR Tidak ada video ditemukan dalam channel")

            elif identifier['type'] == 'special':
                print(f"   SPECIAL Special Page: {identifier['id']}")
                videos = self.get_special_page_videos(identifier)

                if videos:
                    print(f"   SUCCESS Berhasil mengambil {len(videos)} video dari {identifier['id']}")
                    for video_info in videos:
                        # For separate output, don't check duplicates in new file
                        check_duplicates = not bool(self.output_file)
                        self.append_to_m3u(video_info, check_duplicates)
                        results.append(video_info)
                        successful += 1
                else:
                    print(f"   ERROR Tidak ada video ditemukan dalam {identifier['id']}")

            else:
                # Video tunggal
                print(f"   Video ID: {identifier['id']}")
                video_info = self.get_video_info(identifier)
                print(f"   CHANNEL Judul: {video_info['title']}")
                print(f"   👤 Channel: {video_info['author_name']}")

                # For separate output, don't check duplicates in new file
                check_duplicates = not bool(self.output_file)
                self.append_to_m3u(video_info, check_duplicates)
                results.append(video_info)
                successful += 1
                print(f"   SUCCESS Berhasil ditambahkan ke M3U")

                # Delay untuk menghindari rate limiting
                time.sleep(1)

        # Log hasil
        self.log_results(results, platform_name)

        # Generate HTML output
        self.generate_html_output(results, platform_name)

        # Generate separate M3U files
        self.generate_separate_m3u_files(results, platform_name)

        print("\n" + "=" * 50)
        print(f"COMPLETED {platform_name.upper()} SCRAPING SELESAI!")
        print(f"SUCCESS Berhasil: {successful}/{len(supported_urls)} video")
        print(f"FILE File M3U: {self.result_file}")
        print(f"STATS HTML Output: out-{platform_name}-{self.timestamp}.html")
        print(f"INFO Log URL: log/url-{platform_name}-{self.timestamp}.log")
        print(f"INFO Log Hasil: log/res-{platform_name}-{self.timestamp}.log")
        print("=" * 50)

        return results

    def run_silent(self, platform_name):
        """Jalankan proses scraping tanpa generate HTML individual"""
        print(f"STARTING Memulai {platform_name} Scraper M3U...")
        print("=" * 50)

        # Baca URL dari file
        urls = self.read_urls()

        if not urls:
            print("ERROR Tidak ada URL untuk di-scrape!")
            return []

        # Filter URL yang didukung oleh scraper ini
        supported_urls = [url for url in urls if self.is_supported_url(url)]

        if not supported_urls:
            print(f"ERROR Tidak ada URL {platform_name} yang didukung!")
            return []

        print(f"INFO Ditemukan {len(supported_urls)} URL {platform_name} untuk di-scrape")

        # Log URL yang akan di-scrape
        self.log_urls(supported_urls, platform_name)

        # Proses setiap URL
        results = []
        successful = 0

        for i, url in enumerate(supported_urls, 1):
            print(f"\nPROCESSING Memproses {i}/{len(supported_urls)}: {url}")

            # Cek tipe URL dan proses sesuai
            identifier = self.extract_identifier(url)
            if not identifier:
                print(f"ERROR Tidak dapat mengekstrak identifier dari: {url}")
                continue

            if identifier['type'] == 'playlist':
                print(f"   PLAYLIST Playlist ID: {identifier['id']}")
                videos = self.get_playlist_videos(identifier)

                if videos:
                    print(f"   SUCCESS Berhasil mengambil {len(videos)} video dari playlist")
                    for video_info in videos:
                        # For separate output, don't check duplicates in new file
                        check_duplicates = not bool(self.output_file)
                        self.append_to_m3u(video_info, check_duplicates)
                        results.append(video_info)
                        successful += 1
                else:
                    print(f"   ERROR Tidak ada video ditemukan dalam playlist")

            elif identifier['type'] == 'channel':
                print(f"   CHANNEL Channel ID: {identifier['id']}")
                videos = self.get_channel_videos(identifier)

                if videos:
                    print(f"   SUCCESS Berhasil mengambil {len(videos)} video dari channel")
                    for video_info in videos:
                        # For separate output, don't check duplicates in new file
                        check_duplicates = not bool(self.output_file)
                        self.append_to_m3u(video_info, check_duplicates)
                        results.append(video_info)
                        successful += 1
                else:
                    print(f"   ERROR Tidak ada video ditemukan dalam channel")

            elif identifier['type'] == 'special':
                print(f"   SPECIAL Special Page: {identifier['id']}")
                videos = self.get_special_page_videos(identifier)

                if videos:
                    print(f"   SUCCESS Berhasil mengambil {len(videos)} video dari {identifier['id']}")
                    for video_info in videos:
                        # For separate output, don't check duplicates in new file
                        check_duplicates = not bool(self.output_file)
                        self.append_to_m3u(video_info, check_duplicates)
                        results.append(video_info)
                        successful += 1
                else:
                    print(f"   ERROR Tidak ada video ditemukan dalam {identifier['id']}")

            else:
                # Video tunggal
                print(f"   Video ID: {identifier['id']}")
                video_info = self.get_video_info(identifier)
                print(f"   CHANNEL Judul: {video_info['title']}")
                print(f"   👤 Channel: {video_info['author_name']}")

                # For separate output, don't check duplicates in new file
                check_duplicates = not bool(self.output_file)
                self.append_to_m3u(video_info, check_duplicates)
                results.append(video_info)
                successful += 1
                print(f"   SUCCESS Berhasil ditambahkan ke M3U")

                # Delay untuk menghindari rate limiting
                time.sleep(1)

        # Log hasil
        self.log_results(results, platform_name)

        # Generate separate M3U files
        self.generate_separate_m3u_files(results, platform_name)

        # Save to category folder
        self.save_to_category(results, platform_name)

        print("\n" + "=" * 50)
        print(f"COMPLETED {platform_name.upper()} SCRAPING SELESAI!")
        print(f"SUCCESS Berhasil: {successful}/{len(supported_urls)} video")
        print(f"FILE File M3U: {self.result_file}")
        print(f"CATEGORY Category: {self.category}")
        print("=" * 50)

        return results
