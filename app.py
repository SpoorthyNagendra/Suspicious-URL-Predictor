import streamlit as st
import pandas as pd
import random
import time
import os
import subprocess

# Import functions from existing files
from data_fetcher import fetch_all
from feature_extractor import extract_url_features
from main import process_url
from pipeline import load_urls, run_batch
import fasttext_classifier
from classifier import compute_score, get_confidence_tier, predict_url
from campaign_clusters import run_clustering, build_campaign_graph

import matplotlib.pyplot as plt
import networkx as nx
import altair as alt
from urllib.parse import urlparse

st.set_page_config(page_title="Suspicious URL Detector", layout="wide", page_icon="🔍")

# Custom CSS for better aesthetics
st.markdown("""
<style>
    .reportview-container {
        background: #f0f2f6
    }
    .main {
        background-color: #ffffff;
        padding: 2rem;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    h1, h2, h3 {
        color: #1e3a8a;
    }
    .stButton>button {
        background-color: #3b82f6;
        color: white;
        border-radius: 8px;
        border: none;
        padding: 10px 24px;
        font-weight: bold;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #2563eb;
        transform: translateY(-2px);
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    .stAlert {
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)


st.title("🔍 Suspicious URL Detection Pipeline")
st.markdown("This application stitches together the standalone modules of the Suspicious URL Capstone project into a unified, interactive interface.")
st.markdown("---")

# Sidebar for navigation or options
with st.sidebar:
    st.image("https://img.icons8.com/color/96/000000/security-checked.png", width=100)
    st.header("Navigation Menu")
    st.markdown("Select a module to run:")
    menu = st.radio(
        "",
        (
            "1. Extract Features & Predict",
            "2. Fetch Fresh URLs",
            "3. Merge Dataset",
            "4. Run FastText Model",
            "5. Run Pipeline (Batch)",
            "6. Campaign Clustering"
        ),
        label_visibility="collapsed"
    )

if menu == "1. Extract Features & Predict":
    st.header("Extract Features & Predict (Single URL)")
    st.markdown("Analyze a single URL using heuristic feature extraction and the trained FastText model.")
    
    url_input = st.text_input("Enter a URL to analyze:", placeholder="https://example.com")
    
    if st.button("Analyze URL", use_container_width=True):  
        if url_input:
            with st.spinner("Extracting features and querying NetSTAR APIs..."):
                features = process_url(url_input)
                if features:
                    st.success("✅ Features extracted successfully!")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.subheader("📊 Extracted Features")
                        st.json(features)
                    
                    with col2:
                        st.subheader("🎯 Prediction Result")
                        prediction = predict_url(features)
                        
                        score = prediction['score']
                        tier = prediction['tier']
                        label = prediction['label']
                        
                        st.metric(label="Risk Score", value=score)
                        
                        if label == "Suspicious":
                            st.error(f"🚨 **Classification:** {label}")
                        else:
                            st.success(f"✅ **Classification:** {label}")
                            
                        st.warning(f"⚠️ **Confidence Tier:** {tier}")
                else:
                    st.error("❌ Could not process URL. Check the URL format and API connectivity.")
        else:
            st.warning("⚠️ Please enter a URL first.")

elif menu == "2. Fetch Fresh URLs":
    st.header("Fetch Fresh URLs")
    st.markdown("Fetch the latest malicious URLs from URLHaus, OpenPhish, and PhishStats APIs.")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        output_path = st.text_input("Output File Path", value="data/live_urls.txt")
    
    if st.button("Fetch Fresh URLs", use_container_width=True):
        with st.spinner("Fetching and cleaning URLs... this may take a moment."):
            cleaned_urls = fetch_all(output_path)
            st.success(f"✅ Successfully fetched and cleaned {len(cleaned_urls)} URLs!")
            st.info(f"💾 Saved to `{output_path}`")
            
            if cleaned_urls:
                st.subheader("Preview of Fetched URLs:")
                df_urls = pd.DataFrame(cleaned_urls, columns=["URL"])
                st.dataframe(df_urls.head(20), use_container_width=True)

elif menu == "3. Merge Dataset":
    st.header("Merge Dataset for Training")
    st.markdown("Merge benign and suspicious datasets (`top-1m.csv` and `urlhaus.csv`) into a single file for FastText training.")
    
    col1, col2 = st.columns([3, 1])
    with col1:
        output_path = st.text_input("Output File Path", value="data/fasttextData.txt")
    with col2:
        add_scheme = st.radio("Randomize http/https for benign data?", ("Y", "N"), index=1)
    
    if st.button("Merge & Prepare Data", use_container_width=True):
        with st.spinner("Merging datasets and formatting... this may take a few minutes for large files."):
            try:
                # Run the script as a subprocess and feed the required inputs
                input_str = f"data/urlhaus.csv\ndata/top-1m.csv\n{add_scheme}\n"
                
                # Use python executable from the environment running streamlit
                process = subprocess.run(
                    [os.sys.executable, "create_dataset.py"],
                    input=input_str,
                    text=True,
                    capture_output=True
                )
                
                if process.returncode == 0:
                    st.success("✅ Successfully prepared data!")
                    st.info(f"💾 Saved to `{output_path}`")
                    
                    if os.path.exists(output_path):
                        with open(output_path, "r", encoding="utf-8") as f:
                            lines = [next(f).strip() for _ in range(10)]
                        st.subheader("Preview of Training Data:")
                        st.code("\\n".join(lines), language="text")
                else:
                    st.error("❌ An error occurred while running the script.")
                    with st.expander("Show error logs"):
                        st.code(process.stderr)
            except Exception as e:
                st.error(f"❌ An error occurred: {e}")

elif menu == "4. Run FastText Model":
    st.header("Run FastText Model (Train & Test)")
    st.markdown("Split your data, train a new FastText model, and evaluate its performance.")
    
    col1, col2 = st.columns([2, 1])
    with col1:
        data_path = st.text_input("Path to dataset:", value="data/fasttextData.txt")
    with col2:
        test_size = st.slider("Test Size Percentage", min_value=0.1, max_value=0.5, value=0.2, step=0.05)
    
    if st.button("Train and Test Model", use_container_width=True):
        if os.path.exists(data_path):
            with st.spinner("Training FastText model..."):
                with open(data_path, 'r', encoding='utf-8') as f:
                    data = f.readlines()
                
                train_test_data = fasttext_classifier.split_data(data, test_size)
                model = fasttext_classifier.train(train_test_data['train_lines'])
                result = model.test(train_test_data['test_lines'])
                
                # Automatically save the model so the pipeline can use it
                model.save_model('data/fasttext_model.ftz')
                st.success("✅ Model trained, tested, and saved to `data/fasttext_model.ftz` successfully!")
                
                st.subheader("📊 Evaluation Metrics")
                mcol1, mcol2, mcol3 = st.columns(3)
                mcol1.metric("Test Samples", result[0])
                mcol2.metric("Precision", f"{result[1]:.3f}")
                mcol3.metric("Recall", f"{result[2]:.3f}")
        else:
            st.error(f"❌ File not found: {data_path}. Please prepare the dataset first using the 'Merge Dataset' menu.")

elif menu == "5. Run Pipeline (Batch)":
    st.header("Run Pipeline on Batch URLs")
    st.markdown("Run a batch of URLs through the full detection pipeline.")
    
    input_file = st.text_input("Path to URL list:", value="data/live_urls.txt")
    
    col1, col2 = st.columns(2)
    with col1:
        num_urls = st.number_input("Number of random URLs to process:", min_value=1, max_value=1000, value=5)
    with col2:
        delay = st.slider("Delay between requests (seconds)", min_value=0.0, max_value=2.0, value=0.5, step=0.1)
        
    if st.button("Run Batch Pipeline", use_container_width=True):
        if os.path.exists(input_file):
            urls = load_urls(input_file)
            st.info(f"Loaded {len(urls)} URLs from `{input_file}`")
            
            sample_size = min(int(num_urls), len(urls))
            if sample_size > 0:
                sampled_urls = random.sample(urls, sample_size)
                
                with st.spinner(f"Processing {sample_size} URLs..."):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    results = []
                    for i, url in enumerate(sampled_urls, start=1):
                        status_text.text(f"Processing ({i}/{sample_size}): {url}")
                        
                        features = process_url(url)
                        if features is None:
                            results.append({
                                "url": url,
                                "score": None,
                                "tier": "Error",
                                "label": "Error"
                            })
                        else:
                            score = compute_score(features)
                            tier = get_confidence_tier(score)
                            label = "Suspicious" if score >= 2 else "Benign"
                            
                            row = {
                                "url": url,
                                "score": score,
                                "tier": tier,
                                "label": label,
                                **features
                            }
                            results.append(row)
                            
                        progress_bar.progress(i / sample_size)
                        time.sleep(delay)
                    
                    status_text.text("✅ Processing complete!")
                    
                    st.success("Batch pipeline completed successfully!")
                    df = pd.DataFrame(results)
                    
                    # Reorder columns
                    priority_cols = ["url", "score", "tier", "label"]
                    other_cols = [c for c in df.columns if c not in priority_cols]
                    df = df[priority_cols + other_cols]
                    
                    csv_path = "data/streamlit_scored_urls.csv"
                    df.to_csv(csv_path, index=False)
                    st.info(f"💾 Results automatically saved to `{csv_path}`")
            else:
                st.warning("⚠️ No URLs available to process.")
        else:
            st.error(f"❌ File not found: {input_file}. Please fetch URLs first.")

    st.markdown("---")
    st.header("📊 Latest Pipeline Results")
    
    csv_path = "data/streamlit_scored_urls.csv"
    if os.path.exists(csv_path):
        try:
            df = pd.read_csv(csv_path)
            st.success(f"Loaded stats from latest run ({len(df)} URLs analyzed)")
            
            col1, col2 = st.columns([1, 2])
            with col1:
                st.subheader("Tier Breakdown")
                if 'tier' in df.columns:
                    tier_counts = df['tier'].value_counts()
                    st.bar_chart(tier_counts)
                
                st.subheader("Classification")
                if 'label' in df.columns:
                    label_counts = df['label'].value_counts()
                    st.bar_chart(label_counts)
            
            with col2:
                st.subheader("Detailed Results Data")
                st.dataframe(df, use_container_width=True)
                
            st.download_button(
                label="Download Results CSV",
                data=df.to_csv(index=False).encode('utf-8'),
                file_name='suspicious_url_results.csv',
                mime='text/csv',
            )
        except Exception as e:
            st.error(f"Error loading stats: {e}")
    else:
        st.info("No pipeline stats found. Run the Batch Pipeline above to generate stats.")

elif menu == "6. Campaign Clustering":
    st.header("Campaign Clustering")
    st.markdown("Group suspicious URLs by attack pattern and shared infrastructure.")
    
    input_csv = "data/streamlit_scored_urls.csv"
    output_csv = "data/streamlit_clustered_urls.csv"
    
    if os.path.exists(input_csv):
        st.info(f"Using scored data from: `{input_csv}`")
        if st.button("Run Clustering Analysis", use_container_width=True):
            with st.spinner("Analyzing patterns and mapping infrastructure..."):
                try:
                    df = run_clustering(input_path=input_csv, output_path=output_csv)
                    st.success("✅ Clustering complete!")
                    
                    st.subheader("Distribution of Threat Patterns")
                    pattern_counts = df['pattern_cluster'].value_counts()
                    st.bar_chart(pattern_counts)
                    
                    st.subheader("Infrastructure Network Map")
                    st.markdown("This graph connects domains that share the same Title Hash or Certificate Fingerprint, revealing hidden attack infrastructure.")
                    
                    # Build graph for visualization
                    records = []
                    for _, row in df.iterrows():
                        parsed = urlparse(str(row["url"]))
                        records.append({
                            "domain": parsed.netloc,
                            "title_hash": row.get("title_hash") if pd.notna(row.get("title_hash")) else None,
                            "cert_fingerprint": row.get("cert_fingerprint") if pd.notna(row.get("cert_fingerprint")) else None,
                        })
                    G = build_campaign_graph(records)
                    
                    # Remove isolated nodes (degree == 0)
                    isolated_nodes = [node for node, degree in dict(G.degree()).items() if degree == 0]
                    G.remove_nodes_from(isolated_nodes)
                    
                    if G.number_of_nodes() > 0:
                        fig, ax = plt.subplots(figsize=(10, 6))
                        # Use a spring layout for the network
                        pos = nx.spring_layout(G, seed=42)
                        
                        # Calculate degrees for node sizes
                        degrees = dict(G.degree())
                        node_sizes = [v * 50 + 100 for v in degrees.values()]
                        
                        nx.draw_networkx_nodes(G, pos, node_size=node_sizes, node_color='crimson', alpha=0.7, ax=ax)
                        nx.draw_networkx_edges(G, pos, alpha=0.3, edge_color='gray', ax=ax)
                        nx.draw_networkx_labels(G, pos, font_size=8, font_family="sans-serif", ax=ax)
                        
                        ax.axis('off')
                        st.pyplot(fig)
                    else:
                        st.info("No shared infrastructure (overlapping certificates or title hashes) found among the analyzed domains. The network graph is only drawn when links exist.")

                    st.subheader("Cluster Summary Analysis")
                    st.markdown("Detailed breakdown of risk scores and confidence tiers across different threat patterns.")
                    
                    if 'score' in df.columns and 'pattern_cluster' in df.columns and 'tier' in df.columns:
                        summary = (
                            df.groupby("pattern_cluster")
                            .agg(
                                Count=("url", "count"),
                                Avg_Score=("score", "mean"),
                                Min_Score=("score", "min"),
                                Max_Score=("score", "max"),
                                Dominant_Tier=("tier", lambda x: x.mode()[0] if not x.empty else "N/A"),
                            )
                            .rename(columns={"pattern_cluster": "Threat Pattern"})
                            .sort_values("Count", ascending=False)
                            .reset_index(drop=True)
                        )
                        summary['Avg_Score'] = summary['Avg_Score'].round(2)
                        st.dataframe(summary, use_container_width=True)

                    st.subheader("Risk Scores by Threat Pattern")
                    st.markdown("This interactive scatter plot visualizes the risk scores assigned to URLs within each identified threat pattern.")
                    
                    if 'score' in df.columns and 'pattern_cluster' in df.columns:
                        scatter_chart = alt.Chart(df).mark_circle(size=80).encode(
                            x=alt.X('pattern_cluster', title='Threat Pattern'),
                            y=alt.Y('score', title='Risk Score'),
                            color=alt.Color('tier', title='Confidence Tier', scale=alt.Scale(scheme='category10')),
                            tooltip=['url', 'score', 'tier', 'pattern_cluster']
                        ).interactive().properties(height=400)
                        
                        st.altair_chart(scatter_chart, use_container_width=True)
                    
                    st.subheader("Clustered Data")
                    st.dataframe(df, use_container_width=True)
                    
                    st.download_button(
                        label="Download Clustered CSV",
                        data=df.to_csv(index=False).encode('utf-8'),
                        file_name='clustered_urls.csv',
                        mime='text/csv',
                    )
                except Exception as e:
                    st.error(f"❌ Error running clustering: {e}")
    else:
        st.warning(f"⚠️ `{input_csv}` not found. Please run the Batch Pipeline first to generate scored URLs.")

# Footer
st.markdown("---")
st.markdown("<div style='text-align: center; color: #666;'>Suspicious URL Detection System • Capstone Project</div>", unsafe_allow_html=True)
