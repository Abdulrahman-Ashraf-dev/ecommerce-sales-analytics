import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Product Analytics", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv("./data/online_retail.csv", encoding='ISO-8859-1')
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    df['Revenue'] = df['Quantity'] * df['UnitPrice']
    return df

df = load_data()

st.title("📦 Product & Market Insights")

# Sidebar Filters
st.sidebar.subheader("🔎 Filter Data")
country_filter = st.sidebar.multiselect(
    "Select Country",
    options=df['Country'].unique(),
    default=None
)

if country_filter:
    df_filtered = df[df['Country'].isin(country_filter)]
else:
    df_filtered = df

# Top 10 Products
st.subheader("🏆 Top 10 Best-Selling Products")

top_products = df_filtered.groupby('Product')['Revenue'].sum().sort_values(ascending=False).head(10)
fig_products = px.bar(
    top_products,
    title="Top Selling Products",
    labels={'value': 'Revenue', 'Product': 'Product Name'}
)
st.plotly_chart(fig_products, use_container_width=True)

# Top Countries by Revenue
st.subheader("🌍 Top Revenue by Country")
top_countries = df_filtered.groupby('Country')['Revenue'].sum().sort_values(ascending=False).head(10)

fig_countries = px.bar(
    top_countries,
    title="Top Countries",
    labels={'value': 'Revenue', 'Country': 'Country'}
)
st.plotly_chart(fig_countries, use_container_width=True)

# Product Demand Trend
st.subheader("📈 Product Demand Over Time")

df_filtered['YearMonth'] = df_filtered['InvoiceDate'].dt.to_period('M').astype(str)
monthly_demand = df_filtered.groupby(['YearMonth'])['Quantity'].sum().reset_index()

fig_trend = px.line(
    monthly_demand,
    x='YearMonth',
    y='Quantity',
    markers=True,
    title="Demand Trend"
)
st.plotly_chart(fig_trend, use_container_width=True)

st.success("✅ Product & Market Insights Page Loaded!")


st.markdown("---")
st.markdown("✅ Project Complete — Powered by A.Ibrahim  🔥")



# 📈 Revenue Trend Over Time
st.subheader("📈 Revenue Trend Over Time")

df['Month'] = df['InvoiceDate'].dt.to_period('M').astype(str)
monthly_revenue = df.groupby('Month')['Revenue'].sum().reset_index()

fig_trend = px.line(
    monthly_revenue,
    x='Month',
    y='Revenue',
    title="Monthly Revenue Trend",
    markers=True
)

st.plotly_chart(fig_trend, use_container_width=True)



# 🛍️ Product Category Insights
st.subheader("🛍️ Product Category Performance")

# Extract Product Category from first digits of StockCode (Just simple assumption)
df['Category'] = df['Product'].astype(str).str[:2]

category_revenue = df.groupby('Category')['Revenue'].sum().sort_values(ascending=False).head(10)
category_quantity = df.groupby('Category')['Quantity'].sum().sort_values(ascending=False).head(10)

col1, col2 = st.columns(2)

with col1:
    fig_cat_rev = px.bar(
        category_revenue,
        title="Top Categories by Revenue",
        labels={'value': 'Revenue', 'Category': 'Category'}
    )
    st.plotly_chart(fig_cat_rev, use_container_width=True)

with col2:
    fig_cat_qty = px.bar(
        category_quantity,
        title="Top Categories by Quantity Sold",
        labels={'value': 'Quantity', 'Category': 'Category'}
    )
    st.plotly_chart(fig_cat_qty, use_container_width=True)



