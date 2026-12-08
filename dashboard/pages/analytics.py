import streamlit as st
import pandas as pd
import plotly.express as px

from data.products import products


def render():
    st.title("📊 Marketplace Analytics")
    st.write("Analyze product prices, categories and inventory.")
    df = pd.DataFrame(products)
    col1, col2, col3 = st.columns(3)
    col1.metric("Average Price", f"₹{df['price'].mean():,.2f}")
    col2.metric("Minimum Price", f"₹{df['price'].min():,.2f}")
    col3.metric("Maximum Price", f"₹{df['price'].max():,.2f}")
    st.markdown("---")
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Products by Category")
        category_data = df.groupby("category").size().reset_index(name="Products")
        fig = px.bar(category_data, x="category", y="Products", title="Category Distribution",
                     labels={"category": "Category", "Products": "Number of Products"},
                     template="simple_white")
        st.plotly_chart(fig, width="stretch")
    with col2:
        st.subheader("Average Price by Category")
        price_data = df.groupby("category")["price"].mean().reset_index()
        fig = px.bar(price_data, x="category", y="price", title="Average Price",
                     labels={"category": "Category", "price": "Average Price (₹)"},
                     template="simple_white")
        st.plotly_chart(fig, width="stretch")
    st.markdown("---")
    st.subheader("Product Price Distribution")
    fig = px.histogram(df, x="price", nbins=10, title="Distribution of Product Prices",
                       labels={"price": "Price (₹)"}, template="simple_white")
    st.plotly_chart(fig, width="stretch")
    st.subheader("Product Stock Analysis")
    fig = px.bar(df, x="title", y="stock", title="Stock Quantity by Product",
                 labels={"title": "Product", "stock": "Stock Quantity"}, template="simple_white")
    st.plotly_chart(fig, width="stretch")
