import os
import subprocess
import streamlit as st

from ui_helpers import render_footer

st.header("Merge Dataset")
st.markdown("Merge benign and suspicious datasets (`top-1m.csv` and `urlhaus.csv`) into a single file for FastText training.")

col1, col2 = st.columns([3, 1])
with col1:
    output_path = st.text_input("Output File Path", value="data/fasttextData.txt")
with col2:
    add_scheme = st.radio("Randomize http/https for benign data?", ("Y", "N"), index=1)

if st.button("Merge & Prepare Data", use_container_width=True):
    with st.spinner("Merging datasets and formatting... this may take a few minutes for large files."):
        try:
            input_str = f"data/urlhaus.csv\ndata/top-1m.csv\n{add_scheme}\n"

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
                    preview_lines = []
                    with open(output_path, "r", encoding="utf-8") as f:
                        for _ in range(10):
                            line = f.readline()
                            if not line:
                                break
                            preview_lines.append(line.strip())

                    st.subheader("Preview of Training Data:")
                    st.code("\n".join(preview_lines), language="text")
            else:
                st.error("❌ An error occurred while running the script.")
                with st.expander("Show error logs"):
                    st.code(process.stderr)
        except Exception as e:
            st.error(f"❌ An error occurred: {e}")

render_footer()