
def apply_styles():
    import streamlit as st

    st.markdown("""
    <style>
    /* Main application */
    .stApp {
        background-color: #E5E7EB;
        color: #27272A;
    }

    header[data-testid="stHeader"] {
        background-color: #374151;
    }

    header[data-testid="stHeader"] * {
        color: #FFFFFF !important;
    }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #D1D5DB;
        border-right: 1px solid #9CA3AF;
    }

    section[data-testid="stSidebar"] * {
        color: #27272A;
    }

    .sidebar-brand {
        padding: 12px 4px 18px 4px;
    }

    .sidebar-brand h2 {
        font-size: 21px;
        font-weight: 700;
        margin-bottom: 5px;
        color: #1F2937 !important;
    }

    .sidebar-brand p {
        font-size: 12px;
        color: #6B7280 !important;
        margin: 0;
    }

    section[data-testid="stSidebar"] h5 {
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1px;
        color: #6B7280 !important;
        margin-top: 12px;
        margin-bottom: 10px;
    }

    [data-testid="stSidebar"] [data-testid="stPageLink"] {
        border-radius: 9px;
        margin: 4px 0;
        padding: 5px 10px;
        transition: background-color 0.2s ease;
    }

    [data-testid="stSidebar"] [data-testid="stPageLink"]:hover {
        background-color: #BCC5D1;
    }

    [data-testid="stSidebar"] [aria-current="page"] {
        background-color: #374151;
        border-radius: 9px;
    }

    [data-testid="stSidebar"] [aria-current="page"] * {
        color: #FFFFFF !important;
        font-weight: 600;
    }

    .sidebar-footer {
        padding: 10px 4px;
        font-size: 12px;
        color: #6B7280 !important;
    }

    .sidebar-footer p {
        margin: 3px 0;
    }

    /* Page layout */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    h1, h2, h3 {
        color: #27272A;
    }

    /* Metrics */
    div[data-testid="stMetric"] {
        background-color: #F9FAFB;
        border: 1px solid #D1D5DB;
        padding: 18px;
        border-radius: 12px;
        box-shadow: 0 2px 5px rgba(0,0,0,0.04);
    }

    div[data-testid="stMetricLabel"] {
        color: #6B7280;
    }

    div[data-testid="stMetricValue"] {
        color: #27272A;
    }

    /* Dashboard cards */
    .dashboard-card {
        background-color: #F9FAFB;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #D1D5DB;
        margin-bottom: 15px;
    }

    /* All Streamlit buttons */
    div.stButton > button,
    div.stFormSubmitButton > button,
    div[data-testid="stDownloadButton"] > button,
    button[data-testid^="stBaseButton"] {
        background-color: #374151 !important;
        color: #FFFFFF !important;
        border: 1px solid #374151 !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
    }

    div.stButton > button *,
    div.stFormSubmitButton > button *,
    div[data-testid="stDownloadButton"] > button *,
    button[data-testid^="stBaseButton"] * {
        color: #FFFFFF !important;
        fill: #FFFFFF !important;
    }

    div.stButton > button:hover,
    div.stFormSubmitButton > button:hover,
    div[data-testid="stDownloadButton"] > button:hover,
    button[data-testid^="stBaseButton"]:hover {
        background-color: #1F2937 !important;
        border-color: #1F2937 !important;
        color: #FFFFFF !important;
    }

    div.stButton > button:disabled,
    div.stFormSubmitButton > button:disabled {
        background-color: #9CA3AF !important;
        color: #FFFFFF !important;
        border-color: #9CA3AF !important;
        opacity: 1 !important;
    }

    /* Tabs */
    button[data-baseweb="tab"] {
        color: #374151 !important;
    }

    button[data-baseweb="tab"] p {
        color: #374151 !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: #111827 !important;
        font-weight: 700 !important;
    }

    /* Input controls */
    input, textarea {
        color: #27272A !important;
    }

    /* Data tables */
    div[data-testid="stDataFrame"] {
        background-color: #F9FAFB;
        border-radius: 10px;
    }

    hr {
        border-color: #D1D5DB;
    }
    </style>
    """, unsafe_allow_html=True)
