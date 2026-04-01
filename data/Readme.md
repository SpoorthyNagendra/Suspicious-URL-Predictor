# Suspicious URL Capstone

## Overview

This explains how to build a dataset of malicious and benign URLs and prepares it for downstream processing using fastText and feature extraction workflows.

---

## Data Setup

### 1. Download Malicious URL Dataset

Download the URLhaus full dataset (no account required):

- Source: https://urlhaus.abuse.ch/api/#retrieve
- Description: Approximately 2 million labeled malicious URLs in CSV format

Place the downloaded file in the `data/` directory.

---

### 2. Download Benign URL Dataset

Download the Tranco Top 1M list:

- Source: https://tranco-list.eu
- Description: Ranked list of popular, benign domains

Place the downloaded file in the `data/` directory.

---

### 3. Prepare Tranco Dataset

Modify the first line (header) of the Tranco dataset to:

id,urls

---

### 4. Generate Combined Dataset

Run the dataset creation script:

python create_dataset.py

Provide the paths to both the malicious and benign datasets when prompted.

This will generate:

data/fasttextData.txt

---

### 5. Feature Extraction

Run the feature extraction script:

python feature_extractor.py

Provide the path to `fasttextData.txt` when prompted.

---

## Notes

- Ensure all datasets are placed in the `data/` directory before running scripts.
- The generated `fasttextData.txt` file is formatted for fastText supervised learning.
- Scripts assume UTF-8 encoding for all input and output files.
