# pages/AI_Assistant.py
import streamlit as st
import pandas as pd
import plotly.express as px
from collections import defaultdict
from itertools import combinations
import math

st.set_page_config(page_title="AI Assistant", page_icon="🤖", layout="wide")

@st.cache_data
def load_data():
    df = pd.read_csv("./data/online_retail.csv", encoding='ISO-8859-1')
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
    # normalize product column names if needed
    df.columns = df.columns.str.strip().str.lower()
    if 'description' in df.columns:
        df.rename(columns={'description': 'product'}, inplace=True)
    if 'quantity' not in df.columns:
        df['quantity'] = 1
    df['revenue'] = df['quantity'] * df.get('unitprice', df.get('price', 0))
    # ensure invoice and customer columns names
    if 'invoiceno' not in df.columns and 'invoice no' in df.columns:
        df.rename(columns={'invoice no': 'invoiceno'}, inplace=True)
    return df

df = load_data()

st.title("🤖 AI Analytics Assistant — Market Basket Ready")
st.subheader("Ask natural questions. Try: 'top products', 'market basket', 'frequently bought together'")

st.markdown("---")

query = st.text_input("💬 Ask a question (e.g. 'Top products UK', 'market basket', 'frequently bought together')")

# ---------- Market Basket utilities ----------
def build_baskets(df, invoice_col='invoiceno', product_col='product'):
    """Return a dict: invoice_id -> set(products)"""
    baskets = df.groupby(invoice_col)[product_col].apply(lambda s: set(s.dropna().astype(str))).to_dict()
    # remove empty baskets
    baskets = {k: v for k, v in baskets.items() if len(v) > 0}
    return baskets

def apriori_fallback(baskets, min_support=0.01, max_len=3):
    """Simple Apriori fallback returning frequent itemsets with support."""
    # baskets: dict invoice -> set(products)
    n_baskets = len(baskets)
    items = defaultdict(int)
    for basket in baskets.values():
        for item in basket:
            items[frozenset([item])] += 1

    # support for singletons
    freq_itemsets = {}
    L1 = {itemset: count/n_baskets for itemset, count in items.items() if count/n_baskets >= min_support}
    current_L = {tuple(sorted(list(k))): v for k, v in L1.items()}
    freq_itemsets.update(current_L)

    k = 2
    prev_L_sets = [set(x) for x in current_L.keys()]
    while prev_L_sets and k <= max_len:
        candidate_counts = defaultdict(int)
        # generate candidates by combining previous sets
        prev_itemsets = list(prev_L_sets)
        for i in range(len(prev_itemsets)):
            for j in range(i+1, len(prev_itemsets)):
                cand = tuple(sorted(prev_itemsets[i] | prev_itemsets[j]))
                if len(cand) == k:
                    # count support
                    cand_set = set(cand)
                    for basket in baskets.values():
                        if cand_set.issubset(basket):
                            candidate_counts[frozenset(cand)] += 1
        # filter by support
        cur_L = {}
        next_prev = []
        for itemset_frozen, cnt in candidate_counts.items():
            sup = cnt / n_baskets
            if sup >= min_support:
                cur_L[tuple(sorted(list(itemset_frozen)))] = sup
                next_prev.append(set(itemset_frozen))
        freq_itemsets.update(cur_L)
        prev_L_sets = next_prev
        k += 1
    return freq_itemsets  # dict: tuple(items) -> support

def generate_association_rules(freq_itemsets, baskets, min_lift=1.0):
    """Generate rules from frequent itemsets (fallback)."""
    # freq_itemsets: tuple -> support
    rules = []
    n_baskets = len(baskets)
    support = freq_itemsets
    for itemset in [iset for iset in support.keys() if len(iset) >= 2]:
        itemset_set = set(itemset)
        itemset_sup = support[itemset]
        # all non-empty proper subsets
        for r in range(1, len(itemset)):
            from itertools import combinations
            for antecedent in combinations(itemset, r):
                antecedent = tuple(sorted(antecedent))
                consequent = tuple(sorted(set(itemset) - set(antecedent)))
                antecedent_sup = support.get(antecedent, None)
                consequent_sup = support.get(consequent, None)
                if antecedent_sup is None:
                    # compute antecedent support directly
                    cnt = 0
                    for b in baskets.values():
                        if set(antecedent).issubset(b):
                            cnt += 1
                    antecedent_sup = cnt / n_baskets
                if antecedent_sup > 0:
                    confidence = itemset_sup / antecedent_sup
                    lift = confidence / (support.get(consequent, 0.000001))
                    rules.append({
                        "antecedent": antecedent,
                        "consequent": consequent,
                        "support": itemset_sup,
                        "confidence": confidence,
                        "lift": lift
                    })
    # sort by lift desc
    rules = sorted(rules, key=lambda x: x['lift'], reverse=True)
    return rules

