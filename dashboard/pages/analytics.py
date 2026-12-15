import streamlit as st
import pandas as pd
import plotly.express as px
from data.products import products


PALETTE = ["#334155", "#64748B", "#0F766E", "#D97706", "#94A3B8", "#475569"]


def _layout(fig, height=340):
    fig.update_layout(template="plotly_white", height=height,
                      margin=dict(l=12, r=12, t=48, b=12),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(color="#334155", family="Arial"))
    return fig


def render():
    df = pd.DataFrame(products)
    st.markdown("""
    <div class="page-hero">
      <div class="hero-eyebrow">DATA EXPLORATION</div>
      <div class="hero-title">Marketplace Analytics</div>
      <div class="hero-copy">Explore catalogue composition, pricing patterns and inventory distribution.</div>
    </div>
    """, unsafe_allow_html=True)

    total_value = int((df["price"] * df["stock"]).sum())
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Average price", f"₹{df['price'].mean():,.0f}")
    c2.metric("Median price", f"₹{df['price'].median():,.0f}")
    c3.metric("Highest listed price", f"₹{df['price'].max():,.0f}")
    c4.metric("Stock value", f"₹{total_value:,.0f}", help="Listed price × units in stock; not sales revenue.")

    st.markdown('<div class="section-kicker">PRODUCT & PRICE INSIGHTS</div>', unsafe_allow_html=True)
    left, right = st.columns(2, gap="large")
    with left:
        with st.container(border=True):
            st.subheader("Catalogue by category")
            category = df.groupby("category", as_index=False).size().rename(columns={"size": "Products"})
            fig = px.bar(category.sort_values("Products"), x="Products", y="category",
                         orientation="h", text="Products", color="category",
                         color_discrete_sequence=PALETTE,
                         labels={"category": "Category", "Products": "Products"})
            fig.update_traces(textposition="outside")
            fig.update_layout(showlegend=False, xaxis_title="Number of products", yaxis_title="")
            st.plotly_chart(_layout(fig), width="stretch", config={"displayModeBar": False})
    with right:
        with st.container(border=True):
            st.subheader("Average price by category")
            prices = df.groupby("category", as_index=False)["price"].mean().sort_values("price")
            fig = px.bar(prices, x="price", y="category", orientation="h", text="price",
                         color="price", color_continuous_scale=["#CBD5E1", "#334155"],
                         labels={"category": "Category", "price": "Average price (₹)"})
            fig.update_traces(texttemplate="₹%{x:,.0f}", textposition="outside")
            fig.update_layout(coloraxis_showscale=False, xaxis_title="Average listed price (₹)", yaxis_title="")
            st.plotly_chart(_layout(fig), width="stretch", config={"displayModeBar": False})

    left, right = st.columns(2, gap="large")
    with left:
        with st.container(border=True):
            st.subheader("Price distribution")
            fig = px.histogram(df, x="price", color="category", nbins=12,
                               color_discrete_sequence=PALETTE,
                               labels={"price": "Listed price (₹)", "count": "Products"})
            fig.update_layout(bargap=0.12, xaxis_title="Listed price (₹)", yaxis_title="Number of products")
            st.plotly_chart(_layout(fig, 320), width="stretch", config={"displayModeBar": False})
    with right:
        with st.container(border=True):
            st.subheader("Price vs. stock")
            fig = px.scatter(df, x="price", y="stock", color="category", size="stock",
                             hover_name="title", hover_data=["id"],
                             color_discrete_sequence=PALETTE,
                             labels={"price": "Listed price (₹)", "stock": "Units in stock"})
            fig.update_traces(marker=dict(opacity=0.8, line=dict(width=1, color="white")))
            st.plotly_chart(_layout(fig, 320), width="stretch", config={"displayModeBar": False})

    st.markdown('<div class="section-kicker">CATEGORY DETAIL</div>', unsafe_allow_html=True)
    selected = st.selectbox("Inspect a category", ["All categories"] + sorted(df["category"].unique().tolist()))
    detail = df if selected == "All categories" else df[df["category"] == selected]
    st.dataframe(detail[["id", "title", "category", "price", "stock"]].sort_values("price", ascending=False),
                 hide_index=True, width="stretch")
    st.caption("All charts are derived from the current sample catalogue. Sales, visitor and historical trend data are not present in this dataset.")
