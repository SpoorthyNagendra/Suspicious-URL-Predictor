import streamlit as st
from ui_helpers import load_css

st.set_page_config(
    page_title="Suspicious URL Predictor",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_css("styles/main.css")

pg = st.navigation(
    {
        "": [
            st.Page(
                "pages/realtime_predict.py",
                title="Real-Time Predict",
                default=True,
            ),
        ],
        "Pipeline": [
            st.Page("pages/fetch_fresh_urls.py", title="1. Fetch Fresh URLs"),
            st.Page("pages/merge_dataset.py", title="2. Merge Dataset"),
            st.Page("pages/run_fasttext_model.py", title="3. Run FastText Model"),
            st.Page("pages/run_pipeline_batch.py", title="4. Run Pipeline (Batch)"),
            st.Page("pages/campaign_clustering.py", title="5. Campaign Clustering"),
        ],
    }
)

with st.sidebar:
    st.markdown(
    '<div class="sidebar-app-title">🛡️Suspicious URL Predictor</div>',
    unsafe_allow_html=True
)
    st.markdown(
        "This application stitches together the standalone modules of the "
        "Suspicious URL Capstone project into a unified, interactive interface."
    )

pg.run()