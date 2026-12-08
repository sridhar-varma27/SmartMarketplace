import streamlit as st

from styles import apply_styles
from pages import home, products, inventory, analytics, duplicates, performance, co1_sessions, co2_sessions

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
    "CO1 Sessions": st.Page(co1_sessions.render, title="CO1 Sessions", icon=":material/school:",
                            url_path="co1-sessions"),
    "CO2 Sessions": st.Page(co2_sessions.render, title="CO2 Sessions", icon=":material/account_tree:",
                            url_path="co2-sessions")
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
    st.markdown("##### ANALYSIS")
    st.page_link(page_objects["Analytics"], label="Analytics", icon=":material/analytics:")
    st.page_link(page_objects["Duplicate Detection"], label="Duplicate Detection", icon=":material/content_copy:")
    st.page_link(page_objects["Performance"], label="Performance", icon=":material/speed:")
    st.page_link(page_objects["CO1 Sessions"], label="CO1 Sessions", icon=":material/school:")
    st.page_link(page_objects["CO2 Sessions"], label="CO2 Sessions", icon=":material/account_tree:")
    st.markdown("---")
    st.markdown("""
        <div class="sidebar-footer">
            <p><b>AEDS Academic Project</b></p>
            <p>Smart Marketplace System</p>
            <p>2026–2027</p>
        </div>
        """, unsafe_allow_html=True)

current_page.run()
