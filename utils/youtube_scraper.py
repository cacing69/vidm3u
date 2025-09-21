#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import time
import requests
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from base_scraper import BaseScraper

class YouTubeScraper(BaseScraper):
    """Scraper untuk YouTube"""

    def __init__(self, base_dir, output_file=None, username=None, category=None):
        super().__init__(base_dir, output_file, username, category)
        self.platform_name = "YouTube"
        self.max_workers = 10  # Jumlah thread untuk concurrent processing
        self.lock = threading.Lock()  # Lock untuk thread safety
        self.driver = None

    def setup_selenium(self):
        """Setup Selenium WebDriver dengan konfigurasi yang lebih agresif"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")  # Run in background
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
            chrome_options.add_argument("--accept-language=en-US,en;q=0.9")
            chrome_options.add_argument("--disable-extensions")
            chrome_options.add_argument("--disable-plugins")
            chrome_options.add_argument("--disable-web-security")
            chrome_options.add_argument("--allow-running-insecure-content")

            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            self.driver.set_page_load_timeout(60)
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            return True
        except Exception as e:
            print(f"Error setting up Selenium: {str(e)}")
            return False

    def close_selenium(self):
        """Close Selenium WebDriver"""
        if self.driver:
            self.driver.quit()
            self.driver = None

    def is_supported_url(self, url):
        """Cek apakah URL didukung oleh YouTube scraper"""
        return any(pattern in url for pattern in [
            'youtube.com', 'youtu.be'
        ])

    def extract_identifier(self, url):
        """Ekstrak identifier dari URL YouTube"""
        # Check for special YouTube pages (trending, etc.)
        special_page = self.extract_special_page(url)
        if special_page:
            return {'type': 'special', 'id': special_page}

        # Video ID
        video_id = self.extract_video_id(url)
        if video_id:
            return {'type': 'video', 'id': video_id}

        # Playlist ID
        playlist_id = self.extract_playlist_id(url)
        if playlist_id:
            return {'type': 'playlist', 'id': playlist_id}

        # Channel ID
        channel_id = self.extract_channel_id(url)
        if channel_id:
            return {'type': 'channel', 'id': channel_id}

        return None

    def extract_video_id(self, url):
        """Ekstrak video ID dari URL YouTube"""
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([^&\n?#]+)',
            r'youtube\.com\/v\/([^&\n?#]+)',
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None

    def extract_playlist_id(self, url):
        """Ekstrak playlist ID dari URL YouTube"""
        patterns = [
            r'list=([a-zA-Z0-9_-]+)',
            r'youtube\.com\/playlist\?list=([a-zA-Z0-9_-]+)',
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None

    def extract_channel_id(self, url):
        """Ekstrak channel ID dari URL YouTube"""
        patterns = [
            r'/@([a-zA-Z0-9_-]+)',
            r'/channel/([a-zA-Z0-9_-]+)',
            r'/c/([a-zA-Z0-9_-]+)',
            r'/user/([a-zA-Z0-9_-]+)',
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None

    def extract_special_page(self, url):
        """Ekstrak special page type dari URL YouTube (trending, music, gaming, etc.)"""
        special_pages = {
            'trending': ['/trending', '/feed/trending'],
            'music': ['/music', '/feed/music'],
            'gaming': ['/gaming', '/feed/gaming'],
            'news': ['/news', '/feed/news'],
            'sports': ['/sports', '/feed/sports'],
            'learning': ['/learning', '/feed/learning'],
            'fashion': ['/fashion', '/feed/fashion'],
            'beauty': ['/beauty', '/feed/beauty'],
            'auto': ['/auto', '/feed/auto'],
            'tech': ['/tech', '/feed/tech'],
            'science': ['/science', '/feed/science'],
            'health': ['/health', '/feed/health'],
            'travel': ['/travel', '/feed/travel'],
            'food': ['/food', '/feed/food'],
            'entertainment': ['/entertainment', '/feed/entertainment'],
            'howto': ['/howto', '/feed/howto'],
            'people': ['/people', '/feed/people'],
            'comedy': ['/comedy', '/feed/comedy'],
            'animation': ['/animation', '/feed/animation'],
            'shorts': ['/shorts', '/feed/shorts'],
            'live': ['/live', '/feed/live'],
            'subscriptions': ['/feed/subscriptions'],
            'history': ['/feed/history'],
            'library': ['/feed/library'],
            'watch_later': ['/feed/watch_later'],
        }

        for page_type, patterns in special_pages.items():
            for pattern in patterns:
                if pattern in url:
                    return page_type
        return None

    def get_video_info(self, identifier):
        """Ambil informasi video dari YouTube"""
        video_id = identifier['id']

        try:
            # Gunakan oEmbed API untuk mendapatkan info dasar
            oembed_url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={video_id}&format=json"

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }

            response = requests.get(oembed_url, headers=headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return {
                    'title': data.get('title', 'Unknown Title'),
                    'author_name': data.get('author_name', 'Unknown Channel'),
                    'thumbnail_url': data.get('thumbnail_url', ''),
                    'video_url': f"https://www.youtube.com/watch?v={video_id}"
                }

            # Fallback: coba scraping langsung
            video_url = f"https://www.youtube.com/watch?v={video_id}"
            response = requests.get(video_url, headers=headers, timeout=10)

            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')

                # Cari title
                title = "Unknown Title"
                title_tag = soup.find('title')
                if title_tag:
                    title = title_tag.get_text().replace(' - YouTube', '').strip()

                # Cari channel name
                channel_name = "Unknown Channel"
                channel_link = soup.find('link', {'itemprop': 'name'})
                if channel_link:
                    channel_name = channel_link.get('content', 'Unknown Channel')

                # Cari thumbnail
                thumbnail_url = ""
                thumbnail_meta = soup.find('meta', {'property': 'og:image'})
                if thumbnail_meta:
                    thumbnail_url = thumbnail_meta.get('content', '')

                return {
                    'title': title,
                    'author_name': channel_name,
                    'thumbnail_url': thumbnail_url,
                    'video_url': video_url
                }

        except Exception as e:
            print(f"Error getting video info for {video_id}: {str(e)}")

        return {
            'title': 'Unknown Title',
            'author_name': 'Unknown Channel',
            'thumbnail_url': '',
            'video_url': f"https://www.youtube.com/watch?v={video_id}"
        }

    def get_playlist_videos(self, identifier):
        """Ambil semua video dari playlist YouTube"""
        playlist_id = identifier['id']
        videos = []
        try:
            playlist_url = f"https://www.youtube.com/playlist?list={playlist_id}"

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            }

            print(f"   📋 Mengambil video dari playlist: {playlist_id}")

            response = requests.get(playlist_url, headers=headers, timeout=20)

            if response.status_code == 200:
                # Cari video ID menggunakan regex langsung pada HTML
                video_ids = set()

                # Pattern untuk mencari video ID dalam berbagai format
                patterns = [
                    r'"videoId":"([a-zA-Z0-9_-]{11})"',
                    r'videoId["\']?\s*:\s*["\']([a-zA-Z0-9_-]{11})',
                    r'/watch\?v=([a-zA-Z0-9_-]{11})',
                    r'data-video-id="([a-zA-Z0-9_-]{11})"',
                    r'videoId=([a-zA-Z0-9_-]{11})',
                ]

                html_content = response.text

                for pattern in patterns:
                    matches = re.findall(pattern, html_content)
                    for match in matches:
                        if len(match) == 11:  # YouTube video ID selalu 11 karakter
                            video_ids.add(match)

                print(f"   📊 Ditemukan {len(video_ids)} video dalam playlist")

                # Jika tidak ada video ditemukan, coba metode fallback
                if not video_ids:
                    print(f"   ⚠️  Mencoba metode fallback...")

                    # Cari semua string 11 karakter yang kemungkinan video ID
                    all_11_char = re.findall(r'[a-zA-Z0-9_-]{11}', html_content)

                    # Filter yang kemungkinan besar adalah video ID
                    for candidate in all_11_char:
                        # Exclude common non-video ID strings
                        if candidate not in ['description', 'playlistId', 'thumbnailUrl', 'channelId']:
                            # Cek apakah ada dalam konteks video
                            if any(keyword in html_content.lower() for keyword in ['watch?v=' + candidate, 'videoId', 'video']):
                                video_ids.add(candidate)

                    print(f"   📊 Fallback: Ditemukan {len(video_ids)} kemungkinan video ID")

                # Ambil info untuk setiap video (maksimal 20 video untuk testing)
                video_list = list(video_ids)[:20]  # Limit untuk testing

                for i, video_id in enumerate(video_list, 1):
                    print(f"   🔄 Memproses video {i}/{len(video_list)}: {video_id}")
                    video_info = self.get_video_info({'type': 'video', 'id': video_id})
                    videos.append(video_info)

                    # Delay untuk menghindari rate limiting
                    time.sleep(0.5)

            else:
                print(f"   ❌ Error mengakses playlist: {response.status_code}")
                print(f"   📄 Response content preview: {response.text[:500]}...")

        except Exception as e:
            print(f"   ❌ Error mengambil playlist videos: {str(e)}")

        return videos


    def get_channel_videos(self, identifier):
        """Ambil semua video dari channel YouTube menggunakan Selenium dengan scroll"""
        channel_id = identifier['id']
        videos = []

        try:
            print(f"   📺 Mengambil video dari channel: {channel_id}")

            # Fokus pada web scraping yang lebih agresif
            print("   🔍 Menggunakan web scraping yang lebih agresif...")

            # Setup Selenium dengan retry mechanism
            selenium_success = False
            for retry in range(3):
                try:
                    if self.setup_selenium():
                        selenium_success = True
                        break
                    else:
                        print(f"   ⚠️  Selenium setup gagal, retry {retry + 1}/3")
                        time.sleep(2)
                except Exception as e:
                    print(f"   ⚠️  Selenium setup error: {str(e)}, retry {retry + 1}/3")
                    time.sleep(2)

            if not selenium_success:
                print("   ❌ Gagal setup Selenium setelah 3 retry, fallback ke method biasa")
                return self.get_channel_videos_fallback(identifier)

            # URL channel dengan parameter untuk grid view dan berbagai sorting
            channel_urls_to_try = [
                f"https://www.youtube.com/@{channel_id}/videos?view=0&sort=dd&flow=grid",
                f"https://www.youtube.com/@{channel_id}/videos?view=0&sort=da&flow=grid",
                f"https://www.youtube.com/@{channel_id}/videos?view=0&sort=p&flow=grid",
                f"https://www.youtube.com/@{channel_id}/videos?view=0&sort=dd",
                f"https://www.youtube.com/@{channel_id}/videos?view=0&sort=da",
                f"https://www.youtube.com/@{channel_id}/videos?view=0&sort=p",
                f"https://www.youtube.com/@{channel_id}/videos?view=0",
                f"https://www.youtube.com/@{channel_id}/videos"
            ]

            # Coba multiple URL untuk mendapatkan lebih banyak video
            all_video_ids = set()

            for i, channel_url in enumerate(channel_urls_to_try):
                try:
                    print(f"   🔗 Mengakses URL {i+1}/{len(channel_urls_to_try)}: {channel_url}")

                    # Retry mechanism untuk loading page
                    page_loaded = False
                    for page_retry in range(3):
                        try:
                            self.driver.get(channel_url)

                            # Wait for page to load dengan timeout yang lebih lama
                            WebDriverWait(self.driver, 15).until(
                                EC.presence_of_element_located((By.TAG_NAME, "body"))
                            )

                            # Additional wait untuk memastikan konten dimuat
                            time.sleep(3)

                            # Cek apakah halaman benar-benar dimuat
                            if "youtube.com" in self.driver.current_url and len(self.driver.page_source) > 10000:
                                page_loaded = True
                                break
                            else:
                                print(f"   ⚠️  Page tidak lengkap, retry {page_retry + 1}/3")
                                time.sleep(2)

                        except TimeoutException:
                            print(f"   ⚠️  Timeout loading page, retry {page_retry + 1}/3")
                            time.sleep(2)
                        except Exception as e:
                            print(f"   ⚠️  Error loading page: {str(e)}, retry {page_retry + 1}/3")
                            time.sleep(2)

                    if not page_loaded:
                        print("   ❌ Gagal memuat halaman setelah 3 retry, coba URL berikutnya")
                        continue

                    print("   ✅ Halaman channel dimuat")

                except Exception as e:
                    print(f"   ❌ Error mengakses URL {channel_url}: {str(e)}")
                    continue

                # Adaptive scroll strategy dengan learning algorithm
                video_ids = set()
                last_height = self.driver.execute_script("return document.body.scrollHeight")
                scroll_attempts = 0
                max_scroll_attempts = 100  # Dikurangi drastis untuk kecepatan maksimal
                consecutive_no_new = 0
                last_video_count = 0
                stable_height_count = 0
                last_stable_height = last_height
                quick_stop_threshold = 10  # Berhenti sangat cepat jika tidak ada video baru

                # Adaptive parameters
                scroll_delay = 0.3  # Start with minimal delay
                scroll_step = 1000  # Start with smaller scroll step
                last_video_growth = 0
                adaptive_mode = True

                print("   📜 Mulai adaptive scroll untuk memuat video...")

                while scroll_attempts < max_scroll_attempts:
                    try:
                        # Adaptive Strategy 1: Smart scroll dengan learning
                        if adaptive_mode and scroll_attempts > 5:
                            # Adjust delay based on video growth rate
                            if last_video_growth > 5:
                                scroll_delay = max(0.1, scroll_delay - 0.05)  # Faster if growing well
                            elif last_video_growth == 0:
                                scroll_delay = min(0.8, scroll_delay + 0.1)  # Slower if no growth

                            # Adjust scroll step based on performance
                            if last_video_growth > 10:
                                scroll_step = min(2000, scroll_step + 200)  # Bigger steps if working
                            elif last_video_growth < 3:
                                scroll_step = max(500, scroll_step - 100)  # Smaller steps if struggling

                        # Main scroll with adaptive delay
                        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                        time.sleep(scroll_delay)

                        # Adaptive Strategy 2: Smart additional scroll
                        if scroll_attempts % 3 == 0:
                            self.driver.execute_script(f"window.scrollBy(0, {scroll_step});")
                            time.sleep(scroll_delay * 0.7)

                        # Adaptive Strategy 3: Targeted scroll
                        if scroll_attempts % 8 == 0:
                            current_scroll = self.driver.execute_script("return window.pageYOffset;")
                            self.driver.execute_script(f"window.scrollTo(0, {current_scroll + scroll_step//2});")
                            time.sleep(scroll_delay * 0.5)

                        # Strategy 4: Scroll ke elemen video terakhir (hanya setiap 15 scroll)
                        if scroll_attempts % 15 == 0:
                            try:
                                video_elements = self.driver.find_elements(By.CSS_SELECTOR, 'a[href*="/watch?v="]')
                                if video_elements and len(video_elements) > 0:
                                    # Scroll ke 2 video terakhir saja
                                    for idx in range(max(0, len(video_elements) - 2), len(video_elements)):
                                        try:
                                            self.driver.execute_script("arguments[0].scrollIntoView(true);", video_elements[idx])
                                            time.sleep(0.1)
                                        except:
                                            pass
                            except:
                                pass

                        # Strategy 5: Cari dan klik tombol "Load more" (hanya setiap 8 scroll)
                        if scroll_attempts % 8 == 0:
                            try:
                                load_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Load') or contains(text(), 'Show') or contains(text(), 'More')]")
                                for button in load_buttons:
                                    try:
                                        if button.is_displayed() and button.is_enabled():
                                            self.driver.execute_script("arguments[0].click();", button)
                                            time.sleep(0.8)
                                            print("   🔄 Klik tombol load more")
                                            break
                                    except:
                                        pass
                            except:
                                pass



                        # Cari video ID di halaman saat ini
                        current_video_ids = self.extract_video_ids_from_page()
                        previous_count = len(video_ids)
                        video_ids.update(current_video_ids)
                        new_videos = len(video_ids) - previous_count

                        print(f"   📊 Video ditemukan: {len(video_ids)} (baru: {new_videos})")

                        # Check for content loading dengan deteksi yang lebih cerdas
                        new_height = self.driver.execute_script("return document.body.scrollHeight")

                        # Deteksi perubahan tinggi halaman
                        if new_height == last_height:
                            stable_height_count += 1
                        else:
                            stable_height_count = 0
                            last_stable_height = new_height

                        # Adaptive learning logic
                        last_video_growth = new_videos

                        # Logic untuk menentukan kapan berhenti
                        if new_videos == 0:
                            consecutive_no_new += 1
                            no_new_content_streak += 1
                        else:
                            consecutive_no_new = 0
                            no_new_content_streak = 0
                            last_video_count = len(video_ids)
                            stable_height_count = 0  # Reset jika ada video baru

                            # Update adaptive parameters based on success
                            if new_videos > 5:
                                adaptive_mode = True
                            elif new_videos < 2 and scroll_attempts > 20:
                                adaptive_mode = False  # Switch to aggressive mode

                        # Deteksi akhir halaman yang dioptimalkan untuk kecepatan
                        end_of_page_detected = False

                        # Kondisi 1: Berhenti cepat jika tidak ada video baru untuk waktu yang cukup lama
                        if consecutive_no_new >= quick_stop_threshold and stable_height_count >= 5:
                            print(f"   ⏹️  Tidak ada konten baru selama {consecutive_no_new} scroll, kemungkinan sudah sampai ujung")
                            end_of_page_detected = True

                        # Kondisi 2: Cek tombol "Load more" yang tidak aktif (lebih cepat)
                        if scroll_attempts % 10 == 0:  # Hanya cek setiap 10 scroll
                            try:
                                load_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Load') or contains(text(), 'Show') or contains(text(), 'More')]")
                                if load_buttons:
                                    active_buttons = [btn for btn in load_buttons if btn.is_displayed() and btn.is_enabled()]
                                    if not active_buttons and consecutive_no_new >= 20:
                                        print("   ⏹️  Tidak ada tombol load more yang aktif")
                                        end_of_page_detected = True
                            except:
                                pass

                        # Kondisi 3: Berhenti jika sudah scroll cukup jauh tanpa perubahan
                        if scroll_attempts > 100 and consecutive_no_new >= 50 and stable_height_count >= 8:
                            print(f"   ⏹️  Sudah scroll {scroll_attempts} kali tanpa perubahan signifikan")
                            end_of_page_detected = True

                        # Kondisi 4: Cek pesan "No more videos" (lebih cepat)
                        if scroll_attempts % 15 == 0:  # Hanya cek setiap 15 scroll
                            try:
                                no_more_elements = self.driver.find_elements(By.XPATH, "//*[contains(text(), 'No more') or contains(text(), 'End of') or contains(text(), 'That\\'s all')]")
                                if no_more_elements and consecutive_no_new >= 15:
                                    print("   ⏹️  Ditemukan indikator 'No more videos'")
                                    end_of_page_detected = True
                            except:
                                pass

                        if end_of_page_detected:
                            break

                        # Update last_height jika ada perubahan
                        if new_height > last_height:
                            last_height = new_height
                            consecutive_no_new = 0
                            no_new_content_streak = 0
                            stable_height_count = 0

                        scroll_attempts += 1

                        # Progress update yang lebih sering untuk monitoring
                        if scroll_attempts % 10 == 0:
                            print(f"   📜 Scroll: {scroll_attempts}/{max_scroll_attempts} | Video: {len(video_ids)} | No new: {consecutive_no_new}")

                        # Early exit strategies
                        if len(video_ids) >= 500:
                            print(f"   🎯 Target 500+ video tercapai: {len(video_ids)}")
                            break

                        # Smart early exit based on growth rate
                        if scroll_attempts > 30 and len(video_ids) > 100:
                            growth_rate = len(video_ids) / scroll_attempts
                            if growth_rate < 2 and consecutive_no_new > 20:
                                print(f"   ⏹️  Growth rate rendah ({growth_rate:.1f} videos/scroll), berhenti early")
                                break

                        # Exit if we're getting diminishing returns
                        if scroll_attempts > 50 and consecutive_no_new > 15 and len(video_ids) > 200:
                            print(f"   ⏹️  Diminishing returns detected, berhenti early dengan {len(video_ids)} videos")
                            break

                    except Exception as e:
                        print(f"   ⚠️  Error dalam scroll: {str(e)}")
                        scroll_attempts += 1
                        continue

                print(f"   📊 Video dari URL ini: {len(video_ids)}")
                all_video_ids.update(video_ids)
                print(f"   📊 Total video gabungan: {len(all_video_ids)}")

                # Jika sudah mendapat cukup video, bisa berhenti
                if len(all_video_ids) >= 500:
                    print(f"   🎯 Target 500+ video tercapai: {len(all_video_ids)}")
                    break

                # Delay antar URL
                time.sleep(3)

            print(f"   📊 Total video ditemukan dari semua URL: {len(all_video_ids)}")
            video_ids = all_video_ids

            # Ambil info untuk setiap video dengan concurrent processing dan memory optimization
            video_list = list(video_ids)

            if video_list:
                # Limit video processing untuk menghindari memory overflow
                if len(video_list) > 800:
                    print(f"   ⚠️  Terlalu banyak video ({len(video_list)}), membatasi ke 800 teratas")
                    video_list = video_list[:800]

                print(f"   🔄 Memproses {len(video_list)} video dengan concurrent processing...")
                videos = self.process_videos_concurrent(video_list)

        except Exception as e:
            print(f"   ❌ Error mengambil channel videos: {str(e)}")
            print("   🔄 Fallback ke method biasa...")
            videos = self.get_channel_videos_fallback(identifier)
        finally:
            self.close_selenium()

        return videos

    def extract_video_ids_from_page(self):
        """Extract video IDs from current page using Selenium with multiple strategies - ROBUST VERSION"""
        video_ids = set()

        try:
            # Strategy 1: Cari elemen video di halaman dengan berbagai selector
            selectors = [
                'a[href*="/watch?v="]',
                'a[href*="youtube.com/watch"]',
                'a[href*="youtu.be/"]',
                '[data-video-id]',
                '[data-context-item-id]',
                'ytd-video-renderer a[href*="/watch"]',
                'ytd-grid-video-renderer a[href*="/watch"]',
                'ytd-compact-video-renderer a[href*="/watch"]'
            ]

            for selector in selectors:
                try:
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    for element in elements:
                        try:
                            # Coba ambil href
                            href = element.get_attribute('href')
                            if href:
                                video_id = self.extract_video_id(href)
                                if video_id and len(video_id) == 11:
                                    video_ids.add(video_id)

                            # Coba ambil data-video-id
                            data_id = element.get_attribute('data-video-id')
                            if data_id and len(data_id) == 11:
                                video_ids.add(data_id)

                            # Coba ambil data-context-item-id
                            context_id = element.get_attribute('data-context-item-id')
                            if context_id and len(context_id) == 11:
                                video_ids.add(context_id)
                        except:
                            continue
                except:
                    continue

            # Strategy 2: Cari dalam script tags untuk video ID dengan patterns yang lebih lengkap
            try:
                script_elements = self.driver.find_elements(By.TAG_NAME, 'script')
                for script in script_elements:
                    try:
                        script_content = script.get_attribute('innerHTML')
                        if script_content and len(script_content) > 100:  # Skip empty scripts
                            patterns = [
                                r'"videoId":"([a-zA-Z0-9_-]{11})"',
                                r'videoId["\']?\s*:\s*["\']([a-zA-Z0-9_-]{11})',
                                r'/watch\?v=([a-zA-Z0-9_-]{11})',
                                r'youtu\.be/([a-zA-Z0-9_-]{11})',
                                r'data-video-id="([a-zA-Z0-9_-]{11})"',
                                r'videoId=([a-zA-Z0-9_-]{11})',
                                r'href="[^"]*watch\?v=([a-zA-Z0-9_-]{11})',
                                r'"url":"[^"]*watch\?v=([a-zA-Z0-9_-]{11})',
                                r'videoId":"([a-zA-Z0-9_-]{11})"',
                                r'"videoId":\s*"([a-zA-Z0-9_-]{11})"',
                                r'videoId\s*:\s*"([a-zA-Z0-9_-]{11})"',
                                r'videoId\s*=\s*"([a-zA-Z0-9_-]{11})"',
                                r'videoId\s*=\s*\'([a-zA-Z0-9_-]{11})\'',
                                r'videoId\s*:\s*\'([a-zA-Z0-9_-]{11})\'',
                            ]

                            for pattern in patterns:
                                try:
                                    matches = re.findall(pattern, script_content)
                                    for match in matches:
                                        if match and len(match) == 11:
                                            video_ids.add(match)
                                except:
                                    continue
                    except:
                        continue
            except:
                pass

            # Strategy 3: Cari dalam page source dengan patterns yang lebih agresif
            try:
                page_source = self.driver.page_source
                if page_source and len(page_source) > 1000:  # Pastikan page source cukup besar
                    patterns = [
                        r'"videoId":"([a-zA-Z0-9_-]{11})"',
                        r'/watch\?v=([a-zA-Z0-9_-]{11})',
                        r'youtu\.be/([a-zA-Z0-9_-]{11})',
                        r'data-video-id="([a-zA-Z0-9_-]{11})"',
                        r'data-context-item-id="([a-zA-Z0-9_-]{11})"',
                        r'href="[^"]*watch\?v=([a-zA-Z0-9_-]{11})',
                        r'href="[^"]*youtu\.be/([a-zA-Z0-9_-]{11})',
                        r'videoId=([a-zA-Z0-9_-]{11})',
                        r'videoId":"([a-zA-Z0-9_-]{11})"',
                    ]

                    for pattern in patterns:
                        try:
                            matches = re.findall(pattern, page_source)
                            for match in matches:
                                if match and len(match) == 11:
                                    video_ids.add(match)
                        except:
                            continue
            except:
                pass

            # Strategy 4: Cari dalam semua elemen yang mungkin mengandung video ID
            try:
                all_elements = self.driver.find_elements(By.XPATH, "//*[@*[contains(., 'watch?v=') or contains(., 'youtu.be/') or contains(., 'videoId')]]")
                for element in all_elements:
                    try:
                        # Cek semua attributes
                        for attr_name in ['href', 'data-video-id', 'data-context-item-id', 'data-item-id', 'id', 'class']:
                            attr_value = element.get_attribute(attr_name)
                            if attr_value:
                                video_id = self.extract_video_id(attr_value)
                                if video_id and len(video_id) == 11:
                                    video_ids.add(video_id)
                    except:
                        continue
            except:
                pass

        except Exception as e:
            print(f"   ⚠️  Error extracting video IDs: {str(e)}")

        return video_ids

    def process_videos_concurrent(self, video_list):
        """Process videos concurrently with smart batching and caching"""
        videos = []
        batch_size = 15  # Smaller batches for better performance
        processed_count = 0

        def process_single_video(video_id):
            try:
                video_info = self.get_video_info({'type': 'video', 'id': video_id})
                return video_info
            except Exception as e:
                print(f"   ⚠️  Error processing video {video_id}: {str(e)}")
                return None

        # Process in batches to avoid overwhelming the server
        for i in range(0, len(video_list), batch_size):
            batch = video_list[i:i + batch_size]
            print(f"   🔄 Processing batch {i//batch_size + 1}/{(len(video_list) + batch_size - 1)//batch_size} ({len(batch)} videos)")

            with ThreadPoolExecutor(max_workers=min(self.max_workers, len(batch))) as executor:
                # Submit batch tasks
                future_to_video = {
                    executor.submit(process_single_video, video_id): video_id
                    for video_id in batch
                }

                # Process completed tasks
            completed = 0
            for future in as_completed(future_to_video):
                video_id = future_to_video[future]
                try:
                    video_info = future.result()
                    if video_info:
                        videos.append(video_info)
                    completed += 1
                    if completed % 10 == 0:  # Progress update setiap 10 video
                        print(f"   🔄 Progress: {completed}/{len(video_list)} video diproses")
                except Exception as e:
                    print(f"   ⚠️  Error processing video {video_id}: {str(e)}")

        return videos

    def get_channel_videos_fallback(self, identifier):
        """Fallback method menggunakan requests biasa"""
        channel_id = identifier['id']
        videos = []
        try:
            # Method fallback yang sudah ada sebelumnya
            channel_urls = [
                f"https://www.youtube.com/@{channel_id}/videos?view=0&sort=dd&flow=grid",
                f"https://www.youtube.com/c/{channel_id}/videos?view=0&sort=dd&flow=grid",
                f"https://www.youtube.com/channel/{channel_id}/videos?view=0&sort=dd&flow=grid"
            ]

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            }

            print(f"   📺 Fallback: Mengambil video dari channel: {channel_id}")

            for channel_url in channel_urls:
                try:
                    print(f"   🔗 Mencoba URL: {channel_url}")
                    response = requests.get(channel_url, headers=headers, timeout=20)

                    if response.status_code == 200:
                        print(f"   ✅ Berhasil mengakses channel")
                        break
                    else:
                        print(f"   ❌ Error {response.status_code} untuk {channel_url}")
                        continue
                except:
                    print(f"   ❌ Error mengakses {channel_url}")
                    continue
            else:
                print(f"   ❌ Tidak dapat mengakses channel dengan format apapun")
                return videos

            if response.status_code == 200:
                video_ids = set()
                patterns = [
                    r'"videoId":"([a-zA-Z0-9_-]{11})"',
                    r'videoId["\']?\s*:\s*["\']([a-zA-Z0-9_-]{11})',
                    r'/watch\?v=([a-zA-Z0-9_-]{11})',
                    r'data-video-id="([a-zA-Z0-9_-]{11})"',
                    r'videoId=([a-zA-Z0-9_-]{11})',
                    r'href="[^"]*watch\?v=([a-zA-Z0-9_-]{11})',
                ]

                html_content = response.text

                for pattern in patterns:
                    matches = re.findall(pattern, html_content)
                    for match in matches:
                        if len(match) == 11:
                            video_ids.add(match)

                print(f"   📊 Fallback: Ditemukan {len(video_ids)} video dalam channel")

                video_list = list(video_ids)
                for i, video_id in enumerate(video_list, 1):
                    print(f"   🔄 Memproses video {i}/{len(video_list)}: {video_id}")
                    video_info = self.get_video_info({'type': 'video', 'id': video_id})
                    videos.append(video_info)
                    time.sleep(0.5)

        except Exception as e:
            print(f"   ❌ Error fallback: {str(e)}")

        return videos

    def get_special_page_videos(self, identifier):
        """Ambil video dari special YouTube pages (trending, music, gaming, etc.)"""
        page_type = identifier['id']
        videos = []

        try:
            # URL untuk special pages
            special_urls = {
                'trending': 'https://www.youtube.com/feed/trending',
                'music': 'https://www.youtube.com/feed/music',
                'gaming': 'https://www.youtube.com/feed/gaming',
                'news': 'https://www.youtube.com/feed/news',
                'sports': 'https://www.youtube.com/feed/sports',
                'learning': 'https://www.youtube.com/feed/learning',
                'fashion': 'https://www.youtube.com/feed/fashion',
                'beauty': 'https://www.youtube.com/feed/beauty',
                'auto': 'https://www.youtube.com/feed/auto',
                'tech': 'https://www.youtube.com/feed/tech',
                'science': 'https://www.youtube.com/feed/science',
                'health': 'https://www.youtube.com/feed/health',
                'travel': 'https://www.youtube.com/feed/travel',
                'food': 'https://www.youtube.com/feed/food',
                'entertainment': 'https://www.youtube.com/feed/entertainment',
                'howto': 'https://www.youtube.com/feed/howto',
                'people': 'https://www.youtube.com/feed/people',
                'comedy': 'https://www.youtube.com/feed/comedy',
                'animation': 'https://www.youtube.com/feed/animation',
                'shorts': 'https://www.youtube.com/feed/shorts',
                'live': 'https://www.youtube.com/feed/live',
            }

            if page_type not in special_urls:
                print(f"   ❌ Special page type '{page_type}' tidak didukung")
                return videos

            special_url = special_urls[page_type]

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
            }

            print(f"   🔥 Mengambil video dari {page_type}: {special_url}")

            response = requests.get(special_url, headers=headers, timeout=20)

            if response.status_code == 200:
                # Cari video ID menggunakan regex langsung pada HTML
                video_ids = set()

                # Pattern untuk mencari video ID dalam berbagai format
                patterns = [
                    r'"videoId":"([a-zA-Z0-9_-]{11})"',
                    r'videoId["\']?\s*:\s*["\']([a-zA-Z0-9_-]{11})',
                    r'/watch\?v=([a-zA-Z0-9_-]{11})',
                    r'data-video-id="([a-zA-Z0-9_-]{11})"',
                    r'videoId=([a-zA-Z0-9_-]{11})',
                    r'href="[^"]*watch\?v=([a-zA-Z0-9_-]{11})',
                ]

                html_content = response.text

                for pattern in patterns:
                    matches = re.findall(pattern, html_content)
                    for match in matches:
                        if len(match) == 11:  # YouTube video ID selalu 11 karakter
                            video_ids.add(match)

                print(f"   📊 Ditemukan {len(video_ids)} video dalam {page_type}")

                # Jika tidak ada video ditemukan, coba metode fallback
                if not video_ids:
                    print(f"   ⚠️  Mencoba metode fallback...")

                    # Cari semua string 11 karakter yang kemungkinan video ID
                    all_11_char = re.findall(r'[a-zA-Z0-9_-]{11}', html_content)

                    # Filter yang kemungkinan besar adalah video ID
                    for candidate in all_11_char:
                        # Exclude common non-video ID strings
                        if candidate not in ['description', 'playlistId', 'thumbnailUrl', 'channelId']:
                            # Cek apakah ada dalam konteks video
                            if any(keyword in html_content.lower() for keyword in ['watch?v=' + candidate, 'videoId', 'video']):
                                video_ids.add(candidate)

                    print(f"   📊 Fallback: Ditemukan {len(video_ids)} kemungkinan video ID")

                # Ambil info untuk setiap video (maksimal 20 video untuk testing)
                video_list = list(video_ids)[:20]  # Limit untuk testing

                for i, video_id in enumerate(video_list, 1):
                    print(f"   🔄 Memproses video {i}/{len(video_list)}: {video_id}")
                    video_info = self.get_video_info({'type': 'video', 'id': video_id})
                    videos.append(video_info)

                    # Delay untuk menghindari rate limiting
                    time.sleep(0.5)

            else:
                print(f"   ❌ Error mengakses {page_type}: {response.status_code}")
                print(f"   📄 Response content preview: {response.text[:500]}...")

        except Exception as e:
            print(f"   ❌ Error mengambil {page_type} videos: {str(e)}")

        return videos