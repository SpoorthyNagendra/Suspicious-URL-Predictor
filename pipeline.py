import pandas as pd
import time
from main import process_url
from classifier import compute_score, get_confidence_tier
import random

def load_urls(file_path):
    with open(file_path, 'r', encoding="utf-8") as f:
        urls = [line.strip() for line in f if line.strip()]
    print(f"[+] Loaded {len(urls)} URLs from {file_path}")    
    return urls

def run_batch(urls, delay = 0.5):
    results = []
    total = len(urls)
    for i,url in enumerate(urls, start=1):
        print(f"\n{i}/{total}] Processing: {url}")
        features = process_url(url)

        if features is None:
            results.append({
                "url": url,
                "score": None,
                "tier": "Error",
                "label": "Error"
            })
            continue
        score = compute_score(features)
        tier = get_confidence_tier(score)
        label = "Suspicious" if score >= 2 else "Benign"

        print(f" Score: {score} | Tier: {tier}")
        row = {
            "url": url,
            "score": score,
            "tier": tier,
            "label": label,
            **features
        }
        results.append(row)
        time.sleep(delay)

    return results   

def save_results(results, output_path = "data/scored_urls.csv"):
    df = pd.DataFrame(results)
    priority_cols = ["url", "score", "tier", "label"]
    other_cols = [c for c in df.columns if not c in priority_cols]
    df = df[priority_cols + other_cols]
    df.to_csv(output_path, index=False)
    print(f"\n[+] Results saved to '{output_path}'")
    print(f" Total URLs processed: {len(df)}")
    print(f" Tier Breakdown:\n{df['tier'].value_counts().to_string()}")
    return df

if __name__ == "__main__":
    input_file  = input("Enter path to URL list (one URL per line): ").strip()
    output_file = input("Enter output CSV path [default: data/scored_urls.csv]: ").strip()
    if not output_file:
        output_file = "data/scored_urls.csv"

    urls    = load_urls(input_file)
    try:
        num_urls = input(f'Enter how many URLs you want to use (loaded {len(urls)}): ')
        urls = random.sample(urls, int(num_urls))
    except:
        print('Invalid number entered, using all URLS')
    results = run_batch(urls)  
    df      = save_results(results, output_file)
    print("\n[+] Preview of first 5 rows:")
    print(df.head().to_string())


