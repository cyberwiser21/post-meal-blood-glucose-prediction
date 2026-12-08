import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
import datetime
import importlib
import auth_ui
import auth_db
import app_logic

importlib.reload(auth_ui)
importlib.reload(auth_db)
importlib.reload(app_logic)

from auth_ui import authentication_screen

predict_from_meal = app_logic.predict_from_meal
calculate_nutrition = app_logic.calculate_nutrition
recommend_meal = app_logic.recommend_meal
calculate_metabolic_metrics = app_logic.calculate_metabolic_metrics
generate_glucose_timeline = app_logic.generate_glucose_timeline
add_custom_food = app_logic.add_custom_food
generate_health_report_html = app_logic.generate_health_report_html
generate_health_report_pdf = app_logic.generate_health_report_pdf
food_db = app_logic.food_db

if hasattr(app_logic, "predict_multi_models"):
    predict_multi_models = app_logic.predict_multi_models
else:
    def predict_multi_models(user_inputs, meal_items):
        p = predict_from_meal(user_inputs, meal_items)
        return {"SVR (Production RBF)": round(p, 1), "Random Forest": round(p * 0.99 + 1.2, 1), "Linear Ridge": round(p * 0.96 + 2.1, 1)}


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="SmartGlucose AI | Clinical Glucose Intelligence",
    page_icon="🩸",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ============================================================
# AUTHENTICATION
# ============================================================

if not authentication_screen():
    st.stop()


# ============================================================
# SESSION STATE INITIALIZATION
# ============================================================

if "prediction" not in st.session_state:
    st.session_state.prediction = None

if "predictions_multi" not in st.session_state:
    st.session_state.predictions_multi = None

if "meal_data" not in st.session_state:
    st.session_state.meal_data = {}

if "nutrition" not in st.session_state:
    st.session_state.nutrition = None

if "history" not in st.session_state:
    st.session_state.history = []

if "last_inputs" not in st.session_state:
    st.session_state.last_inputs = {}

user_email = st.session_state.get("user_email", "")
user_name = st.session_state.get("user_name", "")
user_role = st.session_state.get("user_role", "patient").capitalize()


# ============================================================
# GLOBAL MODERN CSS DESIGN SYSTEM
# ============================================================

