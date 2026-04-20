import streamlit as st

from main import process_url
from classifier import predict_url
from ui_helpers import render_footer

st.header("Predictor for Suspicious URL")
st.markdown("Analyze a single URL using heuristic feature extraction and the trained FastText model.")
st.markdown("Complete the pipeline steps before using the predictor.")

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

                    score = prediction["score"]
                    tier = prediction["tier"]
                    label = prediction["label"]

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

render_footer()