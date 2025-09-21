#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import glob
import argparse
from datetime import datetime, timedelta

def cleanup_m3u_files(m3u_dir, days_old=30, keep_count=10, dry_run=False):
    """Clean up old M3U files based on age and count"""

    if not os.path.exists(m3u_dir):
        print(f"M3U directory {m3u_dir} does not exist")
        return

    # Get all M3U files
    m3u_files = glob.glob(os.path.join(m3u_dir, "*.m3u"))

    if not m3u_files:
        print("No M3U files found")
        return

    # Sort by modification time (newest first)
    m3u_files.sort(key=os.path.getmtime, reverse=True)

    # Calculate cutoff date
    cutoff_date = datetime.now() - timedelta(days=days_old)

    files_to_delete = []

    # Check files older than cutoff date
    for file_path in m3u_files:
        file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
        if file_time < cutoff_date:
            files_to_delete.append(file_path)

    # If we have more than keep_count files, delete the oldest ones
    if len(m3u_files) > keep_count:
        files_to_delete.extend(m3u_files[keep_count:])

    # Remove duplicates
    files_to_delete = list(set(files_to_delete))

    if not files_to_delete:
        print("No files to delete")
        return

    print(f"Found {len(files_to_delete)} files to delete:")
    for file_path in files_to_delete:
        file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
        file_size = os.path.getsize(file_path)
        print(f"  - {os.path.basename(file_path)} ({file_time.strftime('%Y-%m-%d %H:%M:%S')}, {file_size} bytes)")

    if dry_run:
        print("\nDRY RUN: No files were actually deleted")
        return

    # Confirm deletion
    response = input(f"\nDelete {len(files_to_delete)} files? (y/N): ")
    if response.lower() != 'y':
        print("Deletion cancelled")
        return

    # Delete files
    deleted_count = 0
    for file_path in files_to_delete:
        try:
            os.remove(file_path)
            deleted_count += 1
            print(f"Deleted: {os.path.basename(file_path)}")
        except Exception as e:
            print(f"Error deleting {os.path.basename(file_path)}: {e}")

    print(f"\nDeleted {deleted_count} files")

def main():
    """Main function"""
    parser = argparse.ArgumentParser(description='Clean up old M3U files')
    parser.add_argument('--m3u-dir', default='m3u', help='M3U directory (default: m3u)')
    parser.add_argument('--days', type=int, default=30, help='Delete files older than N days (default: 30)')
    parser.add_argument('--keep', type=int, default=10, help='Keep N most recent files (default: 10)')
    parser.add_argument('--dry-run', action='store_true', help='Show what would be deleted without actually deleting')

    args = parser.parse_args()

    # Get absolute path
    m3u_dir = os.path.abspath(args.m3u_dir)

    print(f"Cleaning up M3U files in: {m3u_dir}")
    print(f"Delete files older than: {args.days} days")
    print(f"Keep most recent: {args.keep} files")
    print(f"Dry run: {args.dry_run}")
    print("-" * 50)

    cleanup_m3u_files(m3u_dir, args.days, args.keep, args.dry_run)

if __name__ == "__main__":
    main()