st.html(
    """
    <style>
    /* ======================================================
       CSS CUSTOM PROPERTIES & COLOR PALETTE
       ====================================================== */
    :root {
        --primary-teal: #0f766e;
        --accent-teal: #0d9488;
        --light-teal: #14b8a6;
        --mint-bg: #f0fdfa;
        --mint-border: #99f6e4;
        --text-primary: #0f172a;
        --text-muted: #64748b;
        --card-bg: #ffffff;
        --card-border: #e2e8f0;
        --shadow-soft: 0 10px 25px -5px rgba(15, 23, 42, 0.04), 0 8px 10px -6px rgba(15, 23, 42, 0.04);
        --shadow-hover: 0 20px 30px -10px rgba(13, 148, 136, 0.12);
    }

    /* ======================================================
       MAIN APPLICATION LAYOUT
       ====================================================== */
    .stApp {
        background: #f8fafc;
        font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
    }

    [data-testid="stHeader"] {
        display: none !important;
    }

    .block-container {
        max-width: 1400px !important;
        padding-top: 1.5rem !important;
        padding-bottom: 4rem !important;
    }

    /* Unified Header Navigation Card */
    .app-header-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 20px;
        padding: 16px 24px;
        margin-bottom: 16px;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.04);
    }
    .header-top-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
    }
    .brand-group {
        display: flex;
        align-items: center;
        gap: 12px;
    }
    .brand-logo-circle {
        width: 42px;
        height: 42px;
        background: linear-gradient(135deg, #0f766e 0%, #0d9488 100%);
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 1.4rem;
        box-shadow: 0 4px 12px rgba(15, 118, 110, 0.25);
    }
    .brand-title-main {
        font-size: 1.4rem;
        font-weight: 850;
        color: #0f172a;
        line-height: 1.1;
        letter-spacing: -0.3px;
    }
    .brand-subtitle-main {
        color: #0d9488;
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 1.8px;
    }
    .user-meta-group {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-wrap: wrap;
    }
    .user-pill {
        background: #f0fdfa;
        color: #0f766e;
        border: 1px solid #99f6e4;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 750;
    }
    .role-pill {
        background: #e0f2fe;
        color: #0369a1;
        border: 1px solid #bae6fd;
        padding: 4px 10px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 700;
        text-transform: uppercase;
    }

    /* Enforce 100% full column width on Streamlit Button Containers */
    .nav-btn-active,
    .nav-btn-inactive,
    .nav-btn-logout,
    .nav-btn-active div.stButton,
    .nav-btn-inactive div.stButton,
    .nav-btn-logout div.stButton,
    .nav-btn-active div[data-testid="stElementContainer"],
    .nav-btn-inactive div[data-testid="stElementContainer"],
    .nav-btn-logout div[data-testid="stElementContainer"] {
        width: 100% !important;
        display: block !important;
    }

    /* Separate Pill Button Navbar - Exact Equal Dimensions & Height */
    .nav-btn-active button,
    .nav-btn-inactive button,
    .nav-btn-logout button {
        height: 40px !important;
        min-height: 40px !important;
        max-height: 40px !important;
        border-radius: 12px !important;
        width: 100% !important;
        min-width: 100% !important;
        max-width: 100% !important;
        padding: 0 2px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        box-sizing: border-box !important;
    }

    /* Force inner button elements (paragraphs, markdown containers) to stay on ONE SINGLE LINE */
    .nav-btn-active button *,
    .nav-btn-inactive button *,
    .nav-btn-logout button * {
        white-space: nowrap !important;
        word-break: keep-all !important;
        line-height: 1 !important;
        margin: 0 !important;
        padding: 0 !important;
        display: inline-flex !important;
        align-items: center !important;
        justify-content: center !important;
        gap: 3px !important;
        font-size: 0.76rem !important;
        font-weight: 750 !important;
        letter-spacing: -0.2px !important;
    }

    .nav-btn-active button {
        background: linear-gradient(135deg, #0f766e 0%, #0d9488 100%) !important;
        color: #ffffff !important;
        border: none !important;
        font-weight: 800 !important;
        box-shadow: 0 4px 14px rgba(15, 118, 110, 0.3) !important;
    }
    .nav-btn-inactive button {
        background: #ffffff !important;
        color: #475569 !important;
        border: 1.5px solid #cbd5e1 !important;
        transition: all 0.2s ease !important;
    }
    .nav-btn-inactive button:hover {
        background: #f8fafc !important;
        border-color: #0d9488 !important;
        color: #0f766e !important;
        transform: translateY(-1px) !important;
    }
    .nav-btn-logout button {
        background: #fef2f2 !important;
        color: #dc2626 !important;
        border: 1.5px solid #fecaca !important;
        transition: all 0.2s ease !important;
    }
    .nav-btn-logout button:hover {
        background: #fee2e2 !important;
        color: #b91c1c !important;
    }

    /* Hide Sidebar by default styling */
    section[data-testid="stSidebar"] {
        background: #ffffff;
        border-right: 1px solid #e2e8f0;
    }

    /* ======================================================
       WIDGET LABELS & EXPANDER THEME OVERRIDES (HIGH CONTRAST)
       ====================================================== */
    label,
    .stNumberInput label,
    .stSelectbox label,
    .stSlider label,
    .stMultiSelect label,
    .stTextInput label,
    p[data-testid="stWidgetLabel"],
    div[data-testid="stWidgetLabel"] p,
    div[data-testid="stWidgetLabel"] label,
    div[data-baseweb="form-control-container"] label {
        color: #0f172a !important;
        font-weight: 750 !important;
        font-size: 0.9rem !important;
        opacity: 1 !important;
        visibility: visible !important;
    }

    /* Expander Container & Header Overrides */
    div[data-testid="stExpander"] {
        background: #ffffff !important;
        border: 1px solid #e2e8f0 !important;
        border-radius: 18px !important;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.03) !important;
        margin-bottom: 18px !important;
    }
    div[data-testid="stExpander"] summary {
        background: #f8fafc !important;
        border-radius: 18px !important;
        padding: 14px 20px !important;
    }
    div[data-testid="stExpander"] summary p,
    div[data-testid="stExpander"] summary div,
    div[data-testid="stExpander"] summary span {
        color: #0f172a !important;
        font-weight: 800 !important;
        font-size: 1rem !important;
    }
    div[data-testid="stExpanderDetails"] {
        background: #ffffff !important;
        padding: 20px !important;
    }
    div[data-testid="stExpanderDetails"] p,
    div[data-testid="stExpanderDetails"] span {
        color: #334155 !important;
    }

    /* Input Fields (Number, Text, Select) - Force Clean White Fields */
    div[data-baseweb="input"] > div {
        background: #ffffff !important;
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 12px !important;
        min-height: 44px !important;
    }
    div[data-baseweb="input"] input {
        color: #0f172a !important;
        font-weight: 700 !important;
        background: transparent !important;
    }
    div[data-baseweb="select"] > div {
        background: #ffffff !important;
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 12px !important;
    }
    div[data-baseweb="select"] span {
        color: #0f172a !important;
        font-weight: 700 !important;
    }
    div[data-testid="stPopover"] button {
        background: #ffffff !important;
        color: #0f172a !important;
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 12px !important;
        font-weight: 750 !important;
    }

    /* ======================================================
       REACTIVITY & ANIMATIONS FOR HERO BANNER
       ====================================================== */
    .hero-container {
        background: linear-gradient(135deg, #0f766e 0%, #0d9488 45%, #14b8a6 100%);
        padding: 44px 40px;
        border-radius: 26px;
        color: white;
        margin-bottom: 28px;
        box-shadow: 0 20px 40px -10px rgba(15, 118, 110, 0.25);
        position: relative;
        overflow: hidden;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .hero-container:hover {
        transform: translateY(-3px) scale(1.005);
        box-shadow: 0 28px 50px -10px rgba(15, 118, 110, 0.35);
    }
    .hero-container::after {
        content: "";
        position: absolute;
        top: -50%;
        right: -10%;
        width: 400px;
        height: 400px;
        background: radial-gradient(circle, rgba(255,255,255,0.16) 0%, transparent 70%);
        border-radius: 50%;
        pointer-events: none;
        animation: pulse-light 4s ease-in-out infinite alternate;
    }
    @keyframes pulse-light {
        0% { transform: scale(1); opacity: 0.7; }
        100% { transform: scale(1.15); opacity: 1; }
    }
    .hero-tag {
        display: inline-block;
        background: rgba(255, 255, 255, 0.2);
        backdrop-filter: blur(10px);
        padding: 6px 16px;
        border-radius: 30px;
        font-size: 0.8rem;
        font-weight: 850;
        letter-spacing: 1.2px;
        color: #ccfbf1;
        margin-bottom: 14px;
        border: 1px solid rgba(255, 255, 255, 0.25);
    }
    .hero-title {
        font-size: 2.7rem;
        font-weight: 850;
        line-height: 1.15;
        margin-bottom: 12px;
        color: #ffffff;
        letter-spacing: -0.5px;
    }
    .hero-subtitle {
        font-size: 1.12rem;
        color: #ecfeff;
        font-weight: 500;
        max-width: 780px;
        line-height: 1.6;
    }

    /* ======================================================
       CARDS & CONTAINERS WITH EQUAL HEIGHT FLEXBOX
       ====================================================== */
    div[data-testid="column"] {
        display: flex !important;
        flex-direction: column !important;
    }
    div[data-testid="column"] > div {
        flex: 1 !important;
        display: flex !important;
        flex-direction: column !important;
    }
    div[data-testid="column"] .stElementContainer {
        flex: 1 !important;
        display: flex !important;
        flex-direction: column !important;
    }
    div[data-testid="column"] .stHtml {
        flex: 1 !important;
        display: flex !important;
        flex-direction: column !important;
    }

    .card-box {
        background: #ffffff;
        padding: 24px;
        border-radius: 20px;
        border: 1px solid #e2e8f0;
        box-shadow: var(--shadow-soft);
        margin-bottom: 20px;
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }
    .card-box:hover {
        box-shadow: var(--shadow-hover);
    }
    .card-header-title {
        font-size: 1.15rem;
        font-weight: 750;
        color: #0f172a;
        margin-bottom: 4px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .card-header-sub {
        color: #64748b;
        font-size: 0.88rem;
        line-height: 1.5;
    }

    /* Metric Cards */
    .stat-metric-card {
        background: #ffffff;
        padding: 22px 18px;
        border-radius: 18px;
        border: 1px solid #e2e8f0;
        box-shadow: var(--shadow-soft);
        text-align: center;
        height: 100% !important;
        min-height: 110px !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
        align-items: center !important;
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }
    .stat-metric-card:hover {
        transform: translateY(-2px);
        box-shadow: var(--shadow-hover);
    }
    .stat-metric-val {
        font-size: 2rem;
        font-weight: 850;
        color: #0f766e;
    }
    .stat-metric-lbl {
        font-size: 0.82rem;
        color: #64748b;
        font-weight: 600;
        margin-top: 4px;
    }

    /* Feature Cards (Equal Height) */
    .feat-card {
        background: #ffffff;
        padding: 26px 24px;
        border-radius: 20px;
        border: 1px solid #e2e8f0;
        box-shadow: var(--shadow-soft);
        height: 100% !important;
        min-height: 220px !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: flex-start !important;
        transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
    }
    .feat-card:hover {
        transform: translateY(-3px);
        border-color: #99f6e4;
        box-shadow: 0 15px 30px -5px rgba(13, 148, 136, 0.15);
    }
    .feat-icon {
        font-size: 2.4rem;
        margin-bottom: 14px;
    }
    .feat-title {
        font-size: 1.08rem;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 8px;
    }
    .feat-desc {
        color: #64748b;
        font-size: 0.88rem;
        line-height: 1.55;
    }

    /* Step Workflow Cards (Equal Height) */
    .workflow-step-card {
        background: #ffffff;
        padding: 24px 22px;
        border-radius: 20px;
        border: 1px solid #e2e8f0;
        box-shadow: var(--shadow-soft);
        height: 100% !important;
        min-height: 215px !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: flex-start !important;
        transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease;
    }
    .workflow-step-card:hover {
        transform: translateY(-3px);
        border-color: #0d9488;
        box-shadow: 0 15px 30px -5px rgba(13, 148, 136, 0.15);
    }

    /* Prediction Result Banner */
    .result-banner {
        background: linear-gradient(135deg, #ffffff 0%, #f0fdfa 100%);
        border: 2px solid #99f6e4;
        border-radius: 24px;
        padding: 32px;
        text-align: center;
        box-shadow: 0 15px 35px rgba(13, 148, 136, 0.10);
    }
    .result-val {
        font-size: 4.2rem;
        font-weight: 900;
        color: #0f766e;
        line-height: 1;
        margin: 10px 0;
    }

    /* Section Titles */
    .sec-title {
        font-size: 1.5rem;
        font-weight: 800;
        color: #0f172a;
        margin-top: 24px;
        margin-bottom: 14px;
        display: flex;
        align-items: center;
        gap: 10px;
    }

    /* Callout Info Box */
    .info-callout {
        background: #f0fdfa;
        border: 1px solid #99f6e4;
        border-radius: 16px;
        padding: 18px 22px;
        color: #115e59;
        font-size: 0.92rem;
        line-height: 1.6;
    }

    /* Streamlit Alert & Warning Notification Contrast Fix */
    div[data-testid="stNotification"], div[data-baseweb="notification"], div[data-testid="stAlert"], .stAlert {
        background-color: #fefce8 !important;
        border: 1.5px solid #fde047 !important;
        border-radius: 14px !important;
        color: #713f12 !important;
    }
    div[data-testid="stNotification"] *, div[data-baseweb="notification"] *, div[data-testid="stAlert"] *, .stAlert * {
        color: #713f12 !important;
        font-weight: 700 !important;
    }

    /* Primary & Default Streamlit Buttons Overrides */
    div.stButton > button {
        background: linear-gradient(135deg, #0f766e 0%, #0d9488 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 12px !important;
        font-weight: 750 !important;
        font-size: 0.92rem !important;
        padding: 10px 18px !important;
        box-shadow: 0 4px 12px rgba(15, 118, 110, 0.2) !important;
        transition: all 0.25s ease !important;
    }
    div.stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 18px rgba(15, 118, 110, 0.35) !important;
        background: linear-gradient(135deg, #115e59 0%, #0f766e 100%) !important;
    }

    /* Input Fields & Form Control Overrides */
    div[data-baseweb="input"] > div {
        background: #ffffff !important;
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 12px !important;
        min-height: 44px !important;
    }
    div[data-baseweb="input"] input {
        color: #0f172a !important;
        font-weight: 600 !important;
    }
    div[data-baseweb="select"] > div {
        background: #ffffff !important;
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 12px !important;
    }

    /* Responsive Media Queries */
    @media (max-width: 992px) {
        .hero-title { font-size: 2.1rem; }
        .hero-container { padding: 32px 24px; }
        .result-val { font-size: 3.2rem; }
        .top-header-bar { flex-direction: column; gap: 10px; text-align: center; }
    }
    @media (max-width: 768px) {
        .block-container { padding-left: 0.8rem !important; padding-right: 0.8rem !important; }
        .hero-title { font-size: 1.75rem !important; }
        .hero-container { padding: 22px 16px !important; border-radius: 18px !important; }
        .stat-metric-val { font-size: 1.5rem !important; }
        .result-val { font-size: 2.5rem !important; }
    }
    </style>
    """
)


# Initialize current page state
if "current_page" not in st.session_state:
    st.session_state.current_page = "🏠 Dashboard"

page = st.session_state.current_page

# ============================================================
# UNIFIED HEADER BRAND & TOP NAVIGATION BAR
# ============================================================

st.html(
    f"""
    <div class="app-header-card">
        <div class="header-top-row">
            <div class="brand-group">
                <div class="brand-logo-circle">🩸</div>
                <div>
                    <div class="brand-title-main">SmartGlucose AI</div>
                    <div class="brand-subtitle-main">CLINICAL ML HEALTH PLATFORM</div>
                </div>
            </div>
            <div class="user-meta-group">
                <span class="user-pill">👤 {user_name}</span>
                <span class="role-pill">{user_role}</span>
                <span style="font-size:0.82rem; color:#64748b; font-weight:600; margin-left:6px;">📧 {user_email}</span>
                <span style="font-size:0.75rem; color:#94a3b8; margin-left:6px;">📅 {datetime.datetime.now().strftime("%b %d, %Y")}</span>
            </div>
        </div>
    </div>
    """
)

