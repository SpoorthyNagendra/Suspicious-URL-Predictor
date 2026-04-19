# 🔍 Suspicious URL Detection Pipeline

This project is a comprehensive security tool designed to detect, analyze, and cluster suspicious URLs using a combination of **Lexical Feature Extraction**, **Machine Learning (FastText)**, and **Graph-based Campaign Clustering**.

---

## 🚀 Getting Started

You can run this project either using **Docker** (recommended for consistency) or **Locally**.

### Option A: Docker (Recommended)
This is the easiest way to run the project without worrying about Python versions or dependencies.

1. **Install Docker Desktop** on your machine.
2. **Open a terminal** in the project folder.
3. **Run the application**:
   ```bash
   docker-compose up
   ```
4. **Access the UI**: Open [http://localhost:8501](http://localhost:8501) in your browser.

> [!IMPORTANT]
> If you make any changes to the source code (Python files, etc.), you must **rebuild** the image for the changes to take effect:
> ```bash
> docker-compose build
> ```

> [!TIP]
> Any data generated or models trained inside Docker are automatically saved to your local `data/` folder on your Mac/PC.

---

### Option B: Local Installation
If you prefer to run it natively:

1. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # Mac/Linux
   venv\Scripts\activate     # Windows
   ```
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the Streamlit Dashboard**:
   ```bash
   streamlit run app.py
   ```

---

## 📂 Data Requirements

Before running the pipeline, you need to manually download two essential datasets and place them in the `data/` folder. These files are ignored by GitHub due to their size.

1. **Malicious URLs (URLhaus)**:
   - **Download**: [URLhaus CSV Full](https://urlhaus.abuse.ch/api/#retrieve)
   - **Filename**: Save as `urlhaus.csv` in the `data/` directory.

2. **Benign URLs (Tranco Top 1M)**:
   - **Download**: [Tranco List](https://tranco-list.eu)
   - **Filename**: Save as `top-1m.csv` in the `data/` directory.
   - **Important**: Open this file and change the first line (header) to `id,url` so the scripts can read it correctly.

3. **FastText Model**:
   - If you already have a trained model (`fasttext_model.ftz`), place it inside the `data/` folder. If not, you can generate it using Step 3 of the process flow below.


---

## 🔄 Process Flow (Step-by-Step)

The application is designed as a pipeline. For the best results, follow this order in the Streamlit UI:

1. **Fetch Fresh URLs**: Downloads the latest malicious URLs from live APIs (URLHaus, PhishStats).
2. **Merge Dataset**: Merges your downloaded URLs with a benign dataset (Top 1M domains) to create a training file (`data/fasttextData.txt`).
3. **Run FastText Model**: Trains the machine learning model on your merged data. The model is saved to `data/fasttext_model.ftz`.
4. **Run Pipeline (Batch)**: Takes a list of URLs, extracts features, and uses the model to assign a **Risk Score** to each. Results are saved to `data/streamlit_scored_urls.csv`.
5. **Campaign Clustering**: Groups the scored URLs by shared patterns (regex) and infrastructure (SSL certificates, Page Titles) to identify coordinated attack campaigns.

---

## 📊 Extracted Features

The system converts every URL into a structured set of numerical features for analysis:

| Feature | Description |
|--------|------------|
| `url_length` | Total number of characters in URL |
| `num_digits` | Count of numeric characters (often used for obfuscation) |
| `num_special_chars` | Count of symbols like `/`, `?`, `=`, `@`, etc. |
| `num_subdomains` | Number of subdomain levels (e.g., `a.b.c.com`) |
| `has_https` | 1 if the URL uses HTTPS, 0 otherwise |
| `has_ip` | 1 if the URL contains an IP address instead of a domain |
| `num_hyphens` | Count of `-` characters |
| `num_dots` | Count of `.` characters |

---

---

## Core Methodology

### 1. Hybrid Scoring Engine
The system assigns a **Risk Score** (0-10+) using a hybrid approach:
*   **Machine Learning (40%)**: A FastText model trained on millions of URLs to detect subtle textual patterns.
*   **Heuristics (40%)**: Rule-based detection for typosquatting, brand similarity (Levenshtein distance), and suspicious TLDs.
*   **Infrastructure (20%)**: Checks for valid SSL certificates, IP-based hosting, and Page Title signatures.

### 2. Campaign Clustering Logic
Unlike standard detectors, this tool groups URLs into **Campaign Clusters**. If multiple domains share the same **SSL Certificate Fingerprint** or **HTML Page Title Hash**, they are linked together in a graph database. This reveals hidden infrastructure used by the same threat actor across different phishing domains.

---

## 📁 File Structure

- `app.py`: The main Streamlit dashboard.
- `docker-compose.yml`: Configuration for easy one-command startup.
- `data/`: **(Crucial)** This folder stores all your CSVs, training text files, and the trained `.ftz` model.
- `classifier.py`: The logic for calculating the final Risk Score.
- `feature_extractor.py`: The logic for lexical analysis of URLs.
- `campaign_clusters.py`: Graph-based analysis for identifying threat actors.

---

## 📝 Note on Permissions (Docker)
If you encounter a `PermissionError` while running Docker on Mac, run the following command in your terminal to ensure Docker can write to your data folder:
```bash
chmod -R 777 data
```
