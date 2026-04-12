# Suspicious-URL-Capstone


## URL Feature Extraction for Suspicious URL Detection

This module extracts structural (**lexical**) features from a given URL.  
These features are widely used in cybersecurity and machine learning systems to identify potentially suspicious or malicious URLs.

---

## Overview

The code processes a URL string and converts it into a structured set of numerical features.  
These features describe patterns related to:

- URL length  
- Character composition  
- Domain structure  

The extracted features can be used as input to:
- Machine learning models  
- Rule-based detection systems  

---

## Extracted Features

### Feature Summary

| Feature | Description | Output Type |
|--------|------------|------------|
| `url_length` | Total number of characters in URL | Integer |
| `num_digits` | Count of numeric characters | Integer |
| `num_special_chars` | Count of non-alphanumeric characters | Integer |
| `num_subdomains` | Number of subdomain levels | Integer |
| `has_https` | Whether HTTPS is used | 0 or 1 |
| `has_ip` | Whether URL contains an IP address | 0 or 1 |
| `num_hyphens` | Count of '-' characters | Integer |
| `num_dots` | Count of '.' characters | Integer |

---

## 🔎 Feature Computation

### 1. URL Length
```python
len(url)
```
- Measures total number of characters in the URL
- Longer URLs may indicate obfuscation or hidden parameters
### 2. Number of Digits
```python
sum(c.isdigit() for c in url)
```
- Counts numeric characters in the URL
- Numbers are often used to mimic legitimate domains
### 3. Number of Special Characters
```python
len(re.findall(r"[^a-zA-Z0-9]", url))
```
- Counts non-alphanumeric characters
- Includes symbols such as /, ?, =, -, @, etc.

### 4. Number of Subdomains
```python
len(ext.subdomain.split(".")) if ext.subdomain else 0
```
- Counts the number of subdomain levels before the main domain
  
mail.google.com        → 1
a.b.c.example.com     → 3

### 5. HTTPS Usage
1 if parsed.scheme == "https" else 0
- Indicates whether the URL uses HTTPS

| Value	| Meaning |
|--------|---------|
|1|HTTPS present|
|0|HTTP or other|

### 6. IP Address in URL
1 if re.search(r"\d+\.\d+\.\d+\.\d+", url) else 0
- Detects presence of an IPv4 address instead of a domain name

Examples:
http://192.168.1.1/login → 1
https://example.com      → 0

### 7. Number of Hyphens
url.count("-")
- Counts occurrences of the - character

### 8. Number of Dots
url.count(".")
- Counts occurrences of .
- Indicates domain and subdomain depth

---

## FastText Model (URL Classification)

This project also uses a FastText supervised model to classify URLs as:
- Malicious
- Benign

The model learns from labeled URL data and captures textual patterns in URLs.

### Overview

FastText is trained on a dataset of labeled URLs and is used to:
- Learn common patterns in malicious URLs
- Provide an additional classification signal
- Support rule-based scoring

### Training Dataset Format

The dataset is formatted for FastText using the following structure:

```
__label__malicious http://example.com/login
__label__clean https://google.com
```

Each line contains:
- A label (__label__malicious or __label__clean)
- A URL

### Model Usage

The FastText model can:
- Predict whether a URL is malicious
- Output a confidence score
- Complement rule-based detection

### Running FastText

1. **Train the Model**
   ```bash
   python fasttext_classifier.py
   ```

   What it does:
   - Loads labeled dataset
   - Splits into train/test sets
   - Trains FastText model

2. **Predict on URLs**

   The model can be used to:
   - Classify URLs
   - Generate probability scores

### Integration with Pipeline

FastText is used alongside:
- Feature extraction (feature_extractor.py)
- Rule-based scoring (classifier.py)

Together they provide:
- Pattern-based detection
- Statistical learning

### Full Pipeline Execution

**Step 1 — Fetch Data**
```bash
python data_fetcher.py
```

**Step 2 — Score URLs**
```bash
python pipeline.py
```

**Step 3 — Cluster URLs**
```bash
python campaign_clusters.py
```

**Final Flow:**
Fetch URLs → Extract Features → Score URLs → Cluster Patterns → Analyze Insights

### Notes

- FastText model is optional for clustering phase
- Main detection relies on:
  - feature extraction
  - rule-based scoring
- FastText helps improve classification understanding

### Summary

This project combines:
- Lexical feature extraction
- Machine learning (FastText)
- Rule-based scoring
- Graph + pattern clustering

to detect and analyze suspicious URLs.