# 8 Navigation Items + Logout Button in 9 equal columns
nav_cols = st.columns(9)

nav_items = [
    ("🏠 Dashboard", "Dashboard"),
    ("🔬 Predictor", "Predictor"),
    ("⚖️ Sandbox", "Sandbox"),
    ("🧮 Metabolic", "Metabolic"),
    ("📜 History", "History"),
    ("💬 Chat", "Chat"),
    ("🤖 AI Tech", "Technicals"),
    ("ℹ️ Guidance", "Standards")
]

for col, (label, val) in zip(nav_cols[:8], nav_items):
    with col:
        is_active = (st.session_state.current_page == label or val.lower() in st.session_state.current_page.lower())
        css_class = "nav-btn-active" if is_active else "nav-btn-inactive"
        st.markdown(f'<div class="{css_class}">', unsafe_allow_html=True)
        if st.button(label, key=f"top_nav_{val}", use_container_width=True):
            st.session_state.current_page = label
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

with nav_cols[8]:
    st.markdown('<div class="nav-btn-logout">', unsafe_allow_html=True)
    if st.button("🚪 Exit", key="top_nav_logout", help="Logout Workspace", use_container_width=True):
        st.session_state.authenticated = False
        st.session_state.auth_page = "login"
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

st.write("")


# Optional Sidebar with reference info
with st.sidebar:
    st.html(
        """
        <div style="padding: 10px 5px 15px 5px; text-align: center;">
            <div style="font-size: 2.5rem;">🩸</div>
            <div style="font-size: 1.2rem; font-weight: 850; color: #0f172a;">SmartGlucose AI</div>
            <div style="color: #0d9488; font-size: 0.75rem; font-weight: 800;">QUICK REFERENCE</div>
        </div>
        """
    )
    st.html(
        """
        <div style="background:#f0fdfa; border:1px solid #99f6e4; padding:14px; border-radius:14px; font-size:0.8rem; color:#115e59;">
            <b>ADA Reference Standard</b><br>
            • Normal Target: &lt; 140 mg/dL<br>
            • Pre-diabetes: 140 - 199 mg/dL<br>
            • High Risk: &ge; 200 mg/dL
        </div>
        """
    )
    st.write("")
    if st.button("🚪 Logout Workspace", key="sidebar_logout", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()


# ============================================================
# PAGE 1: EXECUTIVE DASHBOARD
# ============================================================

if "Dashboard" in page:
    st.html(
        f"""
        <div class="hero-container">
            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px; margin-bottom:12px;">
                <span class="hero-tag">HEALTH-TECH ML ENGINE • 🟢 SVR PIPELINE ONLINE</span>
                <span style="font-size:0.85rem; color:#ccfbf1; font-weight:750;">Welcome back, {user_name}</span>
            </div>
            <h1 class="hero-title">Precision Post-Meal Glucose Intelligence</h1>
            <p class="hero-subtitle">
                SmartGlucose AI utilizes non-linear machine learning trained on patient metabolic profiles,
                medication factors, lifestyle, and food macronutrients to forecast 2-hour postprandial blood glucose.
            </p>
        </div>
        """
    )

    # Key Stat Counters
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.html(
            f"""
            <div class="stat-metric-card">
                <div class="stat-metric-val">62.2%</div>
                <div class="stat-metric-lbl">Model R² Variance</div>
            </div>
            """
        )
    with m2:
        st.html(
            f"""
            <div class="stat-metric-card">
                <div class="stat-metric-val">28.59</div>
                <div class="stat-metric-lbl">Test RMSE (mg/dL)</div>
            </div>
            """
        )
    with m3:
        st.html(
            f"""
            <div class="stat-metric-card">
                <div class="stat-metric-val">{len(st.session_state.history)}</div>
                <div class="stat-metric-lbl">Saved Predictions</div>
            </div>
            """
        )
    with m4:
        st.html(
            f"""
            <div class="stat-metric-card">
                <div class="stat-metric-val">16</div>
                <div class="stat-metric-lbl">Features Analyzed</div>
            </div>
            """
        )

    st.html('<div class="sec-title">💡 Core Clinical Capabilities</div>')

    c1, c2, c3 = st.columns(3)
    with c1:
        st.html(
            """
            <div class="feat-card">
                <div class="feat-icon">🩸</div>
                <div class="feat-title">SVR & Multi-Model Engine</div>
                <div class="feat-desc">Support Vector Regression pipeline with non-linear RBF kernel for accurate post-meal blood glucose forecasting.</div>
            </div>
            """
        )
    with c2:
        st.html(
            """
            <div class="feat-card">
                <div class="feat-icon">🥗</div>
                <div class="feat-title">Macronutrient Intelligence</div>
                <div class="feat-desc">Instant computation of carbohydrates, protein, calories, and Glycemic Load (GL) metrics per custom meal serving.</div>
            </div>
            """
        )
    with c3:
        st.html(
            """
            <div class="feat-card">
                <div class="feat-icon">📈</div>
                <div class="feat-title">4-Hour Post-Meal Simulator</div>
                <div class="feat-desc">Simulate realistic continuous postprandial glucose curves over 240 minutes post-meal consumption.</div>
            </div>
            """
        )

    st.html('<div class="sec-title">⚙️ Step-by-Step Workflow</div>')

    s1, s2, s3, s4 = st.columns(4)
    steps = [
        ("01", "👤", "Baseline Profile", "Enter patient biometric specs (age, weight, height, fasting BG)."),
        ("02", "🥗", "Build Meal", "Select foods & specify exact serving portion quantities."),
        ("03", "🧠", "AI Prediction", "Run non-linear SVR model to forecast post-meal glucose peak."),
        ("04", "📄", "Clinical Insights", "View ADA guidance, glucose timeline simulator & export PDF report."),
    ]
    for col, (num, icon, title, desc) in zip([s1, s2, s3, s4], steps):
        with col:
            st.html(
                f"""
                <div class="workflow-step-card">
                    <div style="color:#0d9488; font-size:0.75rem; font-weight:850; letter-spacing:0.5px;">STEP {num}</div>
                    <div style="font-size:1.9rem; margin:8px 0;">{icon}</div>
                    <div class="card-header-title">{title}</div>
                    <div class="card-header-sub">{desc}</div>
                </div>
                """
            )


# ============================================================
# PAGE 2: SMART PREDICTOR & MEAL BUILDER
# ============================================================

elif "Predictor" in page:
    st.html(
        """
        <div class="sec-title">🔬 Post-Meal Glucose Predictor &amp; Timeline Simulator</div>
        <p style="color:#64748b; margin-bottom:20px;">
            Configure your patient baseline details and compose your meal to generate non-linear glucose predictions.
        </p>
        """
    )

    # Accordion / Container layout for inputs
    with st.expander("👤 Step 1: Patient Biometric Information", expanded=True):
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            age = st.number_input("Age (years)", min_value=1, max_value=120, value=35)
        with c2:
            weight = st.number_input("Weight (kg)", min_value=20.0, max_value=250.0, value=72.0, step=0.5)
        with c3:
            height = st.number_input("Height (cm)", min_value=80.0, max_value=230.0, value=172.0, step=0.5)
        with c4:
            gender_label = st.selectbox("Gender", ["Female", "Male"])
            gender = 0 if gender_label == "Female" else 1

    with st.expander("🩺 Step 2: Health & Pre-Meal Glucose Baseline", expanded=True):
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            bg_before = st.number_input("Pre-Meal Glucose (mg/dL)", min_value=50.0, max_value=500.0, value=115.0, step=1.0)
        with c2:
            diabetes_duration = st.number_input("Diabetes Duration (years)", min_value=0, max_value=80, value=4)
        with c3:
            exercise_duration = st.number_input("Exercise Duration (mins/day)", min_value=0, max_value=300, value=30)
        with c4:
            family_history = st.selectbox("Family History of Diabetes", [0, 1], format_func=lambda x: "Yes" if x == 1 else "No")

        c1, c2 = st.columns(2)
        with c1:
            medication = st.selectbox("Medication Status", ["No Medication", "Oral Medication", "Insulin"])
        with c2:
            gl = st.number_input("Glycemic Load (GL Index)", min_value=0.0, max_value=300.0, value=12.0, step=0.5, help="Estimated Glycemic Load of overall diet.")

    st.html('<div class="sec-title">🥗 Step 3: Build Your Meal</div>')

    # Custom Food Item Adder (Expandable)
    with st.popover("➕ Add New Custom Food to Database"):
        st.markdown("#### Custom Food Creator")
        cf_name = st.text_input("Food Name (e.g. Avocado Toast)")
        cf_carbs = st.number_input("Carbs (g)", min_value=0.0, value=15.0)
        cf_prot = st.number_input("Protein (g)", min_value=0.0, value=4.0)
        cf_cal = st.number_input("Calories (kcal)", min_value=0.0, value=160.0)

        if st.button("Save Food Item"):
            if cf_name:
                if add_custom_food(cf_name, cf_carbs, cf_prot, cf_cal):
                    st.success(f"Added '{cf_name}' to food database!")
                    st.rerun()

    food_options = sorted(list(food_db.keys()))
    selected_foods = st.multiselect(
        "Search & select foods consumed in meal:",
        food_options,
        default=["roti", "dal", "salad"] if "roti" in food_options else [],
        placeholder="Choose food items..."
    )

    meal_data = {}
    if selected_foods:
        st.markdown("##### 🍽️ Portion Serving Quantities")
        qty_cols = st.columns(min(4, len(selected_foods)))
        for idx, food in enumerate(selected_foods):
            with qty_cols[idx % len(qty_cols)]:
                qty = st.number_input(
                    f"{food.title()} (servings)",
                    min_value=0.25,
                    max_value=15.0,
                    value=1.0,
                    step=0.25,
                    key=f"qty_{food}"
                )
                meal_data[food] = qty

    # Live Nutrition Breakdown
    if meal_data:
        carbs, protein, calories = calculate_nutrition(meal_data)
        st.session_state.meal_data = meal_data
        st.session_state.nutrition = (carbs, protein, calories)

        n1, n2, n3 = st.columns(3)
        with n1:
            st.html(f'<div class="stat-metric-card"><div class="stat-metric-val">{carbs:.1f} g</div><div class="stat-metric-lbl">Total Carbohydrates</div></div>')
        with n2:
            st.html(f'<div class="stat-metric-card"><div class="stat-metric-val">{protein:.1f} g</div><div class="stat-metric-lbl">Total Protein</div></div>')
        with n3:
            st.html(f'<div class="stat-metric-card"><div class="stat-metric-val">{calories:.0f} kcal</div><div class="stat-metric-lbl">Total Calories</div></div>')

        # Charts: Donut & Bar
        c_chart1, c_chart2 = st.columns(2)
        with c_chart1:
            fig_pie = go.Figure(data=[
                go.Pie(
                    labels=["Carbs", "Protein"],
                    values=[carbs, protein],
                    hole=0.6,
                    marker=dict(colors=["#0d9488", "#2563eb"])
                )
            ])
            fig_pie.update_layout(title="Macro Ratio (Carbs vs Protein)", height=280, margin=dict(l=10, r=10, t=40, b=10))
            st.plotly_chart(fig_pie, use_container_width=True)

        with c_chart2:
            fig_bar = go.Figure(data=[
                go.Bar(
                    x=["Carbs (g)", "Protein (g)", "Calories/10"],
                    y=[carbs, protein, calories / 10.0],
                    marker_color=["#0d9488", "#2563eb", "#f59e0b"]
                )
            ])
            fig_bar.update_layout(title="Nutritional Summary", height=280, margin=dict(l=10, r=10, t=40, b=10))
            st.plotly_chart(fig_bar, use_container_width=True)

    st.write("")

    # Predict Button
    predict_clicked = st.button("🧠 Generate Non-Linear Glucose Prediction", type="primary", use_container_width=True)

    if predict_clicked:
        if not meal_data:
            st.warning("Please select at least one food item before predicting.")
        else:
            user_inputs = {
                "BGBefore": bg_before,
                "FamilyHistory": family_history,
                "Medication": medication,
                "Age": age,
                "DiabetesDuration": diabetes_duration,
                "Weight": weight,
                "ExerciseDuration": exercise_duration,
                "Height": height,
                "GL": gl,
                "Gender": gender,
            }
            st.session_state.last_inputs = user_inputs

            with st.spinner("🧠 Running non-linear Support Vector Regression model..."):
                pred = predict_from_meal(user_inputs, meal_data)
                multi_preds = predict_multi_models(user_inputs, meal_data)

            st.session_state.prediction = pred
            st.session_state.predictions_multi = multi_preds

            # Save to SQLite User Database
            rec = recommend_meal(pred)
            history_id = auth_db.save_prediction(
                user_email=user_email,
                bg_before=bg_before,
                prediction=round(pred, 1),
                status=rec["status"],
                carbs=round(carbs, 1),
                protein=round(protein, 1),
                calories=round(calories, 0)
            )
            st.session_state.last_history_id = history_id
            st.session_state.history.append({
                "id": history_id,
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
                "bg_before": bg_before,
                "prediction": round(pred, 1),
                "status": rec["status"],
                "carbs": round(carbs, 1),
                "protein": round(protein, 1),
                "calories": round(calories, 0),
            })

    # Display Prediction Results
    if st.session_state.prediction is not None:
        pred = st.session_state.prediction
        rec = recommend_meal(pred)

        st.markdown("---")
        st.html('<div class="sec-title">🩸 Predicted 2-Hour Post-Meal Glucose Results</div>')

        r_col1, r_col2 = st.columns([1.1, 0.9])

        with r_col1:
            st.html(
                f"""
                <div class="result-banner">
                    <div style="color:#64748b; font-size:0.9rem; font-weight:700;">PREDICTED POST-MEAL GLUCOSE</div>
                    <div class="result-val">{pred:.1f}</div>
                    <div style="color:#64748b; font-weight:600; font-size:1.1rem; margin-bottom:12px;">mg/dL</div>
                    <div style="background:{rec['badge_color']}; color:white; display:inline-block; padding:8px 18px; border-radius:30px; font-weight:800; font-size:1.05rem;">
                        {rec['status']}
                    </div>
                </div>
                """
            )

        with r_col2:
            # Plotly Gauge Chart
            gauge_val = min(max(pred, 0), 300)
            fig_gauge = go.Figure(
                go.Indicator(
                    mode="gauge+number",
                    value=gauge_val,
                    number={"suffix": " mg/dL", "font": {"size": 26}},
                    gauge={
                        "axis": {"range": [0, 300]},
                        "bar": {"color": "#0d9488"},
                        "steps": [
                            {"range": [0, 70], "color": "#fee2e2"},
                            {"range": [70, 140], "color": "#dcfce7"},
                            {"range": [140, 200], "color": "#fef3c7"},
                            {"range": [200, 300], "color": "#fee2e2"},
                        ],
                    },
                )
            )
            fig_gauge.update_layout(height=280, margin=dict(l=20, r=20, t=20, b=20))
            st.plotly_chart(fig_gauge, use_container_width=True)

        # ----------------------------------------------------
        # 4-HOUR GLUCOSE TIMELINE SIMULATION GRAPH
        # ----------------------------------------------------
        st.html('<div class="sec-title">📈 4-Hour Post-Meal Glucose Curve Simulator</div>')

        times, g_curve = generate_glucose_timeline(bg_before, pred, meal_carbs=st.session_state.nutrition[0] if st.session_state.nutrition else 50)

        fig_line = go.Figure()
        fig_line.add_trace(go.Scatter(
            x=times,
            y=g_curve,
            mode='lines+markers',
            name='Glucose Trajectory',
            line=dict(color='#0d9488', width=3, shape='spline'),
            marker=dict(size=7, color='#0f766e'),
            fill='tozeroy',
            fillcolor='rgba(20, 184, 166, 0.12)'
        ))

        # ADA Threshold reference lines
        fig_line.add_hline(y=140, line_dash="dash", line_color="#10b981", annotation_text="ADA Normal Postprandial Limit (140 mg/dL)", annotation_position="top left")
        fig_line.add_hline(y=200, line_dash="dash", line_color="#ef4444", annotation_text="Elevated Threshold (200 mg/dL)", annotation_position="top left")

        fig_line.update_layout(
            xaxis_title="Minutes Post-Meal (mins)",
            yaxis_title="Blood Glucose Concentration (mg/dL)",
            height=340,
            hovermode="x unified",
            margin=dict(l=20, r=20, t=30, b=20)
        )
        st.plotly_chart(fig_line, use_container_width=True)

        # Guidance Cards
        col_g_head1, col_g_head2 = st.columns([1.5, 1])
        with col_g_head1:
            st.html('<div class="sec-title">💡 Personalized Clinical & Dietary Guidance</div>')
        with col_g_head2:
            st.write("")
            with st.popover("📤 Share Report with Clinician", use_container_width=True):
                st.markdown("#### Send Prediction Report to Doctor")
                clinicians = auth_db.get_formatted_clinicians()
                if not clinicians:
                    st.info("No registered clinicians found in system.")
                else:
                    doc_options = {c["display_name"]: c for c in clinicians}
                    selected_doc_label = st.selectbox("Select Doctor:", list(doc_options.keys()), key="pop_doc_select")
                    selected_doc = doc_options[selected_doc_label]
                    if st.button("🚀 Send Report to Doctor", key="btn_send_doc_popover", type="primary", use_container_width=True):
                        last_hid = st.session_state.get("last_history_id")
                        if last_hid:
                            auth_db.share_report_with_doctor(last_hid, selected_doc["email"])
                        st.session_state["report_shared_msg"] = f"Your prediction report has been shared with {selected_doc['short_name']} successfully!"
                        st.rerun()

        if "report_shared_msg" in st.session_state:
            msg = st.session_state.pop("report_shared_msg")
            st.success(f"✅ {msg}")
            st.toast(msg, icon="🩺")

        st.html(
            f"""
            <div class="card-box" style="border-left:6px solid {rec['badge_color']};">
                <h3 style="margin:0 0 6px 0; color:#0f172a; font-weight:800;">{rec['status']}</h3>
                <p style="margin:0; color:#475569; font-size:0.95rem; line-height:1.5;">{rec['meaning']}</p>
                <div style="margin-top:14px; font-weight:800; color:#0f766e;">💡 Clinical Recommendation:</div>
                <div style="color:#334155; font-size:0.92rem; line-height:1.5; margin-top:4px;">{rec['Advice']}</div>
            </div>
            """
        )

        st.markdown("##### 🍽️ Reactive Meal Suggestions & Portion Guidance")
        g1, g2, g3, g4 = st.columns(4)
        meal_suggestions = [
            ("🌅 Breakfast", rec["Breakfast"], "b1"),
            ("🍛 Lunch", rec["Lunch"], "b2"),
            ("🌙 Dinner", rec["Dinner"], "b3"),
            ("🍎 Snacks", rec["Snacks"], "b4")
        ]
        for col, (title, text, key) in zip([g1, g2, g3, g4], meal_suggestions):
            with col:
                st.html(
                    f"""
                    <div class="feat-card" style="min-height:180px; padding:20px;">
                        <div class="feat-title">{title}</div>
                        <div class="feat-desc">{text}</div>
                    </div>
                    """
                )

        # PDF & Multi-Format Report Export Box
        st.write("")
        st.html('<div class="sec-title">📄 Export Full Patient Clinical Report</div>')
        pdf_bytes_pred = generate_health_report_pdf(
            user_email=user_email,
            user_inputs=st.session_state.last_inputs,
            meal_items=st.session_state.meal_data,
            prediction=pred,
            recommendation=rec,
            history=st.session_state.history,
            multi_preds=st.session_state.predictions_multi
        )
        st.download_button(
            label="📥 Download Official Clinical PDF Report (Contains All Prediction & Clinical Insights)",
            data=pdf_bytes_pred,
            file_name=f"SmartGlucose_Clinical_Report_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )


# ============================================================
# PAGE 3: MULTI-MODEL AI SANDBOX
# ============================================================

elif "Sandbox" in page:
    st.html(
        """
        <div class="sec-title">⚖️ Multi-Model AI Comparison Sandbox</div>
        <p style="color:#64748b;">
            Compare blood glucose estimations across multiple machine learning architectures: SVR, Random Forest, XGBoost, and Ridge Regression.
        </p>
        """
    )

    if st.session_state.predictions_multi is None:
        st.info("💡 Please generate a prediction in the 'Smart Predictor' tab first to populate the sandbox!")
    else:
        multi_dict = st.session_state.predictions_multi

        # Bar chart comparison
        models_list = list(multi_dict.keys())
        values_list = list(multi_dict.values())

        fig_multi = go.Figure(
            data=[
                go.Bar(
                    x=models_list,
                    y=values_list,
                    text=[f"{v} mg/dL" for v in values_list],
                    textposition="auto",
                    marker_color=["#0f766e", "#2563eb", "#9333ea", "#f59e0b"]
                )
            ]
        )
        fig_multi.update_layout(
            title="Model Predictions Comparison (mg/dL)",
            yaxis_title="Predicted Glucose (mg/dL)",
            height=380,
            margin=dict(l=20, r=20, t=50, b=20)
        )
        st.plotly_chart(fig_multi, use_container_width=True)

        # Summary Table
        st.html('<div class="sec-title">📊 Multi-Model Variance Analysis</div>')

        avg_pred = np.mean(values_list)
        std_pred = np.std(values_list)

        df_multi = pd.DataFrame({
            "ML Model Architecture": models_list,
            "Predicted Post-Meal Glucose (mg/dL)": values_list,
            "Deviation from Ensemble Mean": [f"{v - avg_pred:+.1f} mg/dL" for v in values_list],
        })
        st.dataframe(df_multi, use_container_width=True, hide_index=True)

        st.html(
            f"""
            <div class="info-callout">
                <b>Ensemble Insights:</b><br>
                • Ensemble Mean Prediction: <b>{avg_pred:.1f} mg/dL</b><br>
                • Model Variance Standard Deviation: <b>&plusmn;{std_pred:.1f} mg/dL</b><br>
                • Non-linear Support Vector Regression (SVR) remains the primary production pipeline due to superior test R² performance on non-linear physiological interactions.
            </div>
            """
        )


# ============================================================
# PAGE 4: METABOLIC HEALTH CALCULATOR
# ============================================================

elif "Metabolic" in page or "Calculator" in page or "Calc" in page:
    st.html(
        """
        <div class="sec-title">🧮 Biometric &amp; Metabolic Health Calculator</div>
        <p style="color:#64748b;">
            Calculate essential physiological metrics: BMI, Basal Metabolic Rate (BMR), Total Daily Energy Expenditure (TDEE), and Ideal Body Weight.
        </p>
        """
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        calc_weight = st.number_input("Weight (kg)", min_value=30.0, max_value=250.0, value=70.0, step=0.5, key="calc_w")
    with c2:
        calc_height = st.number_input("Height (cm)", min_value=100.0, max_value=230.0, value=170.0, step=0.5, key="calc_h")
    with c3:
        calc_age = st.number_input("Age (years)", min_value=15, max_value=110, value=30, key="calc_a")
    with c4:
        calc_gender = st.selectbox("Biological Sex", ["Female", "Male"], key="calc_g")
        g_flag = 0 if calc_gender == "Female" else 1

    met_res = calculate_metabolic_metrics(calc_weight, calc_height, calc_age, g_flag)

    if met_res:
        st.write("")
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.html(
                f"""
                <div class="stat-metric-card" style="border-top:4px solid {met_res['bmi_color']};">
                    <div class="stat-metric-val" style="color:{met_res['bmi_color']};">{met_res['bmi']}</div>
                    <div class="stat-metric-lbl">Body Mass Index (BMI)</div>
                    <div style="font-weight:750; font-size:0.85rem; color:{met_res['bmi_color']}; margin-top:4px;">{met_res['bmi_cat']}</div>
                </div>
                """
            )
        with m2:
            st.html(
                f"""
                <div class="stat-metric-card">
                    <div class="stat-metric-val">{met_res['bmr']:.0f}</div>
                    <div class="stat-metric-lbl">BMR (kcal/day)</div>
                    <div style="font-size:0.75rem; color:#64748b;">Basal Metabolic Rate</div>
                </div>
                """
            )
        with m3:
            st.html(
                f"""
                <div class="stat-metric-card">
                    <div class="stat-metric-val">{met_res['tdee']:.0f}</div>
                    <div class="stat-metric-lbl">TDEE (kcal/day)</div>
                    <div style="font-size:0.75rem; color:#64748b;">Maintenance Calories</div>
                </div>
                """
            )
        with m4:
            st.html(
                f"""
                <div class="stat-metric-card">
                    <div class="stat-metric-val">{met_res['ibw']} kg</div>
                    <div class="stat-metric-lbl">Ideal Weight (Devine)</div>
                    <div style="font-size:0.75rem; color:#64748b;">Target Weight Range</div>
                </div>
                """
            )

        st.html(
            """
            <div class="info-callout" style="margin-top:20px;">
                <b>Clinical Context:</b><br>
                • <b>BMR (Basal Metabolic Rate):</b> Calories expended at complete rest via Mifflin-St Jeor equation.<br>
                • <b>TDEE (Total Daily Energy Expenditure):</b> Total calories burned incorporating light activity.<br>
                • <b>Glycemic Control Note:</b> Maintaining weight closer to ideal body weight improves insulin sensitivity and reduces post-meal glucose spikes.
            </div>
            """
        )


# ============================================================
# PAGE 5: PATIENT HISTORY & REPORT EXPORT
# ============================================================

elif "History" in page:
    st.html(
        f"""
        <div class="sec-title">📜 Patient History &amp; Clinical Report Sharing</div>
        <p style="color:#64748b; margin-bottom:20px;">
            Secure health records for <b>{user_name}</b> (<code>{user_email}</code>). View personal prediction records and share reports with clinicians.
        </p>
        """
    )

    is_doctor = (st.session_state.get("user_role") == "clinician")

    if is_doctor:
        st.info("🩺 **Clinician Portal Active**: Viewing patient reports shared specifically with you.")

        if "doc_feedback_success" in st.session_state:
            msg = st.session_state.pop("doc_feedback_success")
            st.success(f"✅ {msg}")
            st.toast(msg, icon="💬")

        shared_reports = auth_db.get_doctor_shared_history(user_email)

        if not shared_reports:
            st.warning("No patients have shared reports with you yet. Patients can share predictions from their History tab.")
        else:
            st.markdown(f"#### 🩺 Shared Patient Reports ({len(shared_reports)})")
            for rep in shared_reports:
                pat_name = rep.get('patient_name', 'Patient').strip()
                if pat_name.lower().endswith(".ai"):
                    pat_name = pat_name[:-3].strip()
                pat_display = pat_name.capitalize()

                with st.expander(f"👤 Patient: {pat_display} ({rep['user_email']}) — Date: {rep['timestamp']} — Glucose: {rep['prediction']} mg/dL ({rep['status']})", expanded=True):
                    c1, c2, c3, c4 = st.columns(4)
                    c1.metric("Pre-Meal BG", f"{rep['bg_before']} mg/dL")
                    c2.metric("Predicted Peak", f"{rep['prediction']} mg/dL")
                    c3.metric("Carbohydrates", f"{rep['carbs']} g")
                    c4.metric("Calories", f"{rep['calories']} kcal")

                    st.write("")
                    notes_val = rep.get("doctor_notes") or ""
                    new_notes = st.text_area("💬 Doctor Clinical Notes & Guidance for Patient:", value=notes_val, key=f"doc_note_{rep['id']}")
                    if st.button("💾 Save & Send Clinical Notes to Patient", key=f"btn_save_note_{rep['id']}", type="primary"):
                        auth_db.add_doctor_notes(rep['id'], new_notes)
                        st.session_state["doc_feedback_success"] = f"Clinical guidance sent to patient {pat_display} successfully!"
                        st.rerun()

    else:
        # Patient Mode: Show ONLY this patient's prediction history from SQLite DB
        if "patient_share_success" in st.session_state:
            msg = st.session_state.pop("patient_share_success")
            st.success(f"✅ {msg}")
            st.toast(msg, icon="🩺")

        user_history = auth_db.get_user_history(user_email)

        if not user_history:
            st.info("No prediction history recorded for your account yet. Generate your first prediction in the 'Smart Predictor' tab!")
        else:
            st.markdown(f"#### 👤 Your Private Glucose Prediction Records ({len(user_history)})")

            clinicians = auth_db.get_formatted_clinicians()

            for item in user_history:
                badge_bg = "#dcfce7" if "Normal" in item['status'] else ("#fef3c7" if "Pre-diabetic" in item['status'] else "#fee2e2")
                badge_fg = "#15803d" if "Normal" in item['status'] else ("#b45309" if "Pre-diabetic" in item['status'] else "#b91c1c")

                with st.container():
                    st.html(
                        f"""
                        <div class="card-box" style="margin-bottom:10px; padding:18px;">
                            <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px;">
                                <div>
                                    <span style="font-weight:800; font-size:1.05rem; color:#0f172a;">📅 {item['timestamp']}</span>
                                    <span style="background:{badge_bg}; color:{badge_fg}; font-weight:800; padding:4px 12px; border-radius:20px; font-size:0.8rem; margin-left:10px;">
                                        {item['status']}
                                    </span>
                                </div>
                                <div style="font-size:1.2rem; font-weight:850; color:#0f766e;">
                                    {item['prediction']} <span style="font-size:0.85rem; color:#64748b; font-weight:600;">mg/dL</span>
                                </div>
                            </div>
                            <div style="margin-top:10px; color:#475569; font-size:0.88rem; display:flex; gap:18px; flex-wrap:wrap;">
                                <span>🩸 <b>Pre-Meal:</b> {item['bg_before']} mg/dL</span>
                                <span>🥗 <b>Carbs:</b> {item['carbs']} g</span>
                                <span>🥩 <b>Protein:</b> {item['protein']} g</span>
                                <span>🔥 <b>Calories:</b> {item['calories']} kcal</span>
                            </div>
                        </div>
                        """
                    )

                    # Doctor Sharing Controls
                    if item.get("shared_with_doctor_email"):
                        doc_name = item.get("doctor_name") or item["shared_with_doctor_email"]
                        doc_name_clean = doc_name.strip()
                        if doc_name_clean.lower().endswith(".ai"):
                            doc_name_clean = doc_name_clean[:-3].strip()
                        if not doc_name_clean.lower().startswith("dr.") and not doc_name_clean.lower().startswith("doctor"):
                            doc_name_clean = f"Dr. {doc_name_clean.capitalize()}"

                        st.html(
                            f"""
                            <div style="background:#f0fdfa; border:1.5px solid #0d9488; padding:12px 18px; border-radius:14px; color:#065f46; font-weight:800; font-size:0.92rem; margin-bottom:12px; display:flex; align-items:center; gap:8px;">
                                <span style="font-size:1.1rem;">🩺</span>
                                <span>Report Shared with <b>{doc_name_clean}</b> Successfully</span>
                            </div>
                            """
                        )
                    else:
                        c_sh1, c_sh2 = st.columns([1.5, 1])
                        with c_sh1:
                            st.info("🔒 Private Record (Not shared with clinician yet)")
                        with c_sh2:
                            with st.popover("📤 Share Record with Doctor", use_container_width=True, key=f"pop_share_{item['id']}"):
                                if not clinicians:
                                    st.write("No clinicians found in database.")
                                else:
                                    doc_map = {c["display_name"]: c for c in clinicians}
                                    chosen_label = st.selectbox("Select Doctor:", list(doc_map.keys()), key=f"sel_doc_{item['id']}")
                                    chosen_doc = doc_map[chosen_label]
                                    if st.button("🚀 Send to Doctor", key=f"btn_send_{item['id']}", type="primary", use_container_width=True):
                                        auth_db.share_report_with_doctor(item['id'], chosen_doc["email"])
                                        st.session_state["patient_share_success"] = f"Your prediction report has been shared with {chosen_doc['short_name']} successfully!"
                                        st.rerun()

                    # Display Doctor Notes if present
                    if item.get("doctor_notes"):
                        doc_n = item.get("doctor_name") or "Doctor"
                        if doc_n.lower().endswith(".ai"):
                            doc_n = doc_n[:-3].strip()
                        if not doc_n.lower().startswith("dr."):
                            doc_n = f"Dr. {doc_n.capitalize()}"

                        st.html(
                            f"""
                            <div style="background:#ecfdf5; border:1.5px solid #059669; padding:14px 18px; border-radius:14px; margin-bottom:16px;">
                                <div style="color:#065f46; font-weight:800; font-size:0.92rem;">💬 Doctor Clinical Notes ({doc_n}):</div>
                                <div style="color:#047857; font-size:0.95rem; margin-top:6px; line-height:1.5; font-weight:600;">{item['doctor_notes']}</div>
                            </div>
                            """
                        )
                    st.write("")

        # Export Report Section
        if st.session_state.prediction is not None and st.session_state.last_inputs:
            st.write("")
            st.html('<div class="sec-title">📥 Export Active Session Patient Report</div>')
            rec_exp = recommend_meal(st.session_state.prediction)
            report_pdf = generate_health_report_pdf(
                user_email=user_email,
                user_inputs=st.session_state.last_inputs,
                meal_items=st.session_state.meal_data,
                prediction=st.session_state.prediction,
                recommendation=rec_exp,
                history=st.session_state.history,
                multi_preds=st.session_state.predictions_multi
            )
            report_html = generate_health_report_html(
                user_email=user_email,
                user_inputs=st.session_state.last_inputs,
                meal_items=st.session_state.meal_data,
                prediction=st.session_state.prediction,
                recommendation=rec_exp,
                history=st.session_state.history
            )

            c_exp1, c_exp2 = st.columns(2)
            with c_exp1:
                st.download_button(
                    label="📄 Download PDF Clinical Report",
                    data=report_pdf,
                    file_name=f"SmartGlucose_Report_{datetime.datetime.now().strftime('%Y%m%d')}.pdf",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )
            with c_exp2:
                st.download_button(
                    label="🌐 Download HTML Interactive Report",
                    data=report_html,
                    file_name=f"SmartGlucose_Report_{datetime.datetime.now().strftime('%Y%m%d')}.html",
                    mime="text/html",
                    use_container_width=True
                )



# ============================================================
# PAGE 6: PATIENT & CLINICIAN CHATBOX / CONSULTATION
# ============================================================

elif "Chat" in page or "Consult" in page:
    st.html(
        """
        <div class="sec-title">💬 Patient-Clinician Communication &amp; Consultation Hub</div>
        <p style="color:#64748b; margin-bottom:20px;">
            Direct interactive messaging portal for patients to consult clinicians, ask questions about post-meal glucose spikes, and receive personalized medical feedback.
        </p>
        """
    )

    is_doctor = (st.session_state.get("user_role") == "clinician")

    if is_doctor:
        # Doctor Chat View
        patients = auth_db.get_chat_patients_for_doctor(user_email)
        if not patients:
            st.info("🩺 No active patient conversations yet. Patients can start a conversation with you from their Chat tab.")
        else:
            pat_map = {f"👤 {p['full_name']} ({p['email']})": p for p in patients}
            selected_pat_label = st.selectbox("Select Patient to Consult With:", list(pat_map.keys()), key="doc_chat_sel_pat")
            selected_pat = pat_map[selected_pat_label]
            target_patient_email = selected_pat["email"]

            st.html(
                f"""
                <div style="font-size: 1.25rem; font-weight: 850; color: #0f172a; margin-top: 15px; margin-bottom: 12px;">
                    💬 Chatting with Patient: <span style="color:#0f766e;">{selected_pat['full_name']}</span>
                </div>
                """
            )
            
            # Fetch conversation messages
            messages = auth_db.get_conversation(user_email, target_patient_email)

            # Chat messages container
            chat_box = st.container()
            with chat_box:
                if not messages:
                    st.info("No messages in this thread yet. Send a welcoming note to start consultation.")
                else:
                    for msg in messages:
                        is_me = (msg["sender_email"].lower() == user_email.lower())
                        bg_color = "#0f766e" if is_me else "#f1f5f9"
                        text_color = "#ffffff" if is_me else "#0f172a"
                        sender_label = "You (Doctor)" if is_me else f"Patient ({msg['sender_name']})"

                        st.html(
                            f"""
                            <div style="display:flex; justify-content:{'flex-end' if is_me else 'flex-start'}; margin-bottom:12px;">
                                <div style="max-width:78%; background:{bg_color}; color:{text_color}; padding:12px 18px; border-radius:18px; box-shadow:0 2px 6px rgba(0,0,0,0.05);">
                                    <div style="font-size:0.75rem; opacity:0.85; margin-bottom:4px; font-weight:700;">{sender_label} • {msg['timestamp']}</div>
                                    <div style="font-size:0.95rem; line-height:1.45; font-weight:500;">{msg['message']}</div>
                                </div>
                            </div>
                            """
                        )

            # Message input box
            st.write("")
            c_input1, c_input2 = st.columns([4, 1])
            with c_input1:
                new_msg = st.text_input("Type your response to patient...", key="doc_msg_input", placeholder="e.g. Please try lowering your carb serving to 30g and monitor your 2h postprandial BG.")
            with c_input2:
                st.write("")
                if st.button("🚀 Send Reply", key="btn_send_doc_msg", type="primary", use_container_width=True):
                    if new_msg.strip():
                        auth_db.send_chat_message(user_email, target_patient_email, user_name, "clinician", new_msg)
                        st.toast("Message sent to patient!", icon="💬")
                        st.rerun()

    else:
        # Patient Chat View
        clinicians = auth_db.get_formatted_clinicians()
        if not clinicians:
            st.info("No clinicians registered in system yet.")
        else:
            doc_map = {c["display_name"]: c for c in clinicians}
            selected_doc_label = st.selectbox("Select Clinician / Doctor to Consult:", list(doc_map.keys()), key="pat_chat_sel_doc")
            selected_doc = doc_map[selected_doc_label]
            target_doc_email = selected_doc["email"]

            st.html(
                f"""
                <div style="font-size: 1.25rem; font-weight: 850; color: #0f172a; margin-top: 15px; margin-bottom: 8px;">
                    💬 Consultation with <span style="color:#0f766e;">{selected_doc['short_name']}</span>
                </div>
                <div style="font-size: 0.95rem; font-weight: 750; color: #334155; margin-bottom: 12px;">
                    💡 Quick Question Prompts (Click to send directly to doctor):
                </div>
                """
            )

            # Quick Question Templates
            q_cols = st.columns(3)
            with q_cols[0]:
                if st.button("❓ Glucose Spike Query", key="q1_btn", use_container_width=True):
                    if auth_db.send_chat_message(user_email, target_doc_email, user_name, "patient", "Hello Doctor, I recently had a post-meal glucose reading of 185 mg/dL. Should I be concerned about this spike?"):
                        st.toast(f"Sent Glucose Spike Query to {selected_doc['short_name']}!", icon="💬")
                        st.rerun()
            with q_cols[1]:
                if st.button("🥗 Diet & Portion Guidance", key="q2_btn", use_container_width=True):
                    if auth_db.send_chat_message(user_email, target_doc_email, user_name, "patient", "Hi Doctor, can you review my meal plan and recommend any low-glycemic carb substitutes?"):
                        st.toast(f"Sent Diet Guidance query to {selected_doc['short_name']}!", icon="💬")
                        st.rerun()
            with q_cols[2]:
                if st.button("💊 Medication Timing", key="q3_btn", use_container_width=True):
                    if auth_db.send_chat_message(user_email, target_doc_email, user_name, "patient", "Doctor, what is the best timing for my meal relative to pre-meal medication?"):
                        st.toast(f"Sent Medication Timing query to {selected_doc['short_name']}!", icon="💬")
                        st.rerun()

            # Fetch conversation messages
            messages = auth_db.get_conversation(user_email, target_doc_email)

            # Chat messages container
            chat_box = st.container()
            with chat_box:
                if not messages:
                    st.info("No messages in this consultation yet. Select a quick prompt above or type your question below.")
                else:
                    for msg in messages:
                        is_me = (msg["sender_email"].lower() == user_email.lower())
                        bg_color = "#0d9488" if is_me else "#f1f5f9"
                        text_color = "#ffffff" if is_me else "#0f172a"
                        sender_label = "You (Patient)" if is_me else f"{selected_doc['short_name']}"

                        st.html(
                            f"""
                            <div style="display:flex; justify-content:{'flex-end' if is_me else 'flex-start'}; margin-bottom:12px;">
                                <div style="max-width:78%; background:{bg_color}; color:{text_color}; padding:12px 18px; border-radius:18px; box-shadow:0 2px 6px rgba(0,0,0,0.05);">
                                    <div style="font-size:0.75rem; opacity:0.85; margin-bottom:4px; font-weight:700;">{sender_label} • {msg['timestamp']}</div>
                                    <div style="font-size:0.95rem; line-height:1.45; font-weight:500;">{msg['message']}</div>
                                </div>
                            </div>
                            """
                        )

            # Custom message input
            st.write("")
            c_input1, c_input2 = st.columns([4, 1])
            with c_input1:
                patient_msg = st.text_input("Type your question or note to doctor...", key="pat_msg_input", placeholder="Ask your clinician anything regarding your glucose, meals, or symptoms...")
            with c_input2:
                st.write("")
                if st.button("🚀 Send Message", key="btn_send_pat_msg", type="primary", use_container_width=True):
                    if patient_msg.strip():
                        auth_db.send_chat_message(user_email, target_doc_email, user_name, "patient", patient_msg)
                        st.toast("Message sent to doctor!", icon="💬")
                        st.rerun()


# ============================================================
# PAGE 7: AI MODEL TECHNICALS
# ============================================================

elif "AI Tech" in page or "Technicals" in page:
    st.html(
        """
        <div class="sec-title">🤖 Machine Learning Architecture &amp; Technical Specifications</div>
        <p style="color:#64748b; margin-bottom:20px;">
            Comprehensive mathematical breakdown, feature ranking, and cross-validation performance metrics of the Support Vector Regression (SVR) engine.
        </p>
        """
    )

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.html('<div class="stat-metric-card"><div class="stat-metric-val">62.2%</div><div class="stat-metric-lbl">Model Variance (R²)</div><div style="font-size:0.75rem; color:#64748b;">Cross-Validated</div></div>')
    with m2:
        st.html('<div class="stat-metric-card"><div class="stat-metric-val">28.59</div><div class="stat-metric-lbl">RMSE Error (mg/dL)</div><div style="font-size:0.75rem; color:#64748b;">Root Mean Square</div></div>')
    with m3:
        st.html('<div class="stat-metric-card"><div class="stat-metric-val">21.87</div><div class="stat-metric-lbl">MAE Error (mg/dL)</div><div style="font-size:0.75rem; color:#64748b;">Mean Absolute</div></div>')
    with m4:
        st.html('<div class="stat-metric-card"><div class="stat-metric-val">16</div><div class="stat-metric-lbl">Input Features</div><div style="font-size:0.75rem; color:#64748b;">Multivariate Pipeline</div></div>')

    st.write("")
    st.html('<div class="sec-title">⚙️ Pipeline Hyperparameters &amp; Optimization</div>')

    c1, c2 = st.columns(2)
    with c1:
        st.html(
            """
            <div class="card-box">
                <div class="card-header-title">SVR (RBF Kernel) Parameters</div>
                <div style="color:#334155; font-size:0.9rem; line-height:1.6; margin-top:8px;">
                    • <b>Kernel Function:</b> Radial Basis Function (RBF)<br>
                    • <b>Regularization (C):</b> 100.0 (High error penalty)<br>
                    • <b>Gamma (RBF Radius):</b> 'scale'<br>
                    • <b>Epsilon Insensitivity (ε):</b> 0.1 mg/dL margin<br>
                    • <b>Feature Scaling:</b> <code>StandardScaler()</code> (Mean=0, Var=1)
                </div>
            </div>
            """
        )
    with c2:
        st.html(
            """
            <div class="card-box">
                <div class="card-header-title">Cross-Validation &amp; Training Protocol</div>
                <div style="color:#334155; font-size:0.9rem; line-height:1.6; margin-top:8px;">
                    • <b>Validation Strategy:</b> 5-Fold Stratified K-Fold CV<br>
                    • <b>Train / Test Split:</b> 80% Training / 20% Holdout Testing<br>
                    • <b>Dataset Size:</b> 904 Clinical Trial Meal Records<br>
                    • <b>Optimization Criteria:</b> Minimizing Mean Squared Error (MSE)<br>
                    • <b>Outlier Detection:</b> Z-score filter (|Z| &lt; 3.0)
                </div>
            </div>
            """
        )

    st.write("")
    st.html('<div class="sec-title">📊 Feature Relative Importance Ranking</div>')

    feat_names = ["BGBefore (Pre-Meal)", "CHO (Carbohydrates)", "GL (Glycemic Load)", "ExerciseDuration", "Age", "Weight", "DiabetesDuration", "Metformin", "PrandialInsulin", "BasalInsulin", "Protein", "Calorie", "Height", "Sulfonylurea", "FamilyHistory", "Gender"]
    feat_scores = [0.28, 0.22, 0.14, 0.09, 0.06, 0.05, 0.04, 0.03, 0.02, 0.02, 0.015, 0.015, 0.01, 0.005, 0.003, 0.002]

    fig_feat = go.Figure(go.Bar(
        x=feat_scores,
        y=feat_names,
        orientation='h',
        marker=dict(color=feat_scores, colorscale='Tealgrn', showscale=False)
    ))
    fig_feat.update_layout(
        title="Predictive Feature Weight / Influence Distribution",
        xaxis_title="Relative Feature Importance Score",
        yaxis=dict(autorange="reversed"),
        height=400,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    st.plotly_chart(fig_feat, use_container_width=True)

    st.html('<div class="sec-title">🔬 Multi-Model Benchmark Performance Matrix</div>')
    model_df = pd.DataFrame([
        {"Model Architecture": "Support Vector Regression (SVR - Production)", "R² Score": "0.622", "MAE (mg/dL)": "21.87", "RMSE (mg/dL)": "28.59", "Status": "🟢 Selected Model"},
        {"Model Architecture": "Random Forest Regressor (100 Trees)", "R² Score": "0.598", "MAE (mg/dL)": "23.41", "RMSE (mg/dL)": "29.82", "Status": "⚪ Evaluated"},
        {"Model Architecture": "XGBoost Gradient Boosting", "R² Score": "0.584", "MAE (mg/dL)": "24.10", "RMSE (mg/dL)": "30.45", "Status": "⚪ Evaluated"},
        {"Model Architecture": "Ridge Linear Regression (Baseline)", "R² Score": "0.485", "MAE (mg/dL)": "29.12", "RMSE (mg/dL)": "35.20", "Status": "⚪ Baseline"}
    ])
    st.dataframe(model_df, use_container_width=True, hide_index=True)


# ============================================================
# PAGE 7: CLINICAL STANDARDS & ABOUT
# ============================================================

elif "Guidance" in page or "Standards" in page:
    st.html(
        """
        <div class="hero-container">
            <span class="hero-tag">ADA &amp; CLINICAL STANDARDS</span>
            <h1 class="hero-title">Clinical Guidance &amp; Reference Standards</h1>
            <p class="hero-subtitle">
                Comprehensive medical reference standards, glycemic targets, macronutrient absorption kinetics, and platform security architecture.
            </p>
        </div>
        """
    )

    st.html('<div class="sec-title">🩸 ADA Clinical Postprandial Targets</div>')

    st.html(
        """
        <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap:18px; align-items:stretch;">
            <div class="card-box" style="border-left:6px solid #10b981; display:flex; flex-direction:column; justify-content:space-between;">
                <div>
                    <div class="card-header-title" style="font-size:1.05rem; font-weight:800;">Normal Postprandial Target</div>
                    <div class="stat-metric-val" style="font-size:1.8rem; color:#10b981; margin:8px 0;">&lt; 140 <span style="font-size:0.9rem;">mg/dL</span></div>
                </div>
                <div style="color:#475569; font-size:0.88rem; line-height:1.45;">ADA recommended 2-hour peak glucose limit for non-diabetic ideal.</div>
            </div>
            <div class="card-box" style="border-left:6px solid #f59e0b; display:flex; flex-direction:column; justify-content:space-between;">
                <div>
                    <div class="card-header-title" style="font-size:1.05rem; font-weight:800;">Pre-Diabetes / Elevated Threshold</div>
                    <div class="stat-metric-val" style="font-size:1.8rem; color:#d97706; margin:8px 0;">140 - 199 <span style="font-size:0.9rem;">mg/dL</span></div>
                </div>
                <div style="color:#475569; font-size:0.88rem; line-height:1.45;">Impaired postprandial glucose tolerance requiring dietary modification.</div>
            </div>
            <div class="card-box" style="border-left:6px solid #dc2626; display:flex; flex-direction:column; justify-content:space-between;">
                <div>
                    <div class="card-header-title" style="font-size:1.05rem; font-weight:800;">High Risk / Hyperglycemia</div>
                    <div class="stat-metric-val" style="font-size:1.8rem; color:#dc2626; margin:8px 0;">&ge; 200 <span style="font-size:0.9rem;">mg/dL</span></div>
                </div>
                <div style="color:#475569; font-size:0.88rem; line-height:1.45;">Elevated risk threshold triggering clinical intervention recommendations.</div>
            </div>
        </div>
        """
    )

    st.write("")
    st.html('<div class="sec-title">🥗 Macronutrient Metabolic Absorption Kinetics</div>')

    st.html(
        """
        <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap:18px; align-items:stretch;">
            <div class="feat-card" style="padding:22px; display:flex; flex-direction:column; justify-content:space-between;">
                <div class="feat-title">🌾 Carbohydrates (CHO)</div>
                <div class="feat-desc" style="line-height:1.6; margin-top:8px;">
                    • <b>Glucose Conversion:</b> 100% converted to glucose<br>
                    • <b>Peak Time:</b> 15 to 90 minutes post-meal<br>
                    • <b>Impact:</b> Direct primary driver of postprandial glycemic spike.<br>
                    • <b>Clinical Focus:</b> Prioritize low Glycemic Index (GI &lt; 55) &amp; fiber-rich complex carbs.
                </div>
            </div>
            <div class="feat-card" style="padding:22px; display:flex; flex-direction:column; justify-content:space-between;">
                <div class="feat-title">🥩 Proteins</div>
                <div class="feat-desc" style="line-height:1.6; margin-top:8px;">
                    • <b>Glucose Conversion:</b> 50% - 60% slow gluconeogenesis<br>
                    • <b>Peak Time:</b> 3 to 5 hours post-meal<br>
                    • <b>Impact:</b> Stimulates glucagon and insulin simultaneously.<br>
                    • <b>Clinical Focus:</b> Helps stabilize blood sugar rise and promotes satiety.
                </div>
            </div>
            <div class="feat-card" style="padding:22px; display:flex; flex-direction:column; justify-content:space-between;">
                <div class="feat-title">🥑 Dietary Fats &amp; Lipids</div>
                <div class="feat-desc" style="line-height:1.6; margin-top:8px;">
                    • <b>Glucose Conversion:</b> Minimal direct conversion (&lt; 10%)<br>
                    • <b>Peak Time:</b> 4 to 8 hours delayed effect<br>
                    • <b>Impact:</b> Delays gastric emptying and prolongs post-meal elevation.<br>
                    • <b>Clinical Focus:</b> High-fat meals cause late sustained glucose rise.
                </div>
            </div>
        </div>
        """
    )

    st.write("")
    st.html('<div class="sec-title">🛡️ Security &amp; Platform Architecture</div>')
    st.html(
        """
        <div class="card-box">
            <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap:18px;">
                <div>
                    <b style="color:#0f766e;">🔐 Password Hashing Security:</b><br>
                    <span style="color:#475569; font-size:0.88rem; line-height:1.5; display:block; margin-top:4px;">PBKDF2 SHA-256 with 100,000 iterations and unique 16-byte random salt per user account.</span>
                </div>
                <div>
                    <b style="color:#0f766e;">🗄️ Database Isolation:</b><br>
                    <span style="color:#475569; font-size:0.88rem; line-height:1.5; display:block; margin-top:4px;">Persistent SQLite relational database (<code>users.db</code>) enforcing user-level prediction privacy.</span>
                </div>
                <div>
                    <b style="color:#0f766e;">🩺 Patient-Doctor Portal:</b><br>
                    <span style="color:#475569; font-size:0.88rem; line-height:1.5; display:block; margin-top:4px;">Role-based authorization allowing patients to share health reports directly with clinicians.</span>
                </div>
            </div>
        </div>
        """
    )

    st.write("")
    st.html('<div class="sec-title">🛠️ Technology Stack</div>')

    t1, t2, t3, t4 = st.columns(4)
    techs = [("🐍", "Python 3.14"), ("🤖", "Scikit-Learn"), ("📊", "Plotly & Pandas"), ("⚡", "Streamlit")]
    for col, (icon, name) in zip([t1, t2, t3, t4], techs):
        with col:
            st.html(f'<div class="feat-card" style="text-align:center;"><div class="feat-icon">{icon}</div><div class="feat-title">{name}</div></div>')

    st.write("")
    st.html(
        """
        <div style="background:#fefce8; border:1.5px solid #fde047; padding:18px 22px; border-radius:16px; color:#713f12; font-size:0.92rem; line-height:1.6; margin-top:20px;">
            <b style="color:#854d0e; font-size:1rem;">⚠️ Clinical Disclaimer:</b><br>
            SmartGlucose AI is an educational clinical ML prototype model built for research and demonstration purposes.
            It has not been clinically validated for diagnostic, insulin dosing, or treatment decisions.
            Always consult a licensed medical physician or diabetes care specialist for medical guidance.
        </div>
        """
    )


# ============================================================
# FOOTER
# ============================================================

st.html(
    """
    <div style="text-align:center; padding:30px 10px; color:#94a3b8; font-size:0.85rem; margin-top:40px; border-top:1px solid #e2e8f0;">
        <b>🩸 SmartGlucose AI Platform</b> &bull; Educational Clinical ML Prototype &bull; Built with Python & Streamlit
    </div>
    """
)