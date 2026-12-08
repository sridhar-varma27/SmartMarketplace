import streamlit as st
import pandas as pd

from data.products import products
from src.linear_search import linear_search


def render():
    st.title("📦 Product Catalogue")
    st.write("Explore products and search using the Linear Search algorithm.")
    df = pd.DataFrame(products)
    col1, col2, col3 = st.columns(3)
    categories = sorted(df["category"].unique().tolist())
    with col1:
        category = st.selectbox("Product Category", categories)
    with col2:
        max_price = st.number_input("Maximum Price (₹)", min_value=0, value=60000, step=5000)
    with col3:
        name_filter = st.text_input("Search Product Name")
    if st.button("Search Products"):
        results, comparisons = linear_search(products, category, max_price)
        if name_filter.strip():
            results = [p for p in results if name_filter.lower() in p["title"].lower()]
        st.markdown("---")
        st.subheader("Search Results")
        col1, col2 = st.columns(2)
        col1.metric("Matching Products", len(results))
        col2.metric("Linear Search Comparisons", comparisons)
        if results:
            st.dataframe(pd.DataFrame(results), hide_index=True, width="stretch")
        else:
            st.info("No matching products found.")
    st.markdown("---")
    st.subheader("Complete Product Catalogue")
    st.dataframe(df, hide_index=True, width="stretch")
