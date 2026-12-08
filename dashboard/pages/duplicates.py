import streamlit as st
import pandas as pd
from difflib import SequenceMatcher

from data.products import products


def normalize_name(name):
    return " ".join(str(name).lower().split())


def render():
    st.title("🔍 Duplicate Product Detection")
    st.write("Identify duplicate and potentially similar products in the marketplace catalogue.")
    df = pd.DataFrame(products)
    exact_name_groups = {}
    attribute_groups = {}
    for product in products:
        normalized = normalize_name(product["title"])
        exact_name_groups.setdefault(normalized, []).append(product)
        signature = (normalized, product["category"], product["price"])
        attribute_groups.setdefault(signature, []).append(product)
    exact_duplicates = [group for group in exact_name_groups.values() if len(group) > 1]
    attribute_duplicates = [group for group in attribute_groups.values() if len(group) > 1]
    similar_pairs = []
    for i in range(len(products)):
        for j in range(i + 1, len(products)):
            first, second = products[i], products[j]
            similarity = SequenceMatcher(None, normalize_name(first["title"]),
                                          normalize_name(second["title"])).ratio()
            if 0.85 <= similarity < 1.0:
                similar_pairs.append({"Product 1": first["title"], "Product 2": second["title"],
                                      "Similarity": f"{similarity * 100:.1f}%"})
    col1, col2, col3 = st.columns(3)
    col1.metric("Exact Name Groups", len(exact_duplicates))
    col2.metric("Matching Attribute Groups", len(attribute_duplicates))
    col3.metric("Similar Name Pairs", len(similar_pairs))
    st.markdown("---")
    st.subheader("Exact Duplicate Names")
    if exact_duplicates:
        rows = [{"Product ID": p["id"], "Product Name": p["title"],
                 "Category": p["category"], "Price": p["price"]}
                for group in exact_duplicates for p in group]
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    else:
        st.success("No exact duplicate product names found.")
    st.markdown("---")
    st.subheader("Matching Product Attributes")
    if attribute_duplicates:
        rows = [{"Product ID": p["id"], "Product Name": p["title"],
                 "Category": p["category"], "Price": p["price"]}
                for group in attribute_duplicates for p in group]
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    else:
        st.info("No matching name, category and price groups found.")
    st.markdown("---")
    st.subheader("Potentially Similar Product Names")
    if similar_pairs:
        st.dataframe(pd.DataFrame(similar_pairs), hide_index=True, width="stretch")
    else:
        st.success("No potentially similar product names found.")
    st.caption("Similarity detection uses a name similarity threshold of 85%. A similar name does not necessarily mean a duplicate product.")
