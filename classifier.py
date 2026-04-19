import fasttext

def compute_score(features):
    '''Computes a suspiciousness score for a URL based on extracted features.'''
    fasttext_model = fasttext.load_model('data/fasttext_model.ftz')
    score = 0

    if 'malicious' in fasttext_model.predict(features["url"]):
        score += 2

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
    
    return score

def get_confidence_tier(score):
    if score>= 8:
        return "Highly Suspicious"
    elif score >= 5:
        return "Moderately Suspicious"
    elif score >= 2:
        return "Low Suspicious"
    else:
        return "Benign"
    
def predict_url(features):
    score = compute_score(features)
    tier = get_confidence_tier(score)
    label = "Suspicious" if score >= 2 else "Benign"

    print(f" Score: {score} | Tier: {tier} | Label: {label}")   
    return {"score": score, "tier": tier, "label": label}
