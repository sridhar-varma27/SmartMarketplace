import streamlit as st
import pandas as pd
import plotly.express as px
from data.products import products


STATUS_COLORS = {"Healthy": "#64748B", "Low stock": "#D97706", "Out of stock": "#B91C1C"}


def _layout(fig, height=330):
    fig.update_layout(template="plotly_white", height=height,
                      margin=dict(l=12, r=12, t=45, b=12),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#334155", family="Arial"))
    return fig


def render():
    df = pd.DataFrame(products).copy()
    df["Stock status"] = df["stock"].apply(lambda n: "Out of stock" if n == 0 else ("Low stock" if n <= 2 else "Healthy"))
    total_stock = int(df["stock"].sum())
    available = int((df["stock"] > 0).sum())
    unavailable = int((df["stock"] == 0).sum())
    low_stock = int(df["stock"].between(1, 2).sum())
    stock_value = int((df["price"] * df["stock"]).sum())

    st.markdown("""
    <div class="page-hero">
      <div class="hero-eyebrow">STOCK OPERATIONS</div>
      <div class="hero-title">Inventory Management</div>
      <div class="hero-copy">Track stock availability, identify replenishment priorities and review inventory value.</div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total stock units", f"{total_stock:,}")
    c2.metric("Products available", f"{available:,}")
    c3.metric("Low-stock products", f"{low_stock:,}", "Replenishment watch" if low_stock else "No low-stock items")
    c4.metric("Out of stock", f"{unavailable:,}", "Action required" if unavailable else "No stockouts")

    st.markdown('<div class="section-kicker">INVENTORY HEALTH</div>', unsafe_allow_html=True)
    left, right = st.columns([0.9, 1.1], gap="large")
    with left:
        with st.container(border=True):
            st.subheader("Stock status split")
            status = df["Stock status"].value_counts().rename_axis("Status").reset_index(name="Products")
            fig = px.pie(status, names="Status", values="Products", hole=0.58,
                         color="Status", color_discrete_map=STATUS_COLORS)
            fig.update_traces(textinfo="label+percent", marker=dict(line=dict(color="white", width=2)))
            fig.add_annotation(text=f"<b>{len(df)}</b><br><span style='font-size:11px'>SKUs</span>",
                               x=0.5, y=0.5, showarrow=False, font=dict(size=20, color="#1F2937"))
            st.plotly_chart(_layout(fig, 320), width="stretch", config={"displayModeBar": False})
    with right:
        with st.container(border=True):
            st.subheader("Units by product")
            ordered = df.sort_values("stock", ascending=True)
            fig = px.bar(ordered, x="stock", y="title", orientation="h", color="Stock status",
                         color_discrete_map=STATUS_COLORS, text="stock",
                         labels={"stock": "Units", "title": ""})
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_layout(yaxis_title="", xaxis_title="Available units", legend_title="")
            st.plotly_chart(_layout(fig, 350), width="stretch", config={"displayModeBar": False})

    with st.container(border=True):
        st.subheader("Inventory value by product")
        value_df = df.assign(InventoryValue=df["price"] * df["stock"]).sort_values("InventoryValue")
        fig = px.bar(value_df, x="InventoryValue", y="title", orientation="h",
                     color="InventoryValue", color_continuous_scale=["#CBD5E1", "#334155"],
                     labels={"InventoryValue": "Listed value of stock (₹)", "title": ""})
        fig.update_traces(hovertemplate="%{y}<br>Stock value: ₹%{x:,.0f}<extra></extra>")
        fig.update_layout(coloraxis_showscale=False, yaxis_title="", xaxis_title="Listed value of stock (₹)")
        st.plotly_chart(_layout(fig, 360), width="stretch", config={"displayModeBar": False})
        st.metric("Total listed inventory value", f"₹{stock_value:,.0f}")
        st.caption("Calculated as listed unit price × current stock quantity. This is not realized revenue or accounting valuation.")

    st.markdown('<div class="section-kicker">REPLENISHMENT REVIEW</div>', unsafe_allow_html=True)
    low_df = df[df["stock"] <= 2].sort_values(["stock", "price"])
    if not low_df.empty:
        st.dataframe(low_df[["id", "title", "category", "stock", "price", "Stock status"]],
                     hide_index=True, width="stretch")
    else:
        st.success("No products currently meet the low-stock threshold (2 units or fewer).")

    with st.expander("View complete inventory table"):
        st.dataframe(df, hide_index=True, width="stretch")
