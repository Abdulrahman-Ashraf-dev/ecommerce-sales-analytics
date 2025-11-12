# streamlit_app/pages/4_🎯_Intelligent_Sales_Advisor.py
import streamlit as st
import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

st.set_page_config(page_title="Intelligent Sales Advisor", page_icon="🎯", layout="wide")

st.title("🎯 Intelligent Sales Advisor")
st.markdown("Customer-based & Product-based recommender — AI & Data Analyst (A.I.)")

@st.cache_data
def load_and_prepare(path="./data/online_retail.csv"):
    # Load
    df = pd.read_csv(path, encoding='ISO-8859-1')
    # normalize columns
    df.columns = df.columns.str.strip().str.lower()
    # rename common alternatives
    if 'description' in df.columns and 'product' not in df.columns:
        df.rename(columns={'description':'product'}, inplace=True)
    if 'invoice no' in df.columns and 'invoiceno' not in df.columns:
        df.rename(columns={'invoice no':'invoiceno'}, inplace=True)
    if 'unit price' in df.columns and 'unitprice' not in df.columns:
        df.rename(columns={'unit price':'unitprice'}, inplace=True)
    # ensure necessary columns
    if 'quantity' not in df.columns:
        df['quantity'] = 1
    if 'unitprice' not in df.columns:
        df['unitprice'] = 0.0
    if 'customerid' not in df.columns:
        df['customerid'] = df.get('customer id', np.nan)
    # compute revenue if not present
    if 'revenue' not in df.columns:
        df['revenue'] = df['quantity'] * df['unitprice']
    # drop missing product or invoice
    df = df.dropna(subset=['product', 'invoiceno'])
    # make product string
    df['product'] = df['product'].astype(str)
    # shorten product names for speed (optional): df['product_short'] = df['product'].str[:80]
    return df

@st.cache_data
def build_user_item_matrix(df):
    # Aggregate quantity or revenue as interaction value (use quantity here)
    ui = df.groupby(['customerid','product'])['quantity'].sum().unstack(fill_value=0)
    return ui

@st.cache_data
def product_similarity_matrix(ui):
    # ui: users x products
    # compute product similarity on columns (transpose)
    prod_matrix = ui.T  # products x users
    # cosine similarity on product vectors
    sim = cosine_similarity(prod_matrix.fillna(0))
    sim_df = pd.DataFrame(sim, index=prod_matrix.index, columns=prod_matrix.index)
    return sim_df

@st.cache_data
def user_similarity_matrix(ui):
    # cosine similarity on users
    sim = cosine_similarity(ui.fillna(0))
    sim_df = pd.DataFrame(sim, index=ui.index, columns=ui.index)
    return sim_df

# Load data
df = load_and_prepare()
st.sidebar.header("Advisor Settings")
mode = st.sidebar.radio("Recommendation Mode", ("Customer-based", "Product-based", "Hybrid"))

# build UI matrix on demand (cached)
ui = build_user_item_matrix(df)

st.sidebar.markdown(f"Dataset: {df['invoiceno'].nunique():,} invoices • {df['customerid'].nunique():,} customers • {ui.shape[1]:,} products")

# Precompute similarity matrices (might be heavy - cached)
with st.spinner("Building similarity matrices..."):
    prod_sim = product_similarity_matrix(ui)
    user_sim = user_similarity_matrix(ui)

st.markdown("### How to use")
st.markdown("- **Customer-based**: Enter a CustomerID → recommend items that similar customers buy.")
st.markdown("- **Product-based**: Select a Product → recommend similar items.")
st.markdown("- **Hybrid**: Combines both (product similarity weighted with customer preference).")
st.markdown("---")

# number of recommendations
n_rec = st.sidebar.slider("Number of recommendations", 1, 12, 5)

def recommend_for_customer(customer_id, ui, user_sim, prod_sim, top_n=5):
    if customer_id not in ui.index:
        return [], "Customer not found in data."
    # Similar users and their weights
    sim_users = user_sim.get(customer_id)
    if sim_users is None:
        return [], "No similarity info."
    sim_series = pd.Series(sim_users, index=user_sim.index)
    sim_series = sim_series.drop(index=customer_id)  # exclude self
    # weight purchases of similar users by similarity
    similar_users = sim_series[sim_series > 0].sort_values(ascending=False)
    if similar_users.empty:
        return [], "No similar users with positive similarity."
    # compute score for each product: sum(similarity_i * quantity_i)
    weighted_scores = {}
    for other_user, weight in similar_users.items():
        user_purchases = ui.loc[other_user]
        for product, qty in user_purchases.items():
            if qty > 0:
                weighted_scores[product] = weighted_scores.get(product, 0) + weight * qty
    # remove products already purchased by the target user
    purchased = set(ui.loc[customer_id][ui.loc[customer_id] > 0].index)
    # sort
    recs = sorted(weighted_scores.items(), key=lambda x: x[1], reverse=True)
    recs = [p for p,score in recs if p not in purchased]
    return recs[:top_n], None

