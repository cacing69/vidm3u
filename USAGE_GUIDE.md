# Usage Guide

## Basic Usage

### 1. Using Default Input File
```bash
# Run all platforms with urls.txt
python run_all.py

# Run specific platform
python utils/run_youtube.py
```

### 2. Using Custom Input File
```bash
# Run with custom input file
python run_with_file.py --input my_urls.txt

# Run specific platform with custom input
python run_with_file.py --input my_urls.txt --platform youtube

# Run with custom output file (separate from result.m3u)
python run_with_file.py --input my_urls.txt --output my_playlist.m3u

# Run with username for issue-based naming
python run_with_file.py --input my_urls.txt --username john_doe
```

## Output Files

### Default Behavior (Merge to result.m3u)
- **result.m3u** - Main playlist file (merged with existing content)
- **m3u/new-<timestamp>.m3u** - Current session only (no duplicates)
- **m3u/result-<timestamp>.m3u** - Complete result snapshot

### Custom Output Behavior
- **Custom file** - Only current session (no duplicates)
- **m3u/new-<timestamp>.m3u** - Current session only
- **m3u/result-<timestamp>.m3u** - Complete result snapshot

### Issue-Based Naming
- **m3u/new-<timestamp>-<username>.m3u** - Current session with username
- **m3u/result-<timestamp>.m3u** - Complete result snapshot

## Supported Platforms

### Full Support (Video + Playlist + Channel + Special Pages)
- **YouTube** - Complete support including trending, music, gaming, etc.

### Video + Channel Support
- **Dailymotion** - Video and channel scraping
- **Vimeo** - Video and channel scraping
- **Twitch** - Video and channel scraping
- **Rumble** - Video and channel scraping
- **Odysee** - Video and channel scraping
- **PeerTube** - Video and channel scraping
- **Niconico** - Video and channel scraping
- **Bilibili** - Video and channel scraping

## GitHub Workflow

### Automatic Processing
1. Create issue with `[SCRAPE]` label
2. Add URLs in issue body
3. Workflow automatically processes URLs
4. Generates files with username-based naming
5. Closes issue when complete

### Issue Template
Use the "Video Scraping Request" template for structured input.

## Command Line Options

```bash
python run_with_file.py [OPTIONS]

Options:
  -i, --input FILE     Input file containing URLs (required)
  -o, --output FILE    Custom output file (optional)
  -p, --platform NAME Platform to scrape (default: all)
  -u, --username NAME  Username for file naming (optional)
  -h, --help          Show help message

Platforms: youtube, dailymotion, vimeo, twitch, rumble,
           odysee, peertube, niconico, bilibili, all
```

## Examples

### Example 1: Basic Usage
```bash
# Create urls.txt with URLs
echo "https://www.youtube.com/watch?v=dQw4w9WgXcQ" > urls.txt

# Run scraper
python run_all.py
```

### Example 2: Custom Input and Output
```bash
# Create custom input file
cat > my_videos.txt << EOF
https://www.youtube.com/watch?v=dQw4w9WgXcQ
https://www.youtube.com/@SampleChannel
https://www.youtube.com/feed/trending
EOF

# Run with custom output
python run_with_file.py --input my_videos.txt --output my_playlist.m3u
```

### Example 3: Specific Platform
```bash
# Run only YouTube scraper
python run_with_file.py --input urls.txt --platform youtube
```

### Example 4: Issue-Based Naming
```bash
# Simulate issue-based processing
python run_with_file.py --input urls.txt --username john_doe
# Creates: m3u/new-2024-01-01T12-00-00-john_doe.m3u
```

## Notes

- **Duplicate Handling**: URLs are checked for duplicates in main result.m3u, but not in new-<timestamp>.m3u files
- **Rate Limiting**: Built-in delays prevent platform blocking
- **Error Handling**: Robust error handling with fallback methods
- **Logging**: Comprehensive logging in log/ folder
- **HTML Output**: Visual results in output/ folder
