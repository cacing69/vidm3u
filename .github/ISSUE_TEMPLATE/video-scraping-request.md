---
name: Video Scraping Request
about: Request to scrape videos from various platforms
title: '[SCRAPE] Add videos to M3U playlist'
labels: ['scraping', 'm3u', 'automation']
assignees: ''
---

## Video Scraping Request

Please provide the video URLs you want to scrape and add to the M3U playlist.

### Supported Platforms
- **YouTube**: `https://www.youtube.com/watch?v=YOUR_YOUR_VIDEO_ID` (replace YOUR_YOUR_VIDEO_ID with actual video ID)
- **Dailymotion**: `https://www.dailymotion.com/video/YOUR_YOUR_VIDEO_ID` (replace YOUR_YOUR_VIDEO_ID with actual video ID)
- **Vimeo**: `https://vimeo.com/YOUR_VIDEO_ID` (replace YOUR_VIDEO_ID with actual video ID)
- **Twitch**: `https://www.twitch.tv/videos/YOUR_VIDEO_ID` (replace YOUR_VIDEO_ID with actual video ID)
- **Rumble**: `https://rumble.com/YOUR_VIDEO_ID` (replace YOUR_VIDEO_ID with actual video ID)
- **Odysee**: `https://odysee.com/@YOUR_CHANNEL/VIDEO` (replace YOUR_CHANNEL and VIDEO with actual values)
- **PeerTube**: `https://peertube.fr/videos/watch/YOUR_VIDEO_ID` (replace YOUR_VIDEO_ID with actual video ID)
- **Niconico**: `https://www.nicovideo.jp/watch/YOUR_VIDEO_ID` (replace YOUR_VIDEO_ID with actual video ID)
- **Bilibili**: `https://www.bilibili.com/video/YOUR_VIDEO_ID` (replace YOUR_VIDEO_ID with actual video ID)

### Video URLs
Please paste your video URLs below (one URL per line):

```
# Paste your video URLs here
# Example:
# https://www.youtube.com/watch?v=dQw4w9WgXcQ
# https://www.dailymotion.com/video/x9qvcm2
# https://vimeo.com/347119375
```

### Category (Optional)
**Category Name**: [Enter category name for organizing videos, e.g., "music", "gaming", "education", "entertainment"]

*Note: Videos will be saved to both result.m3u and category/<categoryName>-<timestamp>.json*

### Additional Information
- [ ] I have verified that all URLs are valid and accessible
- [ ] I understand that this will automatically update the `result.m3u` file
- [ ] I understand that this issue will be closed automatically after processing

### Notes
Add any additional notes or special requests here (optional):

---

**Note**: This issue will be automatically processed by the GitHub workflow. The scraper will:
1. Extract URLs from this issue
2. Run the multi-platform scraper
3. Update the `result.m3u` file
4. Close this issue automatically
5. Comment with the results
