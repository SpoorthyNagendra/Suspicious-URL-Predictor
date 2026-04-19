import re
import pandas as pd
import networkx as nx
from urllib.parse import urlparse
 
 
# ─────────────────────────────────────────────
#  SECTION 1: Infrastructure Clustering
#  Links domains that share the same title hash
#  or SSL certificate fingerprint.
#  Detects: shared hosting, reused templates,
#  same threat actor infrastructure.
# ─────────────────────────────────────────────
 
def build_campaign_graph(data):
    """
    Build a graph linking domains to domains via shared title_hash or cert_fingerprint.
    Only domain nodes exist in the graph — hashes are used as grouping keys only.
    data - list of dicts with keys: domain, title_hash, cert_fingerprint
    """
    G = nx.Graph()
 
    # Group domains by shared title_hash and cert_fingerprint
    title_hash_map = {}
    cert_fp_map = {}
 
    for item in data:
        domain = item["domain"]
        title_hash = item["title_hash"]
        cert_fp = item["cert_fingerprint"]
 
        # Always add domain as a node
        G.add_node(domain)
 
        if title_hash:
            title_hash_map.setdefault(title_hash, []).append(domain)
 
        if cert_fp:
            cert_fp_map.setdefault(cert_fp, []).append(domain)
 
    # Connect all domains that share the same title_hash
    for domains in title_hash_map.values():
        for i in range(len(domains)):
            for j in range(i + 1, len(domains)):
                G.add_edge(domains[i], domains[j])
 
    # Connect all domains that share the same cert_fingerprint
    for domains in cert_fp_map.values():
        for i in range(len(domains)):
            for j in range(i + 1, len(domains)):
                G.add_edge(domains[i], domains[j])
 
    return G
 
 
def get_campaign_clusters(graph):
    """Return list of connected components (infrastructure clusters)."""
    return list(nx.connected_components(graph))
 
 
# ─────────────────────────────────────────────
#  SECTION 2: Pattern-Based Clustering
#  Assigns a cluster label to each URL based
#  on what its structure looks like.
#  Detects: botnet payloads, phishing kits,
#  GitHub abuse, malware distributions, etc.
# ─────────────────────────────────────────────
 
# UUID pattern seen in shared phishing infrastructure paths
UUID_PATTERN = re.compile(
    r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}',
    re.IGNORECASE
)
 
# Architecture suffixes served by malware C2 servers
MALWARE_ARCH = re.compile(
    r'\.(arm\d*|mips(el)?|x86|sh\d|m68k|ppc|mpsl|spc)$',
    re.IGNORECASE
)
 
# Shell/script and binary payloads
BINARY_PAYLOAD = re.compile(r'\.(sh|ps1|bat|cmd|exe|msi|apk)$', re.IGNORECASE)
 
# GitHub raw content abuse
GITHUB_DOMAINS = {"github.com", "raw.githubusercontent.com"}
 
# Suspicious payload delivery via GitHub (fake software/games/malware)
GITHUB_PAYLOAD = re.compile(r'\.(zip|exe|rar|7z)$', re.IGNORECASE)
 
# IP + high port pattern (IoT botnet C2)
IP_PORT_PATTERN = re.compile(r'^\d+\.\d+\.\d+\.\d+:\d{4,5}$')
 
# Botnet loader paths — very strong signal from your data
BOTNET_LOADER_PATH = re.compile(r'^/(\.i|i|bin\.sh|mozi\.[a-z])$', re.IGNORECASE)
 
