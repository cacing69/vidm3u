# GitHub Workflow - Auto Video Scraper

This repository includes an automated GitHub workflow that processes video scraping requests from GitHub issues.

## How It Works

1. **Create an Issue**: Use the "Video Scraping Request" template
2. **Add URLs**: Paste your video URLs in the issue body
3. **Auto Processing**: The workflow automatically:
   - Extracts URLs from the issue
   - Runs the multi-platform scraper
   - Updates the `result.m3u` file
   - Comments with results
   - Closes the issue automatically

## Supported Platforms

- **YouTube**: `https://www.youtube.com/watch?v=VIDEO_ID`
- **Dailymotion**: `https://www.dailymotion.com/video/VIDEO_ID`
- **Vimeo**: `https://vimeo.com/VIDEO_ID`
- **Twitch**: `https://www.twitch.tv/videos/VIDEO_ID`
- **Rumble**: `https://rumble.com/VIDEO_ID`
- **Odysee**: `https://odysee.com/@CHANNEL/VIDEO`
- **PeerTube**: `https://peertube.fr/videos/watch/VIDEO_ID`
- **Niconico**: `https://www.nicovideo.jp/watch/VIDEO_ID`
- **Bilibili**: `https://www.bilibili.com/video/VIDEO_ID`

## Issue Templates

### 1. Video Scraping Request
Use this template to request video scraping:
- Title should include `[SCRAPE]`
- Paste URLs in the designated section
- The workflow will automatically process and close the issue

### 2. Bug Report
Use this template to report bugs or issues with the scraper.

### 3. Feature Request
Use this template to suggest new features or improvements.

## Workflow Features

- **Automatic URL Detection**: Extracts URLs from issue body
- **Multi-Platform Support**: Handles 9 different video platforms
- **Duplicate Prevention**: Automatically removes duplicate URLs
- **Result Integration**: Updates the main `result.m3u` file
- **Auto-Close**: Closes issues after successful processing
- **Error Handling**: Provides detailed error messages
- **Artifact Upload**: Saves results as GitHub artifacts

## Usage Examples

### Example 1: Single Platform
```
[SCRAPE] Add YouTube videos to playlist

https://www.youtube.com/watch?v=dQw4w9WgXcQ
https://www.youtube.com/watch?v=9bZkp7q19f0
```

### Example 2: Multiple Platforms
```
[SCRAPE] Add mixed platform videos

https://www.youtube.com/watch?v=dQw4w9WgXcQ
https://vimeo.com/347119375
https://www.dailymotion.com/video/x9qvcm2
```

### Example 3: Playlist/Channel URLs
```
[SCRAPE] Add YouTube playlist

https://www.youtube.com/playlist?list=PLrAXtmRdnEQy6nuLMOVuVn5Q0xKx0zS0A
https://www.youtube.com/channel/UCuAXFkgsw1L7xaCfnd5JJOw
```

## Workflow Triggers

- **Issue Opened**: When a new issue is created
- **Issue Edited**: When an existing issue is modified
- **Auto-Close**: Issues are automatically closed after successful processing

## Error Handling

The workflow handles various error scenarios:
- Invalid URLs
- Unsupported platforms
- Network errors
- Scraping failures

Error messages are posted as issue comments with detailed information.

## File Structure

```
vidm3u/
├── .github/
│   ├── workflows/
│   │   └── auto-scraper.yml
│   └── ISSUE_TEMPLATE/
│       ├── video-scraping-request.md
│       ├── bug-report.md
│       ├── feature-request.md
│       └── config.yml
├── utils/
│   └── (scraper engines)
├── result.m3u
└── (other files)
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test the workflow
5. Submit a pull request

## Support

If you encounter issues with the automated workflow:
1. Check the GitHub Actions logs
2. Verify your URLs are valid
3. Ensure you're using the correct issue template
4. Create a bug report if needed
