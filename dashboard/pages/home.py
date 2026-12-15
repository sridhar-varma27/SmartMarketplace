import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from data.products import products


PALETTE = ["#334155", "#64748B", "#0F766E", "#D97706", "#94A3B8", "#475569"]


def _chart_layout(fig, height=320):
    fig.update_layout(
        template="plotly_white", height=height, margin=dict(l=12, r=12, t=48, b=12),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#334155", family="Arial"), title_font_size=16,
        legend_title_text=""
    )
    return fig


def render():
    df = pd.DataFrame(products)
    total_products = len(df)
    total_categories = df["category"].nunique()
    total_stock = int(df["stock"].sum())
    out_of_stock = int((df["stock"] == 0).sum())
    available = total_products - out_of_stock
    stock_value = int((df["price"] * df["stock"]).sum())

    st.markdown("""
    <div class="page-hero">
      <div class="hero-eyebrow">MARKETPLACE CONTROL CENTER</div>
      <div class="hero-title">Smart Marketplace Overview</div>
      <div class="hero-copy">A live-style view of your product catalogue, stock health and pricing mix.</div>
    </div>
    """, unsafe_allow_html=True)

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Catalogue products", f"{total_products:,}", help="Products in the current sample catalogue")
    k2.metric("Available products", f"{available:,}", f"{available / total_products:.0%} of catalogue")
    k3.metric("Units in stock", f"{total_stock:,}")
    k4.metric("Out of stock", f"{out_of_stock:,}", "Needs attention" if out_of_stock else "All stocked")

    st.markdown('<div class="section-kicker">CATALOGUE SNAPSHOT</div>', unsafe_allow_html=True)
    left, right = st.columns([1, 1.35], gap="large")
    with left:
        with st.container(border=True):
            st.subheader("Category mix")
            category = df.groupby("category", as_index=False).size().rename(columns={"size": "Products"})
            fig = px.pie(category, names="category", values="Products", hole=0.62,
                         color_discrete_sequence=PALETTE)
            fig.update_traces(textposition="inside", textinfo="percent", marker=dict(line=dict(color="white", width=2)))
            fig = _chart_layout(fig, 290)
            fig.add_annotation(text=f"<b>{total_products}</b><br><span style='font-size:11px'>products</span>",
                               x=0.5, y=0.5, showarrow=False, font=dict(size=20, color="#1F2937"))
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
            st.caption("Share of catalogue listings in each product category.")
    with right:
        with st.container(border=True):
            st.subheader("Stock by product")
            stock_df = df.sort_values("stock", ascending=True)
            stock_df["Stock status"] = stock_df["stock"].apply(lambda n: "Out of stock" if n == 0 else ("Low stock" if n <= 2 else "In stock"))
            colors = {"Out of stock": "#B91C1C", "Low stock": "#D97706", "In stock": "#64748B"}
            fig = px.bar(stock_df, x="stock", y="title", orientation="h", color="Stock status",
                         color_discrete_map=colors, text="stock",
                         labels={"stock": "Units available", "title": ""})
            fig.update_traces(textposition="outside", cliponaxis=False)
            fig.update_layout(yaxis=dict(title="", tickfont=dict(size=11)), xaxis=dict(title="Units available", rangemode="tozero"),
                             legend=dict(orientation="h", y=1.12, x=0))
            st.plotly_chart(_chart_layout(fig, 350), width="stretch", config={"displayModeBar": False})
            st.caption("Products are grouped by current stock availability.")

    a, b = st.columns([1.15, 1], gap="large")
    with a:
        with st.container(border=True):
            st.subheader("Price positioning")
            fig = px.scatter(df, x="price", y="stock", color="category", size="stock",
                             hover_name="title", hover_data={"id": True, "price": ":,.0f", "stock": True},
                             color_discrete_sequence=PALETTE,
                             labels={"price": "Price (₹)", "stock": "Units in stock", "category": "Category"})
            fig.update_traces(marker=dict(opacity=0.82, line=dict(width=1, color="white")))
            st.plotly_chart(_chart_layout(fig, 300), width="stretch", config={"displayModeBar": False})
            st.caption("Each point represents one catalogue product; bubble size reflects stock.")
    with b:
        with st.container(border=True):
            st.subheader("Catalogue health")
            health = pd.DataFrame({
                "Status": ["In stock", "Low stock", "Out of stock"],
                "Products": [int((df["stock"] > 2).sum()), int(df["stock"].between(1, 2).sum()), out_of_stock]
            })
            fig = px.bar(health, x="Products", y="Status", orientation="h", text="Products",
                         color="Status",
                         color_discrete_map={"In stock": "#64748B", "Low stock": "#D97706", "Out of stock": "#B91C1C"})
            fig.update_traces(textposition="outside")
            fig.update_layout(showlegend=False, xaxis_title="Products", yaxis_title="")
            st.plotly_chart(_chart_layout(fig, 205), width="stretch", config={"displayModeBar": False})
            st.metric("Inventory retail value", f"₹{stock_value:,.0f}", help="Sum of listed price multiplied by units in stock; not sales revenue.")
            st.caption("Stock health is calculated from the current catalogue snapshot.")

    st.markdown('<div class="section-kicker">LATEST CATALOGUE RECORDS</div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.dataframe(df, hide_index=True, width="stretch", height=300)