# US state names used as geo-targeted payload paths
US_STATES = re.compile(
    r'/(alabama|alaska|arizona|arkansas|california|colorado|connecticut|'
    r'delaware|florida|georgia|hawaii|idaho|illinois|indiana|iowa|kansas|'
    r'kentucky|louisiana|maine|maryland|massachusetts|michigan|minnesota|'
    r'mississippi|missouri|montana|nebraska|nevada|ohio|oklahoma|oregon|'
    r'pennsylvania|tennessee|texas|utah|vermont|virginia|washington|wisconsin|wyoming)$',
    re.IGNORECASE
)
 
 
def assign_pattern_cluster(url):
    """
    Assign a cluster label to a URL based on pattern matching.
    Returns a cluster name string.
    """
    try:
        parsed = urlparse(url)
        host = parsed.netloc
        path = parsed.path
 
        # --- Cluster 1: IoT Botnet C2 ---
        # Raw IP + high port serving any path, OR
        # any IP serving the known botnet loader paths /i or /bin.sh
        ip_only = re.match(r'^\d+\.\d+\.\d+\.\d+$', host)
        if IP_PORT_PATTERN.match(host) or (ip_only and BOTNET_LOADER_PATH.match(path)):
            return "IoT Botnet C2"
 
        # --- Cluster 2: Malware Payload Distribution ---
        # Raw IP (no port) serving architecture-specific binaries
        if ip_only and (MALWARE_ARCH.search(path) or BINARY_PAYLOAD.search(path)):
            return "Malware Payload Distribution"
 
        # --- Cluster 3: Geo-Targeted Malware ---
        # Raw IP serving US state names as paths
        if ip_only and US_STATES.search(path):
            return "Geo-Targeted Malware"
 
        # --- Cluster 4: Shared Phishing Infrastructure ---
        # Long path containing a UUID (shared phishing kit fingerprint)
        if UUID_PATTERN.search(path):
            return "Shared Phishing Infrastructure"
 
        # --- Cluster 5: GitHub Abuse (Payload Delivery) ---
        # Legitimate GitHub domains hosting suspicious payloads
        base_host = host.replace("www.", "")
        if base_host in GITHUB_DOMAINS and GITHUB_PAYLOAD.search(path):
            return "GitHub Abuse - Payload Delivery"
 
        # --- Cluster 6: Executable / Script Delivery ---
        # Non-IP domains serving shell/script/binary payloads
        if BINARY_PAYLOAD.search(path):
            return "Executable / Script Delivery"
 
        # --- Cluster 7: Suspicious Domain - No Clear Pattern ---
        return "Suspicious - Uncategorized"
 
    except Exception as e:
        print(f"[!] Error on URL {url}: {e}")
        return "Suspicious - Uncategorized"
 
 
# ─────────────────────────────────────────────
#  SECTION 3: Main Entry Point
#  Reads scored_urls.csv, assigns pattern
#  clusters, runs infrastructure clustering,
#  merges both, saves clustered_urls.csv.
# ─────────────────────────────────────────────
 
def run_clustering(input_path="data/scored_urls.csv",
                   output_path="data/clustered_urls.csv"):
    """
    Full clustering pipeline:
    1. Load scored URLs
    2. Assign pattern-based cluster labels
    3. Run infrastructure graph clustering
    4. Merge and save results
    """
    print(f"[*] Loading scored URLs from '{input_path}'...")
    df = pd.read_csv(input_path)
    print(f"    [+] {len(df)} URLs loaded")
 
    # --- Pattern clustering ---
    print("[*] Assigning pattern clusters...")
    df["pattern_cluster"] = df["url"].apply(assign_pattern_cluster)
 
    # --- Infrastructure clustering ---
    print("[*] Building infrastructure graph...")
    records = []
    for _, row in df.iterrows():
        parsed = urlparse(str(row["url"]))
        records.append({
            "domain": parsed.netloc,
            "title_hash": row.get("title_hash") if pd.notna(row.get("title_hash")) else None,
            "cert_fingerprint": row.get("cert_fingerprint") if pd.notna(row.get("cert_fingerprint")) else None,
        })
 
    graph = build_campaign_graph(records)
    infra_clusters = get_campaign_clusters(graph)
 
    # Map each domain to its infrastructure cluster ID
    domain_to_infra = {}
    for cluster_id, component in enumerate(infra_clusters):
        for node in component:
            domain_to_infra[node] = cluster_id
 
    df["infra_cluster_id"] = df["url"].apply(
        lambda u: domain_to_infra.get(urlparse(u).netloc, -1)
    )
 
    # --- Save ---
    df.to_csv(output_path, index=False)
    print(f"\n[+] Clustered results saved to '{output_path}'")
    print(f"    Total URLs: {len(df)}")
 
    # --- Cluster Summary Metrics ---
    print("\n" + "=" * 60)
    print("  CLUSTER SUMMARY")
    print("=" * 60)
 
    summary = (
        df.groupby("pattern_cluster")
        .agg(
            count=("url", "count"),
            avg_score=("score", "mean"),
            max_score=("score", "max"),
            min_score=("score", "min"),
            dominant_tier=("tier", lambda x: x.mode()[0] if not x.empty else "N/A"),
        )
        .sort_values("count", ascending=False)
        .reset_index()
    )
 
    for _, row in summary.iterrows():
        print(f"\n  Cluster       : {row['pattern_cluster']}")
        print(f"  Size          : {int(row['count'])} URLs")
        print(f"  Avg Score     : {row['avg_score']:.2f}  |  Min: {int(row['min_score'])}  |  Max: {int(row['max_score'])}")
        print(f"  Dominant Tier : {row['dominant_tier']}")
 
    print(f"\n[+] Infrastructure Clusters Found: {len(infra_clusters)}")
 
    return df
 
 
if __name__ == "__main__":
    input_path = input("Enter path to scored CSV [default: data/scored_urls.csv]: ").strip()
    if not input_path:
        input_path = "data/scored_urls.csv"
 
    output_path = input("Enter output path [default: data/clustered_urls.csv]: ").strip()
    if not output_path:
        output_path = "data/clustered_urls.csv"
 
    run_clustering(input_path, output_path)
 