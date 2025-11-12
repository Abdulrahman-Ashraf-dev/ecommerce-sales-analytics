import streamlit as st
import pandas as pd
import plotly.express as px

@st.cache_data
def load_data():
    df = pd.read_csv("./data/online_retail.csv", encoding='ISO-8859-1')
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    df.dropna(subset=['CustomerID'], inplace=True)
    df['Revenue'] = df['Quantity'] * df['UnitPrice']
    return df

df = load_data()

st.title("🧩 Customer Segmentation (RFM)")
st.markdown("### **By: Abdelrahman-Ibrahim  — Data Analyst**")

# RFM Calculation
snapshot_date = df['InvoiceDate'].max()

rfm = df.groupby('CustomerID').agg({
    'InvoiceDate': lambda x: (snapshot_date - x.max()).days,
    'InvoiceNo': 'nunique',
    'Revenue': 'sum'
})

rfm.columns = ['Recency', 'Frequency', 'Monetary']

# Scores
rfm['R_Score'] = pd.qcut(rfm['Recency'], 3, labels=[3,2,1])
rfm['F_Score'] = pd.qcut(rfm['Frequency'], 3, labels=[1,2,3])
rfm['M_Score'] = pd.qcut(rfm['Monetary'], 3, labels=[1,2,3])

rfm['RFM_Score'] = rfm[['R_Score','F_Score','M_Score']].sum(axis=1).astype(int)

# Segmentation Labels (B Style)
def segment(x):
    if x >= 8: return "Platinum"
    elif x >= 6: return "Gold"
    elif x >= 5: return "Silver"
    elif x >= 4: return "Bronze"
    else: return "Inactive"

rfm['Segment'] = rfm['RFM_Score'].apply(segment)

st.subheader("📌 RFM Table")
st.dataframe(rfm.head(20))

# Counts per segment
seg_counts = rfm['Segment'].value_counts()
st.subheader("📊 Customer Segmentation Distribution")
fig = px.pie(seg_counts, names=seg_counts.index, values=seg_counts.values, hole=0.4)
st.plotly_chart(fig, use_container_width=True)

# Bar chart
st.subheader("📈 Segmentation Breakdown")
fig2 = px.bar(seg_counts, text=seg_counts.values)
fig2.update_traces(textposition='outside')
st.plotly_chart(fig2, use_container_width=True)

# Business Recommendations
st.subheader("💡 Business Actions")
recommendations = {
    "Platinum": "🎖️ VIP customers — exclusive offers, loyalty rewards.",
    "Gold": "✨ High value — focus on upselling and retention.",
    "Silver": "📈 Good potential — convert to loyal via targeted campaigns.",
    "Bronze": "🚧 Needs attention — boost engagement with coupons.",
    "Inactive": "⚠️ Win-back strategies — email reactivation campaign."
}
st.json(recommendations)

st.success("✅ RFM Segmentation Completed Successfully!")
