import streamlit as st
import pandas as pd
import plotly.express as px
from data.products import products
from src.linear_search import linear_search


def render():
    df = pd.DataFrame(products)
    st.markdown("""
    <div class="page-hero">
      <div class="hero-eyebrow">CATALOGUE EXPLORER</div>
      <div class="hero-title">Product Catalogue</div>
      <div class="hero-copy">Find products by category, budget and product name, then inspect matching listings.</div>
    </div>
    """, unsafe_allow_html=True)

    categories = ["All categories"] + sorted(df["category"].unique().tolist())
    c1, c2, c3 = st.columns([1, 1, 1.3])
    with c1:
        category = st.selectbox("Product category", categories)
    with c2:
        max_price = st.number_input("Maximum price (₹)", min_value=0, value=60000, step=5000)
    with c3:
        name_filter = st.text_input("Search product name", placeholder="e.g. Pavilion, ThinkPad...")
    if st.button("Search catalogue", type="primary", use_container_width=True):
        search_category = None if category == "All categories" else category
        if search_category is None:
            results = [p for p in products if p["price"] <= max_price]
            comparisons = len(products)
        else:
            results, comparisons = linear_search(products, search_category, max_price)
        if name_filter.strip():
            results = [p for p in results if name_filter.casefold() in p["title"].casefold()]
        st.session_state.catalogue_search = {"results": results, "comparisons": comparisons}
    if "catalogue_search" in st.session_state:
        result = st.session_state.catalogue_search
        matches = pd.DataFrame(result["results"])
        st.markdown('<div class="section-kicker">SEARCH RESULTS</div>', unsafe_allow_html=True)
        a, b, c = st.columns(3)
        a.metric("Matching products", len(matches))
        b.metric("Records examined", result["comparisons"])
        c.metric("Average match price", f"₹{matches['price'].mean():,.0f}" if not matches.empty else "—")
        if not matches.empty:
            left, right = st.columns([1.4, 1], gap="large")
            with left:
                st.dataframe(matches, hide_index=True, width="stretch")
            with right:
                fig = px.bar(matches.sort_values("price"), x="price", y="title", orientation="h",
                             color="category", text="price",
                             labels={"price": "Price (₹)", "title": ""})
                fig.update_traces(texttemplate="₹%{x:,.0f}", textposition="outside")
                fig.update_layout(template="plotly_white", height=max(260, 48 * len(matches)),
                                  margin=dict(l=8, r=30, t=25, b=8), yaxis_title="", xaxis_title="Price (₹)",
                                  showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        else:
            st.info("No products match these filters. Try a higher budget or another category.")

    st.markdown('<div class="section-kicker">BROWSE THE CATALOGUE</div>', unsafe_allow_html=True)
    overview = df.groupby("category", as_index=False).agg(Products=("id", "count"), AveragePrice=("price", "mean"))
    col1, col2 = st.columns([1, 1.5], gap="large")
    with col1:
        st.dataframe(overview, hide_index=True, width="stretch")
    with col2:
        fig = px.treemap(df, path=["category", "title"], values="stock", color="price",
                         color_continuous_scale=["#CBD5E1", "#334155"],
                         hover_data={"id": True, "price": ":,.0f", "stock": True})
        fig.update_layout(template="plotly_white", height=320, margin=dict(l=5, r=5, t=10, b=5),
                          paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    with st.expander("View all product records"):
        st.dataframe(df, hide_index=True, width="stretch")
