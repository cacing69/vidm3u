#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import time
import requests
from bs4 import BeautifulSoup
from base_scraper import BaseScraper

class PeerTubeScraper(BaseScraper):
    """Scraper untuk PeerTube"""
    
    def is_supported_url(self, url):
        """Cek apakah URL didukung oleh PeerTube scraper"""
        return 'peertube' in url or 'video.ploud.fr' in url
    
    def extract_identifier(self, url):
        """Ekstrak identifier dari URL PeerTube"""
        # Video ID
        video_id = self.extract_video_id(url)
        if video_id:
            return {'type': 'video', 'id': video_id}
        
        # Channel ID
        channel_id = self.extract_channel_id(url)
        if channel_id:
            return {'type': 'channel', 'id': channel_id}
        
        return None
    
    def extract_video_id(self, url):
        """Ekstrak video ID dari URL PeerTube"""
        patterns = [
            r'/videos/watch/([a-f0-9-]+)',
            r'/videos/([a-f0-9-]+)',
            r'video\.ploud\.fr/videos/watch/([a-f0-9-]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None
    
    def extract_channel_id(self, url):
        """Ekstrak channel ID dari URL PeerTube"""
        patterns = [
            r'/accounts/([^/]+)',
            r'/c/([^/]+)',
            r'video\.ploud\.fr/accounts/([^/]+)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None
    
    def get_video_info(self, identifier):
        """Ambil informasi video dari PeerTube"""
        video_id = identifier['id']
        
        try:
            # Coba berbagai format URL PeerTube
            video_urls = [
                f"https://peertube.fr/videos/watch/{video_id}",
                f"https://video.ploud.fr/videos/watch/{video_id}",
                f"https://peertube.fr/videos/{video_id}",
            ]
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
            }
            
            video_url = None
            for url in video_urls:
                try:
                    response = requests.get(url, headers=headers, timeout=10)
                    if response.status_code == 200:
                        video_url = url
                        break
                except:
                    continue
            
            if not video_url:
                video_url = f"https://peertube.fr/videos/watch/{video_id}"
            
            response = requests.get(video_url, headers=headers, timeout=15)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Cari title
                title = "Unknown Title"
                title_tag = soup.find('title')
                if title_tag:
                    title = title_tag.get_text().replace(' - PeerTube', '').strip()
                
                # Cari channel name
                channel_name = "Unknown Channel"
                channel_link = soup.find('a', {'class': 'channel-name'})
                if channel_link:
                    channel_name = channel_link.get_text().strip()
                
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
            'video_url': f"https://peertube.fr/videos/watch/{video_id}"
        }
    
    def get_playlist_videos(self, identifier):
        """PeerTube tidak mendukung playlist tradisional, return empty list"""
        return []
    
    def get_channel_videos(self, identifier):
        """Ambil semua video dari channel PeerTube"""
        channel_id = identifier['id']
        videos = []
        try:
            channel_urls = [
                f"https://peertube.fr/accounts/{channel_id}",
                f"https://video.ploud.fr/accounts/{channel_id}",
            ]
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
            }
            
            print(f"   📺 Mengambil video dari channel: {channel_id}")
            
            channel_url = None
            for url in channel_urls:
                try:
                    response = requests.get(url, headers=headers, timeout=10)
                    if response.status_code == 200:
                        channel_url = url
                        break
                except:
                    continue
            
            if not channel_url:
                channel_url = f"https://peertube.fr/accounts/{channel_id}"
            
            response = requests.get(channel_url, headers=headers, timeout=20)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Cari video links
                video_links = soup.find_all('a', href=re.compile(r'/videos/watch/'))
                
                video_ids = set()
                for link in video_links:
                    href = link.get('href', '')
                    video_id_match = re.search(r'/videos/watch/([a-f0-9-]+)', href)
                    if video_id_match:
                        video_ids.add(video_id_match.group(1))
                
                print(f"   📊 Ditemukan {len(video_ids)} video dalam channel")
                
                # Ambil info untuk setiap video (maksimal 20 video untuk testing)
                video_list = list(video_ids)[:20]
                
                for i, video_id in enumerate(video_list, 1):
                    print(f"   🔄 Memproses video {i}/{len(video_list)}: {video_id}")
                    video_info = self.get_video_info({'type': 'video', 'id': video_id})
                    videos.append(video_info)
                    
                    # Delay untuk menghindari rate limiting
                    time.sleep(0.5)
                    
            else:
                print(f"   ❌ Error mengakses channel: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Error mengambil channel videos: {str(e)}")
            
        return videos
