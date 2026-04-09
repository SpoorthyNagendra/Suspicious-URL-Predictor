from urllib.parse import urlparse

from feature_extractor import extract_url_features
from netstar_api import get_title, get_cert, get_ip_info
from utils import hash_title, extract_cert_fingerprint
from classifier import predict_url


def process_url(url):
    '''Processes a URL to extract features and make a phishing prediction.'''
    
    
    try:
        host = urlparse(url).netloc
        if not host:
            print(f" [!]Skipping invalid url: {url}")
            return None
        
        url_features = extract_url_features(url)
        if url_features is None:
            return None
        
        #Netstar API calls
        title_data = get_title(host)
        cert_data = get_cert(host)
        ip_data = get_ip_info(host)

        #safety unpack - any of these could be None if API call fails
        ip_lookup_success = ( 1 if ip_data and ip_data[0].get("status",0) == 1 else 0 )
        title = title_data[0].get("title", "") if title_data else ""
        title_hash = hash_title(title)
        cert_fp = extract_cert_fingerprint(cert_data)
        features = {
            **url_features,
            "title_hash": title_hash,
            "cert_fingerprint": cert_fp,
            "ip_lookup_success": ip_lookup_success,
        }
        return features
    
    except Exception as e:
        print(f" [!]Error processing url {url}: {e}")
        return None
    
if __name__ == "__main__":
    url = input("Enter URL: ").strip()
    print("\n[*]Extracting features...")
    features = process_url(url)
    if features is None:
        print(" [!]Could not process URL. Check the URL format and API connectivity.")
    else:
        print("\nExtracted Features:")
        for key, value in features.items():
            print(f" {key}: {value}")

        prediction = predict_url(features)
        print(f"\nPrediction: {prediction}")        
        

