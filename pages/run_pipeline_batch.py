import os
import time
import random
import pandas as pd
import streamlit as st
import altair as alt

from data_fetcher import fetch_all
from main import process_url
from pipeline import load_urls
from classifier import compute_score, get_confidence_tier
from ui_helpers import render_footer

st.header("Run Pipeline on Batch URLs")
st.markdown("Fetch fresh malicious URLs and run them through the full detection pipeline.")

input_file = st.text_input("Path to URL list:", value="data/live_urls.txt")

col1, col2 = st.columns(2)
with col1:
    num_urls = st.number_input(
        "Number of random URLs to process:",
        min_value=1,
        max_value=1000,
        value=5
    )
with col2:
    delay = st.slider(
        "Delay between requests (seconds)",
        min_value=0.0,
        max_value=2.0,
        value=0.5,
        step=0.1
    )

if st.button("Run Batch Pipeline", use_container_width=True):
    try:
        with st.spinner("Running batch pipeline... fetching fresh URLs and processing samples."):
            fetch_all(input_file)

            if os.path.exists(input_file):
                urls = load_urls(input_file)

                sample_size = min(int(num_urls), len(urls))
                if sample_size > 0:
                    sampled_urls = random.sample(urls, sample_size)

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

                    df = pd.DataFrame(results)

                    priority_cols = ["url", "score", "tier", "label"]
                    other_cols = [c for c in df.columns if c not in priority_cols]
                    df = df[priority_cols + other_cols]

                    csv_path = "data/streamlit_scored_urls.csv"
                    df.to_csv(csv_path, index=False)

                    st.success("Batch pipeline completed successfully!")
                    st.info(f"💾 Results automatically saved to `{csv_path}`")

                else:
                    st.warning("⚠️ No URLs available to process after fetching.")
            else:
                st.error(f"❌ File not found after fetch: {input_file}")

    except Exception as e:
        st.error(f"❌ Error during batch pipeline run: {e}")

st.markdown("---")
st.header("📊Latest Pipeline Results")

csv_path = "data/streamlit_scored_urls.csv"

if os.path.exists(csv_path):
    try:
        df = pd.read_csv(csv_path)
        st.success(f"Loaded stats from latest run ({len(df)} URLs analyzed)")

        tab1, tab2, tab3 = st.tabs([
            "Tier Breakdown",
            "Classification",
            "Detailed Results Data"
        ])

        with tab1:
            if "tier" in df.columns:
                tier_counts = df["tier"].value_counts().reset_index()
                tier_counts.columns = ["tier", "count"]

                tier_chart = alt.Chart(tier_counts).mark_bar().encode(
                    x=alt.X(
                        "tier:N",
                        sort=None,
                        axis=alt.Axis(labelAngle=0, labelLimit=300, title=None)
                    ),
                    y=alt.Y("count:Q", title="Count"),
                    tooltip=["tier", "count"]
                ).properties(height=450)

                st.altair_chart(tier_chart, use_container_width=True)
            else:
                st.info("No tier data available.")

        with tab2:
            if "label" in df.columns:
                label_counts = df["label"].value_counts().reset_index()
                label_counts.columns = ["label", "count"]

                label_chart = alt.Chart(label_counts).mark_bar().encode(
                    x=alt.X(
                        "label:N",
                        sort=None,
                        axis=alt.Axis(labelAngle=0, labelLimit=300, title=None)
                    ),
                    y=alt.Y("count:Q", title="Count"),
                    tooltip=["label", "count"]
                ).properties(height=450)

                st.altair_chart(label_chart, use_container_width=True)
            else:
                st.info("No classification data available.")

        with tab3:
            st.dataframe(df, use_container_width=True, height=500)

        st.download_button(
            label="Download Results CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="suspicious_url_results.csv",
            mime="text/csv",
        )

    except Exception as e:
        st.error(f"Error loading stats: {e}")
else:
    st.info("No pipeline stats found. Run the batch pipeline above to generate stats.")

render_footer()