import streamlit as st
import pandas as pd

from data_fetcher import fetch_all
from ui_helpers import render_footer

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

render_footer()