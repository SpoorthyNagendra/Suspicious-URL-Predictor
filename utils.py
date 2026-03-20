import hashlib


def hash_title(title):

    if not title:
        return None

    return hashlib.sha256(title.encode()).hexdigest()


def extract_cert_fingerprint(cert_response):

    try:
        return cert_response["certificate"]["fingerprint_sha256"]
    except:
        return None