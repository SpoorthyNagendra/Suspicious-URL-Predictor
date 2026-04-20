import streamlit as st

def load_css(file_name: str):
    with open(file_name, "r", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def render_footer():
    st.markdown("""
    <div class="page-footer">
        <div class="footer-line">University of Arizona • Capstone Project • Suspicious URL Predictor</div>
        <div class="footer-line">Team Member: Prathamesh Deshpande • Vaishnavi Kulkarni • John Moran • Spoorthy Nagendra • Iris Sum</div>
    </div>
    """, unsafe_allow_html=True)
