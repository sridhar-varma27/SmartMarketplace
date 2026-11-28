import streamlit as st
import pandas as pd
import plotly.express as px

from data.products import products


def render():
    st.title("🏬 Inventory Management")
    st.write("Monitor product quantities and stock availability.")
    df = pd.DataFrame(products)
    total_stock = int(df["stock"].sum())
    available = int((df["stock"] > 0).sum())
    unavailable = int((df["stock"] == 0).sum())
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Stock Units", total_stock)
    col2.metric("Products In Stock", available)
    col3.metric("Out of Stock Products", unavailable)
    st.markdown("---")
    st.subheader("Stock Availability")
    stock_status = df.copy()
    stock_status["Status"] = stock_status["stock"].apply(lambda value: "Available" if value > 0 else "Out of Stock")
    fig = px.pie(stock_status, names="Status", title="Product Availability Distribution",
                 hole=0.45, color="Status",
                 color_discrete_map={"Available": "#64748B", "Out of Stock": "#9CA3AF"})
    st.plotly_chart(fig, width="stretch")
    st.markdown("---")
    st.subheader("Product Stock Details")
    st.dataframe(stock_status, hide_index=True, width="stretch")
    st.subheader("Out of Stock Products")
    out_of_stock = df[df["stock"] == 0]
    if not out_of_stock.empty:
        st.dataframe(out_of_stock, hide_index=True, width="stretch")
    else:
        st.success("All products are currently in stock.")
