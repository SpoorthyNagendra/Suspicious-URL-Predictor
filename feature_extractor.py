import re
import tldextract
from urllib.parse import urlparse
from difflib import SequenceMatcher


def extract_url_features(url):
    '''Extracts features from a URL for phishing detection.'''
    try:

        parsed = urlparse(url)
        ext = tldextract.extract(url)

        features = {}
        # ----URL -----
        features["url"] = url
        # ----URL length -----
        features["url_length"] = len(url)

        # ----Number of digits in URL -----
        features["num_digits"] = sum(c.isdigit() for c in url)

        # -----Number of special characters in URL -----
        features["num_special_chars"] = len(re.findall(r"[^a-zA-Z0-9]", url))

        # -----Number of subdomains -----
        features["num_subdomains"] = len(ext.subdomain.split(".")) if ext.subdomain else 0

        # -----Presence of HTTPS -----
        features["has_https"] = 1 if parsed.scheme == "https" else 0

        # ------Presence of IP address in URL -----
        features["has_ip"] = 1 if re.search(r"\d+\.\d+\.\d+\.\d+", url) else 0

        # -----Number of hyphens and dots in URL -----
        features["num_hyphens"] = url.count("-")

        # -----Number of dots in URL -----
        features["num_dots"] = url.count(".")

        # -----Presence of suspicious keywords in URL -----
        suspicious_keywords = [
            "login", "verify", "secure", "account", "update",
            "bank", "signin", "confirm"
        ]

        # Check if any suspicious keyword is present in the URL (case-insensitive)
        features["has_suspicious_keyword"] = int(
            any(word in url.lower() for word in suspicious_keywords)
        )

        # -----Suspicious TLDs -----
        suspicious_tlds = ["xyz", "top", "ru", "tk", "ml", "ws", "cf", "gq"]

        features["suspicious_tld"] = int(ext.suffix in suspicious_tlds)

        features["digit_ratio"] = features["num_digits"] / features["url_length"]

        def similarity(a, b):
            '''Calculates the similarity ratio between two strings.'''
            return SequenceMatcher(None, a, b).ratio()

        # -----Similarity to popular brand names-----
        brands = ["google", "facebook", "amazon", "paypal", "microsoft", "apple", "netflix", "linkedin"]
        domain = ext.domain.lower()

        # Calculate the maximum similarity to any of the popular brands
        features["brand_similarity"] = max(
            similarity(domain, b) for b in brands
            )  

        #  exact brand match
        features["is_exact_brand"] = int(domain in brands)

    except Exception as e:
        print(f"Error extracting URL features: {e}")
        return None

    return features
