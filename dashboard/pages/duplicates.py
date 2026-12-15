import streamlit as st
import pandas as pd
import plotly.express as px
from difflib import SequenceMatcher
from data.products import products


def normalize_name(name):
    return " ".join(str(name).lower().split())


def render():
    st.markdown("""
    <div class="page-hero">
      <div class="hero-eyebrow">CATALOGUE QUALITY</div>
      <div class="hero-title">Duplicate Detection</div>
      <div class="hero-copy">Review repeated listings and near-duplicate product names before they affect catalogue quality.</div>
    </div>
    """, unsafe_allow_html=True)
    exact_groups, attribute_groups, similar_pairs = {}, {}, []
    for product in products:
        normalized = normalize_name(product["title"])
        exact_groups.setdefault(normalized, []).append(product)
        attribute_groups.setdefault((normalized, product["category"], product["price"]), []).append(product)
    exact_duplicates = [group for group in exact_groups.values() if len(group) > 1]
    attribute_duplicates = [group for group in attribute_groups.values() if len(group) > 1]
    threshold = st.slider("Near-duplicate similarity threshold", 70, 100, 85, step=1)
    for i in range(len(products)):
        for j in range(i + 1, len(products)):
            first, second = products[i], products[j]
            score = SequenceMatcher(None, normalize_name(first["title"]), normalize_name(second["title"])).ratio()
            if threshold / 100 <= score < 1.0:
                similar_pairs.append({"Product 1": first["title"], "Product 2": second["title"],
                                      "Similarity": round(score * 100, 1), "Category": first["category"]})
    c1, c2, c3 = st.columns(3)
    c1.metric("Exact duplicate groups", len(exact_duplicates))
    c2.metric("Attribute matches", len(attribute_duplicates))
    c3.metric("Similar name pairs", len(similar_pairs))
    st.markdown('<div class="section-kicker">SIMILARITY REVIEW</div>', unsafe_allow_html=True)
    if similar_pairs:
        sim_df = pd.DataFrame(similar_pairs).sort_values("Similarity", ascending=False)
        left, right = st.columns([1.25, 0.75], gap="large")
        with left:
            st.dataframe(sim_df, hide_index=True, width="stretch")
        with right:
            fig = px.bar(sim_df.sort_values("Similarity"), x="Similarity", y="Product 1",
                         orientation="h", color="Similarity", range_color=[threshold, 100],
                         color_continuous_scale=["#CBD5E1", "#B45309"],
                         labels={"Similarity": "Name similarity (%)", "Product 1": ""})
            fig.add_vline(x=threshold, line_dash="dash", line_color="#B91C1C",
                          annotation_text=f"{threshold}% threshold")
            fig.update_layout(template="plotly_white", height=max(280, 45 * len(sim_df)),
                              margin=dict(l=8, r=15, t=35, b=8), yaxis_title="",
                              coloraxis_showscale=False, paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    else:
        st.success("No near-duplicate names found at the selected threshold.")
    with st.expander("Exact duplicate names", expanded=True):
        if exact_duplicates:
            rows = [{"Product ID": p["id"], "Product Name": p["title"], "Category": p["category"], "Price": p["price"]}
                    for group in exact_duplicates for p in group]
            st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        else:
            st.info("No exact duplicate product names in the current catalogue.")
    with st.expander("Matching product attributes"):
        if attribute_duplicates:
            rows = [{"Product ID": p["id"], "Product Name": p["title"], "Category": p["category"], "Price": p["price"]}
                    for group in attribute_duplicates for p in group]
            st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        else:
            st.info("No identical name, category and price groups in the current catalogue.")
    st.caption("Similarity is based on product-name text using SequenceMatcher. A high score flags a candidate for human review; it does not prove two listings are duplicates.")
