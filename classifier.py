def predict_url(features):
    '''Predicts whether a URL is suspicious or benign based on extracted features.'''

    score = 0

    if features["url_length"] > 75:
        score += 1

    if features["num_digits"] > 5:
        score += 1

    if features["num_subdomains"] > 2:
        score += 1

    if features["has_ip"] == 1:
        score += 2
        
    if features["ip_lookup_success"] == 0:
        score += 1

    if features["has_suspicious_keyword"]==1:
        score += 2
    
    if features["suspicious_tld"] == 1:
        score += 2

    if features["has_https"] == 0:
        score += 1

    if features["is_exact_brand"] == 1:
        score -= 2

    elif features["brand_similarity"] > 0.8:
        score += 3

    elif features["brand_similarity"] > 0.7:
        score += 2

    if features["cert_fingerprint"] == None:
        score += 1

    if features["title_hash"] == None:
        score += 1
    
    if features["digit_ratio"] > 0.2:
        score += 2
    
    print(f"Score: {score}")


    if score >= 2:
        return "Suspicious"
    return "Benign"