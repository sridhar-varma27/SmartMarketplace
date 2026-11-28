import streamlit as st
import pandas as pd
from pathlib import Path

from data.products import products


def render():
    favicon_path = Path(__file__).resolve().parents[1] / "favicon.png"
    col1, col2 = st.columns([0.07, 0.93], vertical_alignment="center")
    with col1:
        st.image(str(favicon_path), width=45)
    with col2:
        st.title("Smart Marketplace Overview")
    st.write("Monitor product catalogue, inventory and marketplace activity.")
    df = pd.DataFrame(products)
    total_products = len(df)
    total_categories = df["category"].nunique()
    total_stock = int(df["stock"].sum())
    out_of_stock = int((df["stock"] == 0).sum())
    average_price = df["price"].mean()
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Products", total_products)
    col2.metric("Categories", total_categories)
    col3.metric("Total Stock", total_stock)
    col4.metric("Out of Stock", out_of_stock)
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Catalogue Summary")
        st.metric("Average Product Price", f"₹{average_price:,.2f}")
        st.metric("Available Products", int((df["stock"] > 0).sum()))
    with col2:
        st.subheader("Category Summary")
        category_counts = df.groupby("category").size().reset_index(name="Products")
        st.dataframe(category_counts, hide_index=True, width="stretch")
    st.markdown("---")
    st.subheader("Recent Product Catalogue")
    st.dataframe(df, hide_index=True, width="stretch")
