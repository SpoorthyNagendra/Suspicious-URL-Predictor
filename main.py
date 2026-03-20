from urllib.parse import urlparse

from feature_extractor import extract_url_features
from netstar_api import get_title, get_cert, get_ip_info
from utils import hash_title, extract_cert_fingerprint
from classifier import predict_url


def process_url(url):
    '''Processes a URL to extract features and make a phishing prediction.'''
    
    host = urlparse(url).netloc
    print(host)
    # URL features
    url_features = extract_url_features(url)

    # NetSTAR API calls
    title_data = get_title(host)
    cert_data = get_cert(host)
    ip_data = get_ip_info(host)

    print("IP DATA:", ip_data)

    if ip_data and ip_data[0].get("status", 0) == 1:
        ip_lookup_success = 1
    else:
        ip_lookup_success = 0
 
    title = title_data[0].get("title", "")
    print(title_data)
    title_hash = hash_title(title)

    cert_fp = extract_cert_fingerprint(cert_data)


    features = {
        **url_features,
        "title_hash": title_hash,
        "cert_fingerprint": cert_fp,
        "ip_lookup_success": ip_lookup_success
    }

    return features


if __name__ == "__main__":

    url = input("Enter URL: ")

    features = process_url(url)

    print("\nExtracted Features:")
    print(features)

    prediction = predict_url(features)

    print("\nPrediction:", prediction)