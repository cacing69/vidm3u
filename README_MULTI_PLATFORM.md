# Multi-Platform Video Scraper M3U

Video scraper to create M3U playlists from various video platforms with channel information and thumbnails.

## Supported Platforms

- **YouTube** - Video, Playlist, Channel
- **Dailymotion** - Video, Channel
- **Vimeo** - Video, Channel
- **Twitch** - Video, Channel
- **Rumble** - Video, Channel
- **Odysee** - Video, Channel
- **PeerTube** - Video, Channel
- **Niconico** - Video, Channel
- **Bilibili** - Video, Channel

## Features

- **Multi-Platform Support** - 9 popular video platforms
- **Auto-Detection** - Automatically detect platform from URL
- **Merged Output** - All videos merged into 1 M3U file
- **Playlist Support** - YouTube playlists automatically extract all videos
- **Channel Support** - All platforms support channel scraping
- **Special Pages Support** - YouTube trending, music, gaming, news, sports, and more
- **Comprehensive Logging** - Separate logs per platform
- **HTML Output** - Combined HTML output with all data
- **Rate Limiting** - Automatic delay to avoid blocking
- **Error Handling** - Robust error handling for all platforms

## Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Or use virtual environment:**
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

## Usage

### 1. Prepare URLs
Edit file `urls.txt` and add URLs from various platforms:

```
# Multi-Platform Video Scraper
https://www.youtube.com/watch?v=VIDEO_ID
https://www.youtube.com/playlist?list=PLAYLIST_ID
https://www.youtube.com/@CHANNEL_NAME
https://www.dailymotion.com/video/VIDEO_ID
https://vimeo.com/VIDEO_ID
https://www.twitch.tv/videos/VIDEO_ID
https://rumble.com/VIDEO_ID
https://odysee.com/@CHANNEL/VIDEO
https://peertube.fr/videos/watch/VIDEO_ID
https://www.nicovideo.jp/watch/VIDEO_ID
https://www.bilibili.com/video/VIDEO_ID
```

### 2. Run Scraper

#### Method 1: Multi-Platform (Recommended)
```bash
python3 run_multi_platform.py
```

#### Method 2: YouTube Only (Legacy)
```bash
python3 run.py
```

## Output Files

### M3U File
- `result.m3u` - Combined M3U playlist file from all platforms

### Log Files
- `log/url-{platform}-{timestamp}.log` - URL log per platform
- `log/res-{platform}-{timestamp}.log` - Results log per platform

### HTML Output
- `out-combined-{timestamp}.html` - Combined HTML from all platforms
- `out-{platform}-{timestamp}.html` - HTML per platform

## Format M3U Output

```m3u
#EXTM3U
#EXTINF:-1 tvg-id="" tvg-name="Video Title" tvg-logo="Thumbnail_URL" group-title="Channel Name",Video Title
https://platform.com/video/VIDEO_ID
```

## Configuration

### Rate Limiting
Each scraper has automatic delay:
- Single video: 1 second delay
- Playlist/Channel: 0.5 seconds per video
- Maximum 20-30 videos per playlist/channel (for testing)

### Error Handling
- SSL errors ignored with fallback
- Network timeout: 10-20 seconds
- Auto-retry for some platforms

## Supported URL Examples

### YouTube
```
# Single Videos
https://www.youtube.com/watch?v=dQw4w9WgXcQ

# Playlists
https://www.youtube.com/playlist?list=PLGpJOTK5tmro1VSpy-DlMsT5bCOm8nFp8

# Channels
https://www.youtube.com/@SampleChannel
https://www.youtube.com/c/ChannelName
https://www.youtube.com/channel/UC1234567890
https://www.youtube.com/user/username

# Special Pages (Trending, Music, Gaming, etc.)
https://www.youtube.com/feed/trending
https://www.youtube.com/feed/music
https://www.youtube.com/feed/gaming
https://www.youtube.com/feed/news
https://www.youtube.com/feed/sports
https://www.youtube.com/feed/learning
https://www.youtube.com/feed/fashion
https://www.youtube.com/feed/beauty
https://www.youtube.com/feed/auto
https://www.youtube.com/feed/tech
https://www.youtube.com/feed/science
https://www.youtube.com/feed/health
https://www.youtube.com/feed/travel
https://www.youtube.com/feed/food
https://www.youtube.com/feed/entertainment
https://www.youtube.com/feed/howto
https://www.youtube.com/feed/people
https://www.youtube.com/feed/comedy
https://www.youtube.com/feed/animation
https://www.youtube.com/feed/shorts
https://www.youtube.com/feed/live
```

### Dailymotion
```
https://www.dailymotion.com/video/x9qvcm2
https://www.dailymotion.com/user/username
```

### Vimeo
```
https://vimeo.com/347119375
https://vimeo.com/user/123456
```

### Twitch
```
https://www.twitch.tv/videos/1234567890
https://www.twitch.tv/username
```

### Rumble
```
https://rumble.com/v6z6pak-video-title
https://rumble.com/c/username
```

### Odysee
```
https://odysee.com/@channel/video
https://odysee.com/@channel
```

### PeerTube
```
https://peertube.tv/w/video-id
https://peertube.fr/accounts/username
```

### Niconico
```
https://www.nicovideo.jp/watch/sm12345678
https://www.nicovideo.jp/user/123456
```

### Bilibili
```
https://www.bilibili.com/video/BV1234567890
https://space.bilibili.com/123456
```

## Troubleshooting

### 1. SSL Errors
Some platforms may experience SSL certificate issues. Scraper will fallback to minimal data.

### 2. Rate Limiting
If too many requests, add delay in code or reduce number of videos per batch.

### 3. Unknown Platform
Make sure URLs use correct format according to documentation above.

### 4. Video Not Found
Some videos may be private, deleted, or region-locked.

## Update & Maintenance

### Adding New Platform
1. Create new class that inherits from `BaseScraper`
2. Implement required methods
3. Add to `ScraperManager`
4. Update documentation

### Adding Features
1. Edit `BaseScraper` for common features
2. Override in specific class if needed
3. Update `ScraperManager` if necessary

## Performance

- **YouTube**: ~1-2 seconds per video
- **Dailymotion**: ~1-2 seconds per video
- **Vimeo**: ~1-2 seconds per video
- **Twitch**: ~1-2 seconds per video
- **Rumble**: ~1-2 seconds per video
- **Odysee**: ~1-2 seconds per video
- **PeerTube**: ~1-2 seconds per video
- **Niconico**: ~1-2 seconds per video
- **Bilibili**: ~1-2 seconds per video

## Status

**COMPLETED!** Multi-platform scraper ready to use for scraping videos from 9 popular platforms with merged M3U output!

## Support

If you have issues or want to add new platforms, please create an issue or pull request.
