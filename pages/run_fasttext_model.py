import os
import streamlit as st

import fasttext_classifier
from ui_helpers import render_footer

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
            with open(data_path, "r", encoding="utf-8") as f:
                data = f.readlines()

            train_test_data = fasttext_classifier.split_data(data, test_size)
            model = fasttext_classifier.train(train_test_data["train_lines"])
            result = model.test(train_test_data["test_lines"])

            model.save_model("data/fasttext_model.ftz")
            st.success("✅ Model trained, tested, and saved to `data/fasttext_model.ftz` successfully!")

            st.subheader("📊 Evaluation Metrics")
            mcol1, mcol2, mcol3 = st.columns(3)
            mcol1.metric("Test Samples", result[0])
            mcol2.metric("Precision", f"{result[1]:.3f}")
            mcol3.metric("Recall", f"{result[2]:.3f}")
    else:
        st.error(f"❌ File not found: {data_path}. Please prepare the dataset first using the 'Merge Dataset' menu.")

render_footer()