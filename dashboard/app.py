import streamlit as st

from styles import apply_styles
from pages import home, products, inventory, analytics, duplicates, performance, co1_sessions, co2_sessions, approximate_analytics

st.set_page_config(page_title="Smart Marketplace", page_icon="favicon.svg", layout="wide",
                   initial_sidebar_state="expanded")

page_objects = {
    "Overview": st.Page(home.render, title="Overview", icon=":material/dashboard:",
                        url_path="overview", default=True),
    "Products": st.Page(products.render, title="Products", icon=":material/inventory_2:",
                        url_path="products"),
    "Inventory": st.Page(inventory.render, title="Inventory", icon=":material/warehouse:",
                         url_path="inventory"),
    "Analytics": st.Page(analytics.render, title="Analytics", icon=":material/analytics:",
                         url_path="analytics"),
    "Duplicate Detection": st.Page(duplicates.render, title="Duplicate Detection",
                                   icon=":material/content_copy:", url_path="duplicates"),
    "Performance": st.Page(performance.render, title="Performance", icon=":material/speed:",
                           url_path="performance"),
    "Search Optimization": st.Page(co1_sessions.render, title="Search Optimization", icon=":material/tune:",
                            url_path="search-optimization"),
    "Advanced Data Services": st.Page(co2_sessions.render, title="Advanced Data Services", icon=":material/hub:",
                            url_path="advanced-data-services"),
    "Approximate Analytics": st.Page(approximate_analytics.render, title="Approximate Analytics",
                            icon=":material/insights:", url_path="approximate-analytics")
}

current_page = st.navigation(list(page_objects.values()), position="hidden")
apply_styles()

with st.sidebar:
    st.markdown("""
        <div class="sidebar-brand">
            <h2>🛒 Smart Marketplace</h2>
            <p>Search & Real-Time Analytics</p>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("##### MAIN MENU")
    st.page_link(page_objects["Overview"], label="Overview", icon=":material/dashboard:")
    st.page_link(page_objects["Products"], label="Products", icon=":material/inventory_2:")
    st.page_link(page_objects["Inventory"], label="Inventory", icon=":material/warehouse:")
    st.markdown("---")
    st.markdown("##### INSIGHTS")
    st.page_link(page_objects["Analytics"], label="Analytics", icon=":material/analytics:")
    st.page_link(page_objects["Duplicate Detection"], label="Duplicate Detection", icon=":material/content_copy:")
    st.page_link(page_objects["Performance"], label="Performance", icon=":material/speed:")
    st.page_link(page_objects["Search Optimization"], label="Search Optimization", icon=":material/tune:")
    st.page_link(page_objects["Advanced Data Services"], label="Advanced Data Services", icon=":material/hub:")
    st.page_link(page_objects["Approximate Analytics"], label="Approximate Analytics", icon=":material/insights:")
    st.markdown("---")
    st.markdown("""
        <div class="sidebar-footer">
            <p><b>Marketplace Intelligence Platform</b></p>
            <p>Product Search & Analytics</p>
        </div>
        """, unsafe_allow_html=True)

current_page.run()