def recommend_for_product(product_name, prod_sim, top_n=5):
    if product_name not in prod_sim.index:
        # try fuzzy match
        matches = [p for p in prod_sim.index if product_name.lower() in p.lower()]
        if not matches:
            return [], "Product not found."
        product_name = matches[0]
    # get similar products
    sims = prod_sim[product_name].sort_values(ascending=False)
    # exclude self
    sims = sims.drop(labels=[product_name])
    recs = sims.head(top_n).index.tolist()
    return recs, None

def hybrid_recommend(customer_id, product_name, ui, user_sim, prod_sim, top_n=5, alpha=0.6):
    # alpha weights customer-based (0..1), (1-alpha) weights product-based
    cust_recs, err = recommend_for_customer(customer_id, ui, user_sim, prod_sim, top_n=50)
    prod_recs, err2 = recommend_for_product(product_name, prod_sim, top_n=50)
    scores = {}
    for i, p in enumerate(cust_recs):
        scores[p] = scores.get(p, 0) + alpha * (len(cust_recs) - i)
    for i, p in enumerate(prod_recs):
        scores[p] = scores.get(p, 0) + (1-alpha) * (len(prod_recs) - i)
    # sort and return top_n excluding already purchased
    purchased = set()
    if customer_id in ui.index:
        purchased = set(ui.loc[customer_id][ui.loc[customer_id] > 0].index)
    recs = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    recs = [p for p,s in recs if p not in purchased]
    return recs[:top_n], None

# UI per mode
if mode == "Customer-based":
    st.subheader("Customer-based Recommendations")
    customer_id = st.text_input("Enter CustomerID (exact match)", value="")
    if st.button("Generate for Customer"):
        if not customer_id:
            st.warning("Please enter a CustomerID.")
        else:
            recs, err = recommend_for_customer(customer_id, ui, user_sim, prod_sim, top_n=n_rec)
            if err:
                st.info(err)
            else:
                st.success(f"Top {len(recs)} recommendations for customer {customer_id}:")
                for i,p in enumerate(recs, start=1):
                    st.write(f"{i}. {p}")
                # show product details (prices & total revenue)
                prod_info = df[df['product'].isin(recs)].groupby('product').agg({
                    'quantity':'sum','revenue':'sum'
                }).sort_values('revenue', ascending=False)
                st.dataframe(prod_info)

elif mode == "Product-based":
    st.subheader("Product-based Recommendations")
    # product selector (sample top products for speed)
    product_list = ui.columns.tolist()
    sel = st.selectbox("Select product", options=product_list, index=0)
    if st.button("Generate for Product"):
        recs, err = recommend_for_product(sel, prod_sim, top_n=n_rec)
        if err:
            st.info(err)
        else:
            st.success(f"Products similar to '{sel}':")
            for i,p in enumerate(recs, start=1):
                st.write(f"{i}. {p}")
            prod_info = df[df['product'].isin(recs)].groupby('product').agg({
                'quantity':'sum','revenue':'sum'
            }).sort_values('revenue', ascending=False)
            st.dataframe(prod_info)

else:
    st.subheader("Hybrid Recommendations (Customer + Product)")
    customer_id = st.text_input("CustomerID for Hybrid", value="")
    product_name = st.selectbox("Reference product", options=ui.columns.tolist(), index=0)
    alpha = st.slider("Customer weight (alpha)", 0.0, 1.0, 0.6)
    if st.button("Generate Hybrid Recommendations"):
        if not customer_id:
            st.warning("Enter a CustomerID for hybrid mode.")
        else:
            recs, err = hybrid_recommend(customer_id, product_name, ui, user_sim, prod_sim, top_n=n_rec, alpha=alpha)
            if err:
                st.info(err)
            else:
                st.success(f"Hybrid recommendations for {customer_id} (ref product: {product_name})")
                for i,p in enumerate(recs, start=1):
                    st.write(f"{i}. {p}")
                prod_info = df[df['product'].isin(recs)].groupby('product').agg({
                    'quantity':'sum','revenue':'sum'
                }).sort_values('revenue', ascending=False)
                st.dataframe(prod_info)

st.markdown("---")
st.info("Notes: similarity uses purchase patterns (quantity-based). For production recommend using sparse matrices & ANN for performance.")
