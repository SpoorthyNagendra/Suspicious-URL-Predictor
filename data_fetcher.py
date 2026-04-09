import requests
import re
import time

SOURCES = {
    "urlhaus": "https://urlhaus.abuse.ch/downloads/text_online/",
    "openphish": "https://raw.githubusercontent.com/openphish/public_feed/refs/heads/main/feed.txt",
    "phishstats": "https://api.phishstats.info/api/phishing?_sort=id",
}

def fetch_urlhaus():
    ''' Fetch live url from urlhaus'''
    print("[*] Fetching live URLs from URLHaus...")
    try:
        r = requests.get(SOURCES["urlhaus"], timeout = 15)
        r.raise_for_status()
        urls = [
            line.strip()
            for line in r.text.splitlines()
            if line.strip() and not line.startswith("#")
        ]
        print(f" [+]URLHaus: {len(urls)} URLs fetched")
        return urls
    except Exception as e:
        print(f"    [!] URLhaus failed: {e}")
        return []
 
def fetch_openphish():
    ''' Fetch Phishing URLs from OpenPhish Public Feed'''
    print("[*] Fetching live URLs from OpenPhish...")
    try:
        r = requests.get(SOURCES["openphish"], timeout = 15)
        r.raise_for_status()
        urls = [
            line.strip()
            for line in r.text.splitlines()
            if line.strip() and not line.startswith("#")
        ]
        print(f" [+]OpenPhish: {len(urls)} URLs fetched")
        return urls
    except Exception as e:
        print(f"    [!] OpenPhish failed: {e}")
        return []
    
def fetch_phishstats(limit = 500):
    ''' Fetch Phishing URLs from PhishStats API'''
    print("[*] Fetching live URLs from PhishStats...")
    try:
        r = requests.get(SOURCES["phishstats"], timeout = 15)
        r.raise_for_status()
        data = r.json()
        urls = [
            entry["url"]
            for entry in data
            if isinstance(entry, dict) and "url" in entry
        ][:limit]
        print(f" [+]PhishStats: {len(urls)} URLs fetched")
        return urls
    except Exception as e:
        print(f"    [!] PhishStats failed: {e}")
        return []
    
def normalize_url(url):
    ''' Ensure URL has http:// or https:// prefix'''
    url = url.strip()
    if not url:
        return None
    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url
    return url 

def is_valid_url(url):
    ''' Basic validation : must have a scheme and a domain'''
    pattern = re.compile(
        r'^https?://'
        r'([a-zA-Z0-9\-._~:/?#\[\]@!$&\'()*+,;=%]+)'
    )
    return bool(pattern.match(url))

def clean_urls(raw_urls):
    ''' Normalize, validate and deduplicate URLs'''
    seen = set()
    cleaned = []
    for url in raw_urls:
        url = normalize_url(url)
        if url is None:
            continue
        if not is_valid_url(url):
            continue
        if url in seen:
            continue
        seen.add(url)
        cleaned.append(url)
    return cleaned

def save_urls(urls, output_path= "data/live_urls.txt"):
    ''' Save cleaned URLs to output file'''
    import os
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        for url in urls:
            f.write(url + "\n")
        print(f"\n[+] Saved {len(urls)} URLs to '{output_path}' ")

def fetch_all(output_path="data/live_urls.txt"):
    """Run all fetchers, clean results, and save."""
    print("=" * 50)
    print("  Suspicious URL Data Fetcher")
    print("=" * 50)
 
    raw = []
    raw += fetch_urlhaus()
    time.sleep(1)
    raw += fetch_openphish()
    time.sleep(1)
    raw += fetch_phishstats()
 
    print(f"\n[*] Total raw URLs collected: {len(raw)}")
    cleaned = clean_urls(raw)
    print(f"[*] After cleaning & dedup:   {len(cleaned)}")
 
    save_urls(cleaned, output_path)
    return cleaned
 
 
if __name__ == "__main__":
    output = input("Enter output path [default: data/live_urls.txt]: ").strip()
    if not output:
        output = "data/live_urls.txt"
    fetch_all(output)
             

   

