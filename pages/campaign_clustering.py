import os
from urllib.parse import urlparse

import altair as alt
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import streamlit as st

from campaign_clusters import run_clustering, build_campaign_graph
from ui_helpers import render_footer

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

                pattern_counts = df["pattern_cluster"].value_counts().reset_index()
                pattern_counts.columns = ["pattern_cluster", "count"]

                pattern_chart = alt.Chart(pattern_counts).mark_bar().encode(
                    x=alt.X(
                        "pattern_cluster:N",
                        sort=None,
                        axis=alt.Axis(labelAngle=0, labelLimit=300, title=None)
                    ),
                    y=alt.Y("count:Q", title="Count"),
                    tooltip=["pattern_cluster", "count"]
                ).properties(height=450)

                st.altair_chart(pattern_chart, use_container_width=True)

                st.subheader("Infrastructure Network Map")
                st.markdown(
                    "This graph connects domains that share the same Title Hash or "
                    "Certificate Fingerprint, revealing hidden attack infrastructure."
                )

                records = []
                for _, row in df.iterrows():
                    parsed = urlparse(str(row["url"]))
                    records.append({
                        "domain": parsed.netloc,
                        "title_hash": row.get("title_hash") if pd.notna(row.get("title_hash")) else None,
                        "cert_fingerprint": row.get("cert_fingerprint") if pd.notna(row.get("cert_fingerprint")) else None,
                    })

                G = build_campaign_graph(records)

                isolated_nodes = [node for node, degree in dict(G.degree()).items() if degree == 0]
                G.remove_nodes_from(isolated_nodes)

                if G.number_of_nodes() > 0:
                    fig, ax = plt.subplots(figsize=(12, 7))
                    pos = nx.spring_layout(G, seed=42)

                    degrees = dict(G.degree())
                    node_sizes = [v * 50 + 100 for v in degrees.values()]

                    nx.draw_networkx_nodes(
                        G,
                        pos,
                        node_size=node_sizes,
                        node_color="crimson",
                        alpha=0.7,
                        ax=ax
                    )
                    nx.draw_networkx_edges(
                        G,
                        pos,
                        alpha=0.3,
                        edge_color="gray",
                        ax=ax
                    )
                    nx.draw_networkx_labels(
                        G,
                        pos,
                        font_size=8,
                        font_family="sans-serif",
                        ax=ax
                    )

                    ax.axis("off")
                    st.pyplot(fig, use_container_width=True)
                else:
                    st.info(
                        "No shared infrastructure (overlapping certificates or title hashes) "
                        "found among the analyzed domains. The network graph is only drawn "
                        "when links exist."
                    )

                st.subheader("Cluster Summary Analysis")
                st.markdown(
                    "Detailed breakdown of risk scores and confidence tiers across different threat patterns."
                )

                if "score" in df.columns and "pattern_cluster" in df.columns and "tier" in df.columns:
                    summary = (
                        df.groupby("pattern_cluster")
                        .agg(
                            Count=("url", "count"),
                            Avg_Score=("score", "mean"),
                            Min_Score=("score", "min"),
                            Max_Score=("score", "max"),
                            Dominant_Tier=("tier", lambda x: x.mode()[0] if not x.empty else "N/A"),
                        )
                        .sort_values("Count", ascending=False)
                        .reset_index()
                    )
                    summary["Avg_Score"] = summary["Avg_Score"].round(2)
                    st.dataframe(summary, use_container_width=True, height=350)

                st.subheader("Risk Scores by Threat Pattern")
                st.markdown(
                    "This interactive scatter plot visualizes the risk scores assigned to URLs "
                    "within each identified threat pattern."
                )

                if "score" in df.columns and "pattern_cluster" in df.columns:
                    scatter_chart = alt.Chart(df).mark_circle(size=80).encode(
                        x=alt.X(
                            "pattern_cluster:N",
                            title="Threat Pattern",
                            axis=alt.Axis(labelAngle=0, labelLimit=300)
                        ),
                        y=alt.Y("score:Q", title="Risk Score"),
                        color=alt.Color("tier:N", title="Confidence Tier"),
                        tooltip=["url", "score", "tier", "pattern_cluster"]
                    ).interactive().properties(height=450)

                    st.altair_chart(scatter_chart, use_container_width=True)

                st.subheader("Clustered Data")
                st.dataframe(df, use_container_width=True, height=500)

                st.download_button(
                    label="Download Clustered CSV",
                    data=df.to_csv(index=False).encode("utf-8"),
                    file_name="clustered_urls.csv",
                    mime="text/csv",
                )

            except Exception as e:
                st.error(f"❌ Error running clustering: {e}")
else:
    st.warning(f"⚠️ `{input_csv}` not found. Please run the Batch Pipeline first to generate scored URLs.")

render_footer()