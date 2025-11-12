
import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import timedelta

# ✅ Load Data
@st.cache_data
def load_data():
    df = pd.read_csv("./data/online_retail.csv", encoding='ISO-8859-1')
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    df = df[df['CustomerID'].notna()]  # Remove missing customers
    df['Revenue'] = df['Quantity'] * df['UnitPrice']
    return df

df = load_data()

st.title("🎯 Customer Segmentation (RFM Analysis)")
st.markdown("Understand customer loyalty and buying behavior.")

# ✅ Today Date for Recency
max_date = df['InvoiceDate'].max()

# ✅ RFM Calculation
rfm = df.groupby('CustomerID').agg({
    'InvoiceDate': lambda x: (max_date - x.max()).days,
    'InvoiceNo': 'count',
    'Revenue': 'sum'
})

rfm.columns = ['Recency', 'Frequency', 'Monetary']

# ✅ Remove negative or zero monetary
rfm = rfm[rfm['Monetary'] > 0]

# ✅ Score RFM using quantiles
rfm['R_Score'] = pd.qcut(rfm['Recency'], 4, labels=[4, 3, 2, 1]).astype(int)
rfm['F_Score'] = pd.qcut(rfm['Frequency'], 4, labels=[1, 2, 3, 4]).astype(int)
rfm['M_Score'] = pd.qcut(rfm['Monetary'], 4, labels=[1, 2, 3, 4]).astype(int)

# ✅ Combine into segment code
rfm['RFM_Score'] = rfm['R_Score'] + rfm['F_Score'] + rfm['M_Score']

# ✅ Create Segment Names
def segment_customer(score):
    if score >= 10:
        return "💎 VIP"
    elif score >= 8:
        return "🔥 Loyal"
    elif score >= 6:
        return "🙂 Regular"
    else:
        return "⚠️ At Risk"

rfm['Segment'] = rfm['RFM_Score'].apply(segment_customer)

# ✅ Show Segmentation Summary
st.subheader("📊 RFM Segmentation Summary")
segment_counts = rfm['Segment'].value_counts()
st.bar_chart(segment_counts)

# ✅ Scatter Plot
st.subheader("🧠 Recency vs Monetary Segmentation")
fig = px.scatter(
    rfm,
    x="Recency",
    y="Monetary",
    color="Segment",
    hover_data=["Frequency"],
    title="Customer Behavior Visualization"
)
st.plotly_chart(fig, use_container_width=True)

# ✅ Show Data
with st.expander("📋 View RFM Table"):
    st.dataframe(rfm.head(50))


st.markdown("---")
st.markdown("✅ Project Complete — Powered by A.Ibrahim  🔥")
