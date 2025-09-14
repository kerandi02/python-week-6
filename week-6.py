#!/usr/bin/env python3
"""
Ubuntu-Inspired Image Fetcher
"I am because we are" 🌍
- Downloads single or multiple images
- Shows progress for large files
- Accepts URL(s) from command line or text file
"""

import os
import re
import sys
import time
import mimetypes
from urllib.parse import urlparse, unquote
import requests
from requests.exceptions import RequestException

DEST_DIR = "Fetched_Images"

def get_filename_from_cd(content_disposition):
    if not content_disposition:
        return None
    m = re.search(r'filename\*\s*=\s*([^;]+)', content_disposition, flags=re.IGNORECASE)
    if m:
        val = re.sub(r"^[A-Za-z0-9_-]+''", '', m.group(1).strip())
        return unquote(val.strip('"'))
    m = re.search(r'filename\s*=\s*"?(?P<name>[^\";]+)"?', content_disposition, flags=re.IGNORECASE)
    if m:
        return unquote(m.group('name').strip().strip('"'))
    return None

def sanitize_filename(name):
    return re.sub(r'[^A-Za-z0-9._-]', '_', name.replace('/', '_').replace('\\', '_'))

def unique_filepath(directory, filename):
    base, ext = os.path.splitext(filename)
    candidate = os.path.join(directory, filename)
    counter = 1
    while os.path.exists(candidate):
        candidate = os.path.join(directory, f"{base}_{counter}{ext}")
        counter += 1
    return candidate

def download_image(url):
    os.makedirs(DEST_DIR, exist_ok=True)
    try:
        resp = requests.get(url, stream=True, timeout=15)
        resp.raise_for_status()
    except RequestException as e:
        print(f"[Error] Could not fetch {url}: {e}")
        return None

    content_type = resp.headers.get('Content-Type', '')
    if not content_type.lower().startswith('image/'):
        print(f"[Error] {url} is not an image (Content-Type: {content_type}).")
        return None

    filename = get_filename_from_cd(resp.headers.get('Content-Disposition', ''))
    if not filename:
        parsed = urlparse(resp.url)
        filename = unquote(os.path.basename(parsed.path))
    if not filename or '.' not in filename:
        ext = mimetypes.guess_extension(content_type.split(';')[0].strip()) or '.jpg'
        filename = f"image_{int(time.time())}{ext}"

    filepath = unique_filepath(DEST_DIR, sanitize_filename(filename))

    total_size = int(resp.headers.get('Content-Length', 0))
    downloaded = 0

    try:
        with open(filepath, 'wb') as f:
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size:
                        percent = (downloaded / total_size) * 100
                        print(f"\rDownloading {filename} — {percent:.2f}% complete", end="")
        print(f"\n✅ Saved: {filepath}")
    except Exception as e:
        print(f"[Error] Saving failed for {url}: {e}")
        if os.path.exists(filepath):
            os.remove(filepath)
        return None

    return filepath

def process_urls(urls):
    for url in urls:
        url = url.strip()
        if url:
            download_image(url)

def main():
    print("Ubuntu Image Fetcher — 'I am because we are' 🌍")

    # --- Command-line options ---
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if os.path.isfile(arg):
            with open(arg, "r") as f:
                urls = f.readlines()
            process_urls(urls)
        else:
            process_urls([arg])
    else:
        # Interactive mode
        url = input("Enter an image URL (or path to .txt file with URLs): ").strip()
        if not url:
            print("No input provided. Exiting.")
            return
        if os.path.isfile(url):
            with open(url, "r") as f:
                urls = f.readlines()
            process_urls(urls)
        else:
            process_urls([url])

if __name__ == "__main__":
    main()
