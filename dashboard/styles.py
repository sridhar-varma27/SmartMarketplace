def apply_styles():
    import streamlit as st

    st.markdown("""
    <style>
    :root { color-scheme: light; }
    .stApp { background: #EEF1F5; color: #1F2937; }
    header[data-testid="stHeader"] { background: #263445; }
    header[data-testid="stHeader"] * { color: #FFFFFF !important; }
    section[data-testid="stSidebar"] { background: #E1E6ED; border-right: 1px solid #CBD5E1; }
    section[data-testid="stSidebar"] * { color: #273548; }
    .sidebar-brand { padding: 14px 4px 18px; }
    .sidebar-brand h2 { font-size: 21px; font-weight: 750; margin: 0 0 5px; color: #1F2937 !important; }
    .sidebar-brand p { font-size: 12px; color: #64748B !important; margin: 0; }
    section[data-testid="stSidebar"] h5 { font-size: 10px; font-weight: 800; letter-spacing: 1.2px; color: #64748B !important; margin: 15px 0 9px; }
    [data-testid="stSidebar"] [data-testid="stPageLink"] { border-radius: 9px; margin: 4px 0; padding: 6px 10px; transition: background .2s ease; }
    [data-testid="stSidebar"] [data-testid="stPageLink"]:hover { background: #CBD5E1; }
    [data-testid="stSidebar"] [aria-current="page"] { background: #334155; border-radius: 9px; }
    [data-testid="stSidebar"] [aria-current="page"] * { color: white !important; font-weight: 650; }
    .sidebar-footer { padding: 12px 4px; font-size: 12px; color: #64748B !important; }
    .sidebar-footer p { margin: 3px 0; }
    .block-container { padding-top: 1.7rem; padding-bottom: 2.5rem; max-width: 1500px; }
    h1, h2, h3 { color: #1F2937; letter-spacing: -0.025em; }
    h2 { font-size: 1.22rem !important; }
    .page-hero { background: linear-gradient(115deg, #263445 0%, #40566F 100%); color: white; border-radius: 16px; padding: 27px 30px; margin: 0 0 22px; box-shadow: 0 8px 22px rgba(30,41,59,.10); }
    .hero-eyebrow { color: #CBD5E1; font-size: 10px; font-weight: 800; letter-spacing: 1.6px; margin-bottom: 8px; }
    .hero-title { color: #FFFFFF; font-size: clamp(25px, 3vw, 34px); font-weight: 750; letter-spacing: -1px; line-height: 1.2; }
    .hero-copy { color: #E2E8F0; font-size: 13px; margin-top: 8px; }
    .section-kicker { color: #64748B; font-size: 10px; font-weight: 800; letter-spacing: 1.4px; margin: 22px 0 10px; }
    div[data-testid="stMetric"] { background: #FFFFFF; border: 1px solid #D9E0E8; padding: 16px 18px; border-radius: 13px; box-shadow: 0 3px 12px rgba(15,23,42,.035); min-height: 105px; }
    div[data-testid="stMetricLabel"] { color: #64748B; font-size: 12px; }
    div[data-testid="stMetricValue"] { color: #1E293B; font-weight: 750; }
    div[data-testid="stMetricDelta"] { font-size: 11px; }
    div[data-testid="stVerticalBlockBorderWrapper"] { background: #FFFFFF; border-color: #D9E0E8 !important; border-radius: 14px; }
    .dashboard-card { background: white; padding: 20px; border-radius: 13px; border: 1px solid #D9E0E8; margin-bottom: 15px; }
    div.stButton > button, div.stFormSubmitButton > button, div[data-testid="stDownloadButton"] > button, button[data-testid^="stBaseButton"] { background: #334155 !important; color: #FFFFFF !important; border: 1px solid #334155 !important; border-radius: 8px !important; font-weight: 650 !important; }
    div.stButton > button *, div.stFormSubmitButton > button *, div[data-testid="stDownloadButton"] > button *, button[data-testid^="stBaseButton"] * { color: #FFFFFF !important; fill: #FFFFFF !important; }
    div.stButton > button:hover, div.stFormSubmitButton > button:hover, div[data-testid="stDownloadButton"] > button:hover, button[data-testid^="stBaseButton"]:hover { background: #1E293B !important; border-color: #1E293B !important; }
    button[data-baseweb="tab"], button[data-baseweb="tab"] p { color: #475569 !important; }
    button[data-baseweb="tab"][aria-selected="true"] { color: #1E293B !important; font-weight: 750 !important; }
    input, textarea { color: #1F2937 !important; }
    div[data-testid="stDataFrame"] { background: #FFFFFF; border: 1px solid #D9E0E8; border-radius: 10px; overflow: hidden; }
    hr { border-color: #D9E0E8; }
    [data-testid="stAlert"] { border-radius: 10px; }
    </style>
    """, unsafe_allow_html=True)