# Try importing mlxtend for better apriori/rules (optional)
use_mlxtend = False
try:
    from mlxtend.frequent_patterns import apriori, association_rules
    use_mlxtend = True
except Exception:
    use_mlxtend = False

def run_market_basket(df, min_support=0.01, use_mlxtend_flag=True, max_len=3):
    baskets = build_baskets(df, invoice_col='invoiceno', product_col='product')
    if use_mlxtend_flag and use_mlxtend:
        # build one-hot encoded dataframe
        from mlxtend.preprocessing import TransactionEncoder
        transactions = [list(v) for v in baskets.values()]
        te = TransactionEncoder()
        te_ary = te.fit(transactions).transform(transactions)
        import numpy as np
        df_tf = pd.DataFrame(te_ary, columns=te.columns_)
        freq = apriori(df_tf, min_support=min_support, use_colnames=True, max_len=max_len)
        rules = association_rules(freq, metric="lift", min_threshold=1.0)
        # convert to friendly format
        results = []
        for _, row in rules.sort_values('lift', ascending=False).head(20).iterrows():
            results.append({
                "antecedent": tuple(row['antecedents']),
                "consequent": tuple(row['consequents']),
                "support": row['support'],
                "confidence": row['confidence'],
                "lift": row['lift']
            })
        return results
    else:
        # fallback apriori
        freq_itemsets = apriori_fallback(baskets, min_support=min_support, max_len=max_len)
        rules = generate_association_rules(freq_itemsets, baskets)
        return rules

# ---------- End utilities ----------

if query:
    q = query.lower()

    # Market basket / cross-sell
    if any(kw in q for kw in ["market basket", "frequently bought", "frequent", "also bought", "cross sell", "bundle", "association", "bought together"]):
        st.write("🔎 Running Market Basket Analysis (Cross-selling)... this may take a few seconds.")
        # parameters control
        min_support = st.slider("Minimum support", min_value=0.001, max_value=0.05, value=0.01, step=0.001)
        max_len = st.slider("Max itemset length", min_value=2, max_value=4, value=2, step=1)
        results = run_market_basket(df, min_support=min_support, use_mlxtend_flag=True, max_len=max_len)

        if not results:
            st.info("No strong association rules found with current support. Try lowering the support or increasing data range.")
        else:
            st.subheader("Top association rules (by lift)")
            for r in results[:20]:
                antecedent = " , ".join(r['antecedent'])
                consequent = " , ".join(r['consequent'])
                st.write(f"🔗 **If** [{antecedent}] **then** [{consequent}] — support: {r['support']:.3f}, confidence: {r['confidence']:.2f}, lift: {r['lift']:.2f}")
            # show a small network or top pairs as bar chart
            pairs = []
            lifts = []
            for r in results[:10]:
                pairs.append(f"{' + '.join(r['antecedent'])} → {' + '.join(r['consequent'])}")
                lifts.append(r['lift'])
            fig = px.bar(x=pairs, y=lifts, labels={'x': 'Rule', 'y': 'Lift'}, title="Top rules by Lift")
            st.plotly_chart(fig, use_container_width=True)

    # other existing intents (kept simple)
    elif "top" in q and "product" in q:
        st.write("✨ Here are the Top 10 Products by Revenue:")
        top_products = df.groupby("product")["revenue"].sum().sort_values(ascending=False).head(10)
        fig = px.bar(top_products, title="Top 10 Products by Revenue")
        st.plotly_chart(fig, use_container_width=True)

    elif "country" in q and "sales" in q:
        st.write("🌍 Revenue by Country:")
        rev_country = df.groupby("country")["revenue"].sum().sort_values(ascending=False)
        fig = px.bar(rev_country, title="Revenue by Country")
        st.plotly_chart(fig, use_container_width=True)

    elif "customer" in q:
        total_customers = df["customerid"].nunique()
        st.metric("🧍 Total Customers", f"{total_customers:,}")

    elif "total" in q and "revenue" in q:
        rev = df["revenue"].sum()
        st.write(f"💰 Total Revenue: ${rev:,.0f}")

    else:
        st.warning("🤔 I understood your question but this query isn't supported yet — More features coming!")
