#!/usr/bin/env python3
"""
Script untuk membersihkan entry yang tidak valid dari result.m3u
"""

import re
import os
from datetime import datetime

def clean_m3u_file(file_path):
    """Clean invalid entries from M3U file"""
    if not os.path.exists(file_path):
        print(f"File {file_path} tidak ditemukan!")
        return

    # Backup original file
    backup_path = f"{file_path}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    os.rename(file_path, backup_path)
    print(f"Backup dibuat: {backup_path}")

    valid_entries = []
    invalid_count = 0

    with open(backup_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    i = 0
    while i < len(lines):
        line = lines[i].strip()

        # Check if this is an EXTINF line
        if line.startswith('#EXTINF:'):
            # Check if this entry has valid information
            if ('tvg-name=""' in line or
                'group-title="Unknown Channel"' in line or
                'tvg-logo=""' in line):
                # This is an invalid entry, skip it and the next line (URL)
                print(f"Menghapus entry tidak valid: {line}")
                invalid_count += 1
                i += 2  # Skip both EXTINF and URL lines
                continue
            else:
                # Valid entry, keep it
                valid_entries.append(lines[i])
                if i + 1 < len(lines):
                    valid_entries.append(lines[i + 1])  # Add URL line too
                i += 2
        else:
            # Regular line, keep it
            valid_entries.append(lines[i])
            i += 1

    # Write cleaned content to new file
    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(valid_entries)

    print(f"✅ Pembersihan selesai!")
    print(f"📊 Entry tidak valid yang dihapus: {invalid_count}")
    print(f"📊 Total entry yang tersisa: {len([l for l in valid_entries if l.startswith('#EXTINF:')])}")

if __name__ == "__main__":
    m3u_file = "/Users/ibnulmutaki/Development/github/paquetil/vidm3u/result.m3u"
    clean_m3u_file(m3u_file)



