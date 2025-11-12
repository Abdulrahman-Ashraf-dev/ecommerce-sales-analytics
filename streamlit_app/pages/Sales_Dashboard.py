import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Sales Dashboard", layout="wide")

# Load Data
@st.cache_data
def load_data():
    df = pd.read_csv("./data/online_retail.csv")
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    df['Revenue'] = df['Quantity'] * df['UnitPrice']
    return df

df = load_data()

# Filters
st.sidebar.header("Filters")
country_filter = st.sidebar.multiselect(
    "Select Country",
    options=df["Country"].unique(),
    default=None
)

if country_filter:
    df_filtered = df[df["Country"].isin(country_filter)]
else:
    df_filtered = df.copy()

# KPI Metrics
st.title("📊 Sales Dashboard")
total_revenue = df_filtered['Revenue'].sum()
total_orders = df_filtered['InvoiceNo'].nunique()
total_customers = df_filtered['CustomerID'].nunique()

col1, col2, col3 = st.columns(3)
col1.metric("💰 Total Revenue", f"${total_revenue:,.0f}")
col2.metric("📦 Total Orders", f"{total_orders:,}")
col3.metric("🧍‍♂️ Customers", f"{total_customers:,}")

st.markdown("---")

# Top Products Chart
st.subheader("🏆 Top Selling Products")
top_products = df_filtered.groupby('Product')['Revenue'].sum().sort_values(ascending=False).head(10)
fig_prod = px.bar(top_products, title="Top 10 Products by Revenue")
st.plotly_chart(fig_prod, use_container_width=True)

# Revenue by Country
st.subheader("🌍 Revenue by Country")
top_countries = df_filtered.groupby('Country')['Revenue'].sum().sort_values(ascending=False).head(10)
fig_country = px.bar(top_countries, title="Top 10 Countries by Revenue")
st.plotly_chart(fig_country, use_container_width=True)

st.markdown("---")
st.markdown("✅ Project Complete — Powered by A.Ibrahim 🔥")
