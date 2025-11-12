import streamlit as st

# ✅ Page Settings
st.set_page_config(
    page_title="A.I — E-Commerce Intelligence",
    page_icon="💻",
    layout="wide"
)

# ✅ Custom Dark Theme Styling
st.markdown("""
    <style>
    .stApp {
        background-color: #0d1117;
        color: #e6e6e6;
        font-family: 'Segoe UI', sans-serif;
    }
    .sidebar .sidebar-content {
        background-color: #111827;
    }
    h1, h2, h3 {
        text-align: center;
        font-weight: 700;
        color: #00eaff;
    }
    .metric-container {
        background: #161b22;
        padding: 15px;
        border-radius: 12px;
        box-shadow: 0px 0px 10px #00eaff33;
    }
    </style>
""", unsafe_allow_html=True)


# ✅ Main Title
st.title("💻 A.I — E-Commerce Analytics Dashboard")
st.subheader("Turning Data into Intelligence ✨")

st.markdown("---")

# ✅ Home Message
st.info("""
Welcome to the **E-Commerce Intelligence Portal** 🔍📦  
Navigate using the sidebar to explore:

✅ Sales Performance Dashboard  
✅ Customer Segmentation (RFM)  
✅ Product & Market Insights  

✨ Data-Driven Decision Making Powered by AI!
""")

st.markdown("---")

# ✅ Footer Branding
st.markdown("""
<div style='text-align:center; color: #00eaff; padding-top:20px;'>
    © 2025 —  Abdulrahman Ibrahim — AI @ Data Analyst 💡
</div>
""", unsafe_allow_html=True)
