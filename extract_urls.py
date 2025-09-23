#!/usr/bin/env python3
"""
Script to extract URLs from GitHub issue body and save to urls.txt
"""

import re
import sys
import os

def extract_urls_from_issue(issue_body):
    """Extract valid video URLs from issue body"""

    # Supported platforms
    supported_platforms = [
        'youtube.com',
        'dailymotion.com',
        'vimeo.com',
        'twitch.tv',
        'rumble.com',
        'odysee.com',
        'peertube.',
        'nicovideo.jp',
        'bilibili.com'
    ]

    # Patterns to exclude (placeholders and examples)
    exclude_patterns = [
        'VIDEO_ID',
        'YOUR_VIDEO_ID',
        'CHANNEL',
        'YOUR_CHANNEL',
        'x9qvcm2',
        '347119375', 
        'replace.*with.*actual',
        'replace.*VIDEO_ID',
        'replace.*YOUR_VIDEO_ID',
        'replace.*CHANNEL',
        'replace.*YOUR_CHANNEL'
    ]

    # Extract URLs using regex
    url_pattern = r'(https?://[^\s\)]+|www\.[^\s\)]+)'
    urls = re.findall(url_pattern, issue_body)

    valid_urls = []

    for url in urls:
        # Skip if contains exclude patterns
        if any(pattern in url for pattern in exclude_patterns):
            continue

        # Skip GitHub URLs
        if 'github.com' in url or 'githubusercontent.com' in url:
            continue

        # Check if URL is from supported platform
        if any(platform in url for platform in supported_platforms):
            valid_urls.append(url)

    return valid_urls

def main():
    """Main function"""
    if len(sys.argv) != 2:
        print("Usage: python extract_urls.py <issue_body>")
        sys.exit(1)

    issue_body = sys.argv[1]

    # Extract URLs
    urls = extract_urls_from_issue(issue_body)

    # Save to urls.txt
    with open('urls.txt', 'w', encoding='utf-8') as f:
        for url in urls[:50]:  # Limit to 50 URLs
            f.write(url + '\n')

    print(f"Extracted {len(urls)} URLs")
    print(f"Saved to urls.txt")

    # Show first few URLs for debugging
    if urls:
        print("First few URLs:")
        for url in urls[:3]:
            print(f"  {url}")
    else:
        print("No valid URLs found")

if __name__ == "__main__":
    main()
