import streamlit as st
import pandas as pd
import plotly.express as px 

st.title("📈 Sales Trend Analysis")

@st.cache_data
def load_data():
    df = pd.read_csv("./data/online_retail.csv", encoding='ISO-8859-1')
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    df['Revenue'] = df['Quantity'] * df['UnitPrice']
    return df

df = load_data()

# Sidebar Filters
st.sidebar.header("🧭 Filters")
countries = st.sidebar.multiselect(
    "Select Countries:",
    options=df['Country'].unique(),
    default=df['Country'].unique()
)

# Apply country filter
df_filtered = df[df['Country'].isin(countries)]

# ================= Trend Visualization ================= #

# Convert dates to month-year string for JSON compatibility
df_filtered['Month'] = df_filtered['InvoiceDate'].dt.to_period('M').astype(str)

# Group by Month
monthly_sales = df_filtered.groupby('Month')['Revenue'].sum().reset_index()

# Sort by date for correct graph order
monthly_sales['Month'] = pd.to_datetime(monthly_sales['Month'])
monthly_sales = monthly_sales.sort_values("Month")

# Convert back to string for plotting
monthly_sales['Month'] = monthly_sales['Month'].dt.strftime("%Y-%m")

# Plot
st.subheader("📊 Monthly Revenue Trend")

fig = px.line(monthly_sales,
              x='Month',
              y='Revenue',
              markers=True,
              title="Monthly Revenue Growth")

fig.update_layout(
    xaxis_title="Month",
    yaxis_title="Revenue ($)",
    hovermode="x unified"
)

st.plotly_chart(fig, use_container_width=True)

st.success("✅ Sales Trend Page Ready!") 

st.markdown("---")
st.markdown("✅ Project Complete — Powered by A.Ibrahim 🔥")
