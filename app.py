"""
╔══════════════════════════════════════════════════════════════════════════════╗
║       GOODERA US PROSPECT INTELLIGENCE MAP — v2.0 (Production Release)      ║
║       Growth Analytics & GTM Intelligence Platform                          ║
║       Developed as a Portfolio Project — BITS Pilani, Dual Degree           ║
╚══════════════════════════════════════════════════════════════════════════════╝

ARCHITECTURE OVERVIEW:
    Layer 1 — Data Layer     : Synthesized Fortune 500-grade prospect seed data
    Layer 2 — Scoring Engine : Weighted multi-pillar Goodera Fit Index (0–100)
    Layer 3 — Filter Engine  : Strict exclusion pipeline (active client removal)
    Layer 4 — Analytics      : Industry breakdown, city-level clustering, decile tiers
    Layer 5 — UI Layer       : Streamlit with Plotly visualizations, custom CSS

DEPLOYMENT:
    streamlit run app.py
    OR: Deploy directly on Streamlit Community Cloud (zero config)

DEPENDENCIES: streamlit, pandas, numpy, plotly
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE & THEME CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="Goodera | US Prospect Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': "Goodera US Prospect Intelligence Map v2.0 — GTM Analytics Platform"
    }
)

# ══════════════════════════════════════════════════════════════════════════════
#  GLOBAL CSS — Executive-Grade Dark Theme
# ══════════════════════════════════════════════════════════════════════════════

st.markdown("""
<style>
    /* ── Core Theme ── */
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&family=Syne:wght@600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .main .block-container {
        padding-top: 1.5rem;
        padding-bottom: 3rem;
        max-width: 1400px;
    }

    /* ── Header Block ── */
    .page-header {
        background: linear-gradient(135deg, #0f1724 0%, #132240 60%, #0d2137 100%);
        border: 1px solid rgba(99, 179, 237, 0.18);
        border-radius: 16px;
        padding: 32px 40px;
        margin-bottom: 28px;
        position: relative;
        overflow: hidden;
    }
    .page-header::before {
        content: '';
        position: absolute;
        top: -60px; right: -60px;
        width: 220px; height: 220px;
        background: radial-gradient(circle, rgba(99,179,237,0.12) 0%, transparent 70%);
        border-radius: 50%;
    }
    .page-header::after {
        content: '';
        position: absolute;
        bottom: -40px; left: 20%;
        width: 300px; height: 120px;
        background: radial-gradient(ellipse, rgba(72,187,120,0.07) 0%, transparent 70%);
    }
    .page-title {
        font-family: 'Syne', sans-serif;
        font-size: 2.05rem;
        font-weight: 800;
        color: #e8f4fd;
        letter-spacing: -0.5px;
        margin: 0 0 6px 0;
        line-height: 1.2;
    }
    .page-subtitle {
        font-size: 0.95rem;
        color: #7fb3d3;
        font-weight: 400;
        margin: 0;
        letter-spacing: 0.2px;
    }
    .page-badge {
        display: inline-block;
        background: rgba(72,187,120,0.15);
        border: 1px solid rgba(72,187,120,0.35);
        color: #68d391;
        font-family: 'DM Mono', monospace;
        font-size: 0.72rem;
        font-weight: 500;
        padding: 3px 10px;
        border-radius: 20px;
        margin-bottom: 14px;
        letter-spacing: 0.8px;
        text-transform: uppercase;
    }

    /* ── KPI Cards ── */
    .kpi-card {
        background: linear-gradient(145deg, #111d2e, #0e1a28);
        border: 1px solid rgba(99,179,237,0.15);
        border-radius: 14px;
        padding: 22px 24px;
        position: relative;
        overflow: hidden;
        transition: border-color 0.2s;
    }
    .kpi-card:hover { border-color: rgba(99,179,237,0.35); }
    .kpi-card::after {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        border-radius: 14px 14px 0 0;
    }
    .kpi-card.blue::after  { background: linear-gradient(90deg, #3182ce, #63b3ed); }
    .kpi-card.green::after { background: linear-gradient(90deg, #38a169, #68d391); }
    .kpi-card.amber::after { background: linear-gradient(90deg, #d69e2e, #f6e05e); }
    .kpi-card.red::after   { background: linear-gradient(90deg, #c53030, #fc8181); }
    .kpi-label {
        font-size: 0.72rem;
        font-weight: 600;
        color: #4a7fa5;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 8px;
    }
    .kpi-value {
        font-family: 'Syne', sans-serif;
        font-size: 2.1rem;
        font-weight: 700;
        color: #e8f4fd;
        line-height: 1;
        margin-bottom: 4px;
    }
    .kpi-sub {
        font-size: 0.78rem;
        color: #4a7fa5;
        font-weight: 400;
    }

    /* ── Section Headers ── */
    .section-header {
        display: flex;
        align-items: center;
        gap: 10px;
        margin: 28px 0 12px 0;
    }
    .section-title {
        font-family: 'Syne', sans-serif;
        font-size: 1.15rem;
        font-weight: 700;
        color: #c9e1f5;
        letter-spacing: -0.2px;
    }
    .section-pill {
        font-family: 'DM Mono', monospace;
        font-size: 0.68rem;
        background: rgba(99,179,237,0.1);
        border: 1px solid rgba(99,179,237,0.2);
        color: #63b3ed;
        padding: 2px 9px;
        border-radius: 10px;
        letter-spacing: 0.5px;
    }
    .section-desc {
        font-size: 0.84rem;
        color: #4a7fa5;
        margin-bottom: 14px;
        line-height: 1.6;
    }

    /* ── Tier Badge Rendering ── */
    .tier-1 { color: #fbd38d; font-weight: 600; font-size: 0.78rem; }
    .tier-2 { color: #90cdf4; font-weight: 600; font-size: 0.78rem; }
    .tier-3 { color: #9ae6b4; font-weight: 600; font-size: 0.78rem; }
    .tier-4 { color: #a0aec0; font-weight: 600; font-size: 0.78rem; }

    /* ── Sidebar ── */
    .css-1d391kg, [data-testid="stSidebar"] {
        background: #0b1523;
        border-right: 1px solid rgba(99,179,237,0.1);
    }
    .sidebar-section {
        background: rgba(99,179,237,0.05);
        border: 1px solid rgba(99,179,237,0.12);
        border-radius: 10px;
        padding: 14px 16px;
        margin-bottom: 14px;
    }
    .sidebar-section-title {
        font-family: 'DM Mono', monospace;
        font-size: 0.68rem;
        color: #4a7fa5;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 10px;
    }

    /* ── Divider ── */
    hr { border-color: rgba(99,179,237,0.1) !important; margin: 20px 0 !important; }

    /* ── Dataframe Overrides ── */
    .stDataFrame { border-radius: 12px; overflow: hidden; }

    /* ── Download Button ── */
    .stDownloadButton > button {
        background: linear-gradient(135deg, #1a3a5c, #1e4976);
        color: #90cdf4;
        border: 1px solid rgba(99,179,237,0.3);
        border-radius: 8px;
        font-family: 'DM Mono', monospace;
        font-size: 0.8rem;
        font-weight: 500;
        letter-spacing: 0.3px;
        padding: 8px 18px;
        transition: all 0.2s;
    }
    .stDownloadButton > button:hover {
        background: linear-gradient(135deg, #1e4976, #2b6cb0);
        border-color: rgba(99,179,237,0.6);
        color: #bee3f8;
    }

    /* ── Insight Boxes ── */
    .insight-box {
        background: linear-gradient(135deg, rgba(49,130,206,0.08), rgba(49,130,206,0.03));
        border-left: 3px solid #3182ce;
        border-radius: 0 8px 8px 0;
        padding: 12px 16px;
        margin: 10px 0;
        font-size: 0.84rem;
        color: #90cdf4;
        line-height: 1.6;
    }
    .insight-box.green {
        background: linear-gradient(135deg, rgba(72,187,120,0.08), rgba(72,187,120,0.03));
        border-left-color: #48bb78;
        color: #9ae6b4;
    }
    .insight-box.amber {
        background: linear-gradient(135deg, rgba(236,201,75,0.08), rgba(236,201,75,0.03));
        border-left-color: #d69e2e;
        color: #f6e05e;
    }

    /* ── Methodology Card ── */
    .methodology-card {
        background: rgba(11,21,35,0.7);
        border: 1px solid rgba(99,179,237,0.12);
        border-radius: 12px;
        padding: 18px 20px;
    }
    .pillar-row {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 9px 0;
        border-bottom: 1px solid rgba(99,179,237,0.07);
    }
    .pillar-row:last-child { border-bottom: none; }
    .pillar-weight {
        font-family: 'DM Mono', monospace;
        font-size: 1.1rem;
        font-weight: 500;
        color: #63b3ed;
        min-width: 44px;
    }
    .pillar-name {
        font-size: 0.85rem;
        font-weight: 500;
        color: #c9e1f5;
        flex: 1;
    }
    .pillar-desc {
        font-size: 0.75rem;
        color: #4a7fa5;
    }
    .pillar-bar-wrap {
        width: 80px;
        height: 4px;
        background: rgba(99,179,237,0.1);
        border-radius: 2px;
        overflow: hidden;
    }
    .pillar-bar {
        height: 100%;
        border-radius: 2px;
        background: linear-gradient(90deg, #3182ce, #63b3ed);
    }

    /* ── Footer ── */
    .app-footer {
        text-align: center;
        color: #2d4a6b;
        font-size: 0.73rem;
        font-family: 'DM Mono', monospace;
        letter-spacing: 0.5px;
        padding: 28px 0 8px 0;
        border-top: 1px solid rgba(99,179,237,0.06);
        margin-top: 40px;
    }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  CONSTANTS & CONFIGURATION
# ══════════════════════════════════════════════════════════════════════════════

EXCLUSION_LIST = ['IBM', 'ServiceNow', 'Amazon']

TIER_1_HUBS = ['New York', 'San Francisco', 'Chicago', 'Seattle', 'Boston']

# Goodera Fit Index — Pillar Weights (must sum to 1.0)
WEIGHTS = {
    'employee_scale':  0.35,   # Addressable volunteering user base proxy
    'esg_priority':    0.25,   # CSR budget & sustainability commitment
    'industry_spend':  0.20,   # Vertical CSR platform procurement propensity
    'market_presence': 0.20,   # Geographic sales-coverage efficiency
}

# Industry — CSR Spend Propensity Scores (0–100)
INDUSTRY_SCORES = {
    'Tech':          100.0,
    'Finance':       100.0,
    'Healthcare':    100.0,
    'Manufacturing':  50.0,
    'Energy':         50.0,
    'Retail':         75.0,
    'Telecom':        70.0,
    'Logistics':      55.0,
}

# Fit Index → Prospect Tier Mapping
def get_tier(score: float) -> str:
    if score >= 85:   return "🥇 Tier 1 — Priority"
    elif score >= 75: return "🥈 Tier 2 — High Value"
    elif score >= 60: return "🥉 Tier 3 — Pipeline"
    else:             return "⬜ Tier 4 — Nurture"


# ══════════════════════════════════════════════════════════════════════════════
#  DATA LAYER — Synthesized Fortune 500 Prospect Dataset
# ══════════════════════════════════════════════════════════════════════════════

@st.cache_data
def load_prospect_data() -> pd.DataFrame:
    """
    Synthesized dataset modeling Fortune 500-grade US corporate prospects.
    Each record represents a distinct prospect entity with:
        - Firmographic attributes (size, HQ city, geo-coordinates)
        - ESG baseline score (proprietary 0–100 proxy for CSR commitment)
        - Industry classification for vertical spend weighting
        - Estimated annual CSR/volunteering budget range
        - LinkedIn employee count (used for scale scoring)

    Data Architecture Note:
        In a production environment, this function would be replaced by:
        @st.cache_data(ttl=3600)
        def load_prospect_data() -> pd.DataFrame:
            conn = snowflake.connector.connect(**SNOWFLAKE_CREDS)
            return pd.read_sql("SELECT * FROM crm.prospects WHERE region = 'US'", conn)
    """
    records = [
        # ── ACTIVE CLIENTS (Exclusion Pipeline) ────────────────────────────
        {'Company': 'IBM',           'Industry': 'Tech',          'Employees': 282000,  'City': 'New York',       'Lat': 41.10, 'Lon': -73.71,  'ESG_Base': 95,  'Est_CSR_Budget_M': 42},
        {'Company': 'ServiceNow',    'Industry': 'Tech',          'Employees': 20000,   'City': 'San Francisco',  'Lat': 37.35, 'Lon': -121.95, 'ESG_Base': 88,  'Est_CSR_Budget_M': 8},
        {'Company': 'Amazon',        'Industry': 'Tech',          'Employees': 1541000, 'City': 'Seattle',        'Lat': 47.60, 'Lon': -122.33, 'ESG_Base': 82,  'Est_CSR_Budget_M': 180},

        # ── TIER 1 TECH ─────────────────────────────────────────────────────
        {'Company': 'Microsoft',     'Industry': 'Tech',          'Employees': 221000,  'City': 'Seattle',        'Lat': 47.64, 'Lon': -122.12, 'ESG_Base': 98,  'Est_CSR_Budget_M': 55},
        {'Company': 'Salesforce',    'Industry': 'Tech',          'Employees': 79000,   'City': 'San Francisco',  'Lat': 37.79, 'Lon': -122.39, 'ESG_Base': 99,  'Est_CSR_Budget_M': 28},
        {'Company': 'Apple',         'Industry': 'Tech',          'Employees': 164000,  'City': 'San Francisco',  'Lat': 37.33, 'Lon': -122.00, 'ESG_Base': 94,  'Est_CSR_Budget_M': 48},
        {'Company': 'Alphabet',      'Industry': 'Tech',          'Employees': 190000,  'City': 'San Francisco',  'Lat': 37.42, 'Lon': -122.08, 'ESG_Base': 96,  'Est_CSR_Budget_M': 52},
        {'Company': 'Meta',          'Industry': 'Tech',          'Employees': 77000,   'City': 'San Francisco',  'Lat': 37.48, 'Lon': -122.14, 'ESG_Base': 85,  'Est_CSR_Budget_M': 22},
        {'Company': 'Cisco',         'Industry': 'Tech',          'Employees': 83000,   'City': 'San Francisco',  'Lat': 37.40, 'Lon': -121.93, 'ESG_Base': 91,  'Est_CSR_Budget_M': 24},
        {'Company': 'Intel',         'Industry': 'Tech',          'Employees': 131000,  'City': 'San Francisco',  'Lat': 37.38, 'Lon': -121.96, 'ESG_Base': 93,  'Est_CSR_Budget_M': 35},
        {'Company': 'Workday',       'Industry': 'Tech',          'Employees': 18000,   'City': 'San Francisco',  'Lat': 37.54, 'Lon': -121.98, 'ESG_Base': 89,  'Est_CSR_Budget_M': 6},
        {'Company': 'Palantir',      'Industry': 'Tech',          'Employees': 3600,    'City': 'New York',       'Lat': 40.74, 'Lon': -74.00,  'ESG_Base': 72,  'Est_CSR_Budget_M': 2},
        {'Company': 'Snowflake',     'Industry': 'Tech',          'Employees': 6800,    'City': 'San Francisco',  'Lat': 37.45, 'Lon': -122.02, 'ESG_Base': 84,  'Est_CSR_Budget_M': 3},
        {'Company': 'Nvidia',        'Industry': 'Tech',          'Employees': 29600,   'City': 'San Francisco',  'Lat': 37.36, 'Lon': -121.99, 'ESG_Base': 90,  'Est_CSR_Budget_M': 10},
        {'Company': 'Oracle',        'Industry': 'Tech',          'Employees': 164000,  'City': 'Chicago',        'Lat': 41.87, 'Lon': -87.62,  'ESG_Base': 81,  'Est_CSR_Budget_M': 30},

        # ── FINANCE ─────────────────────────────────────────────────────────
        {'Company': 'JPMorgan Chase','Industry': 'Finance',       'Employees': 293000,  'City': 'New York',       'Lat': 40.71, 'Lon': -74.00,  'ESG_Base': 85,  'Est_CSR_Budget_M': 72},
        {'Company': 'Goldman Sachs', 'Industry': 'Finance',       'Employees': 48000,   'City': 'New York',       'Lat': 40.71, 'Lon': -74.01,  'ESG_Base': 80,  'Est_CSR_Budget_M': 18},
        {'Company': 'Wells Fargo',   'Industry': 'Finance',       'Employees': 238000,  'City': 'San Francisco',  'Lat': 37.79, 'Lon': -122.40, 'ESG_Base': 78,  'Est_CSR_Budget_M': 55},
        {'Company': 'Bank of America','Industry':'Finance',       'Employees': 216000,  'City': 'Charlotte',      'Lat': 35.22, 'Lon': -80.84,  'ESG_Base': 88,  'Est_CSR_Budget_M': 50},
        {'Company': 'Morgan Stanley','Industry': 'Finance',       'Employees': 82000,   'City': 'New York',       'Lat': 40.75, 'Lon': -73.98,  'ESG_Base': 84,  'Est_CSR_Budget_M': 22},
        {'Company': 'Citigroup',     'Industry': 'Finance',       'Employees': 239000,  'City': 'New York',       'Lat': 40.72, 'Lon': -74.01,  'ESG_Base': 83,  'Est_CSR_Budget_M': 58},
        {'Company': 'State Street',  'Industry': 'Finance',       'Employees': 42000,   'City': 'Boston',         'Lat': 42.35, 'Lon': -71.05,  'ESG_Base': 81,  'Est_CSR_Budget_M': 14},
        {'Company': 'BlackRock',     'Industry': 'Finance',       'Employees': 20000,   'City': 'New York',       'Lat': 40.76, 'Lon': -73.97,  'ESG_Base': 87,  'Est_CSR_Budget_M': 9},
        {'Company': 'Visa',          'Industry': 'Finance',       'Employees': 26500,   'City': 'San Francisco',  'Lat': 37.67, 'Lon': -122.10, 'ESG_Base': 86,  'Est_CSR_Budget_M': 11},
        {'Company': 'Mastercard',    'Industry': 'Finance',       'Employees': 29000,   'City': 'New York',       'Lat': 40.73, 'Lon': -73.99,  'ESG_Base': 88,  'Est_CSR_Budget_M': 12},

        # ── HEALTHCARE ──────────────────────────────────────────────────────
        {'Company': 'UnitedHealth',  'Industry': 'Healthcare',    'Employees': 400000,  'City': 'Minneapolis',    'Lat': 44.97, 'Lon': -93.26,  'ESG_Base': 86,  'Est_CSR_Budget_M': 95},
        {'Company': 'Johnson & Johnson','Industry':'Healthcare',  'Employees': 152000,  'City': 'New York',       'Lat': 40.49, 'Lon': -74.44,  'ESG_Base': 91,  'Est_CSR_Budget_M': 40},
        {'Company': 'Pfizer',        'Industry': 'Healthcare',    'Employees': 83000,   'City': 'New York',       'Lat': 40.75, 'Lon': -73.97,  'ESG_Base': 92,  'Est_CSR_Budget_M': 25},
        {'Company': 'Merck',         'Industry': 'Healthcare',    'Employees': 69000,   'City': 'New York',       'Lat': 40.70, 'Lon': -74.30,  'ESG_Base': 89,  'Est_CSR_Budget_M': 20},
        {'Company': 'AbbVie',        'Industry': 'Healthcare',    'Employees': 50000,   'City': 'Chicago',        'Lat': 42.30, 'Lon': -87.88,  'ESG_Base': 87,  'Est_CSR_Budget_M': 16},
        {'Company': 'Biogen',        'Industry': 'Healthcare',    'Employees': 8700,    'City': 'Boston',         'Lat': 42.36, 'Lon': -71.08,  'ESG_Base': 82,  'Est_CSR_Budget_M': 5},
        {'Company': 'Vertex Pharma', 'Industry': 'Healthcare',    'Employees': 4800,    'City': 'Boston',         'Lat': 42.35, 'Lon': -71.04,  'ESG_Base': 79,  'Est_CSR_Budget_M': 3},
        {'Company': 'CVS Health',    'Industry': 'Healthcare',    'Employees': 295000,  'City': 'Boston',         'Lat': 42.36, 'Lon': -71.06,  'ESG_Base': 83,  'Est_CSR_Budget_M': 68},
        {'Company': 'Elevance Health','Industry':'Healthcare',    'Employees': 98000,   'City': 'Chicago',        'Lat': 41.90, 'Lon': -87.61,  'ESG_Base': 80,  'Est_CSR_Budget_M': 28},
        {'Company': 'Humana',        'Industry': 'Healthcare',    'Employees': 67000,   'City': 'Chicago',        'Lat': 41.88, 'Lon': -87.65,  'ESG_Base': 78,  'Est_CSR_Budget_M': 18},

        # ── MANUFACTURING ───────────────────────────────────────────────────
        {'Company': 'Boeing',        'Industry': 'Manufacturing', 'Employees': 156000,  'City': 'Chicago',        'Lat': 41.88, 'Lon': -87.63,  'ESG_Base': 75,  'Est_CSR_Budget_M': 22},
        {'Company': 'General Motors','Industry': 'Manufacturing', 'Employees': 167000,  'City': 'Detroit',        'Lat': 42.33, 'Lon': -83.04,  'ESG_Base': 82,  'Est_CSR_Budget_M': 28},
        {'Company': 'Ford Motor',    'Industry': 'Manufacturing', 'Employees': 173000,  'City': 'Detroit',        'Lat': 42.30, 'Lon': -83.21,  'ESG_Base': 80,  'Est_CSR_Budget_M': 25},
        {'Company': 'Lockheed Martin','Industry':'Manufacturing', 'Employees': 116000,  'City': 'Washington DC',  'Lat': 39.02, 'Lon': -77.14,  'ESG_Base': 70,  'Est_CSR_Budget_M': 16},
        {'Company': 'Honeywell',     'Industry': 'Manufacturing', 'Employees': 98000,   'City': 'Charlotte',      'Lat': 35.21, 'Lon': -80.82,  'ESG_Base': 76,  'Est_CSR_Budget_M': 14},
        {'Company': 'Caterpillar',   'Industry': 'Manufacturing', 'Employees': 109000,  'City': 'Chicago',        'Lat': 41.86, 'Lon': -87.68,  'ESG_Base': 74,  'Est_CSR_Budget_M': 15},
        {'Company': '3M',            'Industry': 'Manufacturing', 'Employees': 92000,   'City': 'Minneapolis',    'Lat': 44.95, 'Lon': -93.10,  'ESG_Base': 77,  'Est_CSR_Budget_M': 12},

        # ── ENERGY ──────────────────────────────────────────────────────────
        {'Company': 'ExxonMobil',    'Industry': 'Energy',        'Employees': 62000,   'City': 'Houston',        'Lat': 29.76, 'Lon': -95.36,  'ESG_Base': 65,  'Est_CSR_Budget_M': 14},
        {'Company': 'Chevron',       'Industry': 'Energy',        'Employees': 43000,   'City': 'San Francisco',  'Lat': 37.76, 'Lon': -121.95, 'ESG_Base': 68,  'Est_CSR_Budget_M': 10},
        {'Company': 'Valero Energy', 'Industry': 'Energy',        'Employees': 9700,    'City': 'Houston',        'Lat': 29.42, 'Lon': -98.49,  'ESG_Base': 60,  'Est_CSR_Budget_M': 4},
        {'Company': 'NextEra Energy','Industry': 'Energy',        'Employees': 14300,   'City': 'Charlotte',      'Lat': 35.23, 'Lon': -80.86,  'ESG_Base': 82,  'Est_CSR_Budget_M': 6},

        # ── RETAIL ──────────────────────────────────────────────────────────
        {'Company': 'Walmart',       'Industry': 'Retail',        'Employees': 2100000, 'City': 'Chicago',        'Lat': 41.88, 'Lon': -87.64,  'ESG_Base': 79,  'Est_CSR_Budget_M': 240},
        {'Company': 'Target',        'Industry': 'Retail',        'Employees': 415000,  'City': 'Minneapolis',    'Lat': 44.98, 'Lon': -93.28,  'ESG_Base': 84,  'Est_CSR_Budget_M': 55},
        {'Company': 'Costco',        'Industry': 'Retail',        'Employees': 316000,  'City': 'Seattle',        'Lat': 47.57, 'Lon': -122.18, 'ESG_Base': 81,  'Est_CSR_Budget_M': 42},
        {'Company': "Lowe's",        'Industry': 'Retail',        'Employees': 285000,  'City': 'Charlotte',      'Lat': 35.24, 'Lon': -80.83,  'ESG_Base': 77,  'Est_CSR_Budget_M': 35},

        # ── TELECOM ─────────────────────────────────────────────────────────
        {'Company': 'AT&T',          'Industry': 'Telecom',       'Employees': 160000,  'City': 'Chicago',        'Lat': 41.89, 'Lon': -87.61,  'ESG_Base': 76,  'Est_CSR_Budget_M': 30},
        {'Company': 'Verizon',       'Industry': 'Telecom',       'Employees': 105000,  'City': 'New York',       'Lat': 40.76, 'Lon': -73.98,  'ESG_Base': 78,  'Est_CSR_Budget_M': 22},
        {'Company': 'T-Mobile',      'Industry': 'Telecom',       'Employees': 71000,   'City': 'Seattle',        'Lat': 47.62, 'Lon': -122.32, 'ESG_Base': 80,  'Est_CSR_Budget_M': 16},

        # ── LOGISTICS ───────────────────────────────────────────────────────
        {'Company': 'FedEx',         'Industry': 'Logistics',     'Employees': 547000,  'City': 'Chicago',        'Lat': 41.87, 'Lon': -87.65,  'ESG_Base': 73,  'Est_CSR_Budget_M': 70},
        {'Company': 'UPS',           'Industry': 'Logistics',     'Employees': 540000,  'City': 'New York',       'Lat': 40.74, 'Lon': -73.96,  'ESG_Base': 74,  'Est_CSR_Budget_M': 68},
    ]
    return pd.DataFrame(records)


# ══════════════════════════════════════════════════════════════════════════════
#  SCORING ENGINE — Goodera Fit Index
# ══════════════════════════════════════════════════════════════════════════════

def calculate_fit_index(df: pd.DataFrame) -> pd.DataFrame:
    """
    Computes the proprietary Goodera Fit Index (0–100) for each prospect.

    Mathematical Framework:
        FIT = (Employee_Score × 0.35)
            + (ESG_Score       × 0.25)
            + (Industry_Score  × 0.20)
            + (Geo_Score       × 0.20)

    Normalization Strategy:
        - Employee Scale: Min-max normalized across the entire evaluated universe
          to ensure relative proportionality (largest org = 100, smallest = 0)
        - ESG Score:  Passed through as-is (already on 0–100 scale per our data model)
        - Industry:   Categorical lookup against INDUSTRY_SCORES dict
        - Geo:        Binary hub classification (Tier-1 city = 100, other = 50)

    Edge Cases Handled:
        - Single-record datasets (emp_max == emp_min) → neutral score of 50
        - Unknown industries → fallback to 60 (below-average propensity)
        - Empty DataFrames → returns immediately with zero-row output
    """
    if df.empty:
        return df

    df = df.copy()

    # ── Pillar 1: Employee Scale (35%) ──────────────────────────────────────
    emp_min, emp_max = df['Employees'].min(), df['Employees'].max()
    if emp_max > emp_min:
        df['Score_Employee'] = ((df['Employees'] - emp_min) / (emp_max - emp_min)) * 100
    else:
        df['Score_Employee'] = 50.0   # Neutral score if only one company remains

    # ── Pillar 2: ESG / CSR Priority (25%) ──────────────────────────────────
    df['Score_ESG'] = df['ESG_Base'].clip(0, 100)  # Defensive clipping

    # ── Pillar 3: Vertical Industry Spend Modifier (20%) ────────────────────
    df['Score_Industry'] = df['Industry'].map(INDUSTRY_SCORES).fillna(60.0)

    # ── Pillar 4: US Market Presence / Geo Coverage (20%) ───────────────────
    df['Score_Geo'] = df['City'].apply(lambda c: 100.0 if c in TIER_1_HUBS else 50.0)

    # ── Final Weighted Fit Index ─────────────────────────────────────────────
    df['Fit_Index'] = (
        (df['Score_Employee'] * WEIGHTS['employee_scale'])  +
        (df['Score_ESG']      * WEIGHTS['esg_priority'])    +
        (df['Score_Industry'] * WEIGHTS['industry_spend'])  +
        (df['Score_Geo']      * WEIGHTS['market_presence'])
    ).round(1)

    # ── Derived Columns ──────────────────────────────────────────────────────
    df['Tier']            = df['Fit_Index'].apply(get_tier)
    df['Hub_Flag']        = df['City'].apply(lambda c: "✅ Tier-1 Hub" if c in TIER_1_HUBS else "📍 Secondary")
    df['Employees_FMT']   = df['Employees'].apply(lambda e: f"{e/1000:.0f}K" if e >= 1000 else str(e))
    df['CSR_Budget_FMT']  = df['Est_CSR_Budget_M'].apply(lambda b: f"${b}M")
    df['ESG_Label']       = pd.cut(df['ESG_Base'], bins=[0,69,79,89,100],
                                    labels=['Low','Moderate','High','Exceptional'])

    return df


# ══════════════════════════════════════════════════════════════════════════════
#  HELPER: KPI Card HTML Generator
# ══════════════════════════════════════════════════════════════════════════════

def kpi_card(label: str, value: str, sub: str, color: str = "blue") -> str:
    return f"""
    <div class="kpi-card {color}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-sub">{sub}</div>
    </div>
    """


# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR — Controls & Filters
# ══════════════════════════════════════════════════════════════════════════════

def render_sidebar(scored_df: pd.DataFrame):
    """Renders the sidebar with filters, methodology breakdown, and metadata."""
    with st.sidebar:
        st.markdown("""
        <div style='font-family: Syne, sans-serif; font-size: 1.05rem; font-weight: 700; 
             color: #c9e1f5; padding: 8px 0 16px 0; letter-spacing: -0.2px;'>
            ⚙️ Intelligence Controls
        </div>
        """, unsafe_allow_html=True)

        # ── Industry Filter ──────────────────────────────────────────────────
        all_industries = sorted(scored_df['Industry'].unique().tolist())
        st.markdown('<div class="sidebar-section-title">Filter by Industry</div>', unsafe_allow_html=True)
        selected_industries = st.multiselect(
            label="Industries",
            options=all_industries,
            default=all_industries,
            label_visibility="collapsed"
        )

        # ── Fit Score Filter ─────────────────────────────────────────────────
        st.markdown('<br><div class="sidebar-section-title">Minimum Fit Index</div>', unsafe_allow_html=True)
        min_fit = st.slider("Min Fit Score", min_value=0, max_value=100, value=0,
                            label_visibility="collapsed")

        # ── Hub Filter ───────────────────────────────────────────────────────
        st.markdown('<br><div class="sidebar-section-title">Location Type</div>', unsafe_allow_html=True)
        hub_filter = st.radio("Hub Type", ["All", "Tier-1 Hubs Only", "Secondary Markets"],
                              label_visibility="collapsed")

        st.divider()

        # ── Methodology Reference ────────────────────────────────────────────
        st.markdown("""
        <div style='font-family: Syne, sans-serif; font-size: 0.9rem; font-weight: 700;
             color: #c9e1f5; padding: 4px 0 12px 0;'>📐 Fit Index Methodology</div>
        <div class="methodology-card">
            <div class="pillar-row">
                <div class="pillar-weight">35%</div>
                <div>
                    <div class="pillar-name">Employee Scale</div>
                    <div class="pillar-desc">Addressable user base proxy</div>
                </div>
                <div class="pillar-bar-wrap"><div class="pillar-bar" style="width:100%;background:linear-gradient(90deg,#3182ce,#63b3ed)"></div></div>
            </div>
            <div class="pillar-row">
                <div class="pillar-weight">25%</div>
                <div>
                    <div class="pillar-name">ESG/CSR Priority</div>
                    <div class="pillar-desc">Sustainability commitment index</div>
                </div>
                <div class="pillar-bar-wrap"><div class="pillar-bar" style="width:71%;background:linear-gradient(90deg,#38a169,#68d391)"></div></div>
            </div>
            <div class="pillar-row">
                <div class="pillar-weight">20%</div>
                <div>
                    <div class="pillar-name">Industry Spend</div>
                    <div class="pillar-desc">Vertical CSR propensity</div>
                </div>
                <div class="pillar-bar-wrap"><div class="pillar-bar" style="width:57%;background:linear-gradient(90deg,#d69e2e,#f6e05e)"></div></div>
            </div>
            <div class="pillar-row">
                <div class="pillar-weight">20%</div>
                <div>
                    <div class="pillar-name">Market Presence</div>
                    <div class="pillar-desc">GTM coverage efficiency</div>
                </div>
                <div class="pillar-bar-wrap"><div class="pillar-bar" style="width:57%;background:linear-gradient(90deg,#805ad5,#b794f4)"></div></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.divider()
        st.markdown(f"""
        <div style='font-size: 0.72rem; color: #2d4a6b; font-family: DM Mono, monospace; line-height: 1.8;'>
            🕒 Last refreshed: {datetime.now().strftime('%b %d, %Y %H:%M')}<br>
            📡 Data source: Synthesized (v2.0)<br>
            🔢 Scoring model: Weighted Multi-Pillar<br>
            🏢 Universe: Fortune 500-grade US cos
        </div>
        """, unsafe_allow_html=True)

    return selected_industries, min_fit, hub_filter


# ══════════════════════════════════════════════════════════════════════════════
#  VISUALIZATION: INDUSTRY DISTRIBUTION DONUT
# ══════════════════════════════════════════════════════════════════════════════

def render_industry_donut(df: pd.DataFrame) -> go.Figure:
    industry_counts = df['Industry'].value_counts().reset_index()
    industry_counts.columns = ['Industry', 'Count']

    colors = ['#3182ce','#38a169','#d69e2e','#e53e3e','#805ad5','#319795','#dd6b20','#2d3748']

    fig = go.Figure(go.Pie(
        labels=industry_counts['Industry'],
        values=industry_counts['Count'],
        hole=0.60,
        marker=dict(colors=colors[:len(industry_counts)],
                    line=dict(color='#0b1523', width=2)),
        textinfo='label+percent',
        textfont=dict(size=11, color='#c9e1f5', family='DM Sans'),
        hovertemplate='<b>%{label}</b><br>Count: %{value}<br>Share: %{percent}<extra></extra>'
    ))
    fig.add_annotation(text=f"<b>{len(df)}</b><br><span style='font-size:10px'>Prospects</span>",
                       font=dict(size=16, color='#e8f4fd', family='Syne'),
                       showarrow=False, x=0.5, y=0.5)
    fig.update_layout(
        margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        showlegend=False,
        height=260,
    )
    return fig


# ══════════════════════════════════════════════════════════════════════════════
#  VISUALIZATION: FIT INDEX DISTRIBUTION HISTOGRAM
# ══════════════════════════════════════════════════════════════════════════════

def render_score_histogram(df: pd.DataFrame) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Histogram(
        x=df['Fit_Index'],
        nbinsx=20,
        marker=dict(
            color=df['Fit_Index'],
            colorscale='Viridis',
            line=dict(color='#0b1523', width=0.5)
        ),
        hovertemplate='Score: %{x}<br>Count: %{y}<extra></extra>',
        name='Fit Index Distribution'
    ))
    # Add tier threshold lines
    for threshold, label, color in [(85, 'Tier 1', '#fbd38d'), (75, 'Tier 2', '#90cdf4'), (60, 'Tier 3', '#9ae6b4')]:
        fig.add_vline(x=threshold, line_dash='dash', line_color=color, opacity=0.7,
                      annotation_text=label, annotation_font_color=color,
                      annotation_font_size=10, annotation_position='top right')

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#7fb3d3', family='DM Sans'),
        margin=dict(l=10, r=10, t=20, b=10),
        height=260,
        xaxis=dict(title='Fit Index Score', gridcolor='rgba(99,179,237,0.08)',
                   tickfont=dict(size=10)),
        yaxis=dict(title='Companies', gridcolor='rgba(99,179,237,0.08)',
                   tickfont=dict(size=10)),
        bargap=0.08,
        showlegend=False,
    )
    return fig


# ══════════════════════════════════════════════════════════════════════════════
#  VISUALIZATION: AVG FIT BY INDUSTRY BAR CHART
# ══════════════════════════════════════════════════════════════════════════════

def render_industry_bar(df: pd.DataFrame) -> go.Figure:
    ind_stats = df.groupby('Industry').agg(
        Avg_Fit=('Fit_Index', 'mean'),
        Count=('Company', 'count'),
        Avg_ESG=('ESG_Base', 'mean')
    ).reset_index().sort_values('Avg_Fit', ascending=True)

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=ind_stats['Industry'],
        x=ind_stats['Avg_Fit'],
        orientation='h',
        marker=dict(
            color=ind_stats['Avg_Fit'],
            colorscale='Viridis',
            line=dict(color='#0b1523', width=0.5)
        ),
        text=ind_stats['Avg_Fit'].round(1),
        textposition='outside',
        textfont=dict(size=10, color='#7fb3d3'),
        hovertemplate='<b>%{y}</b><br>Avg Fit Index: %{x:.1f}<br>Companies: %{customdata}<extra></extra>',
        customdata=ind_stats['Count'],
    ))
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#7fb3d3', family='DM Sans'),
        margin=dict(l=0, r=40, t=10, b=10),
        height=260,
        xaxis=dict(title='Avg Fit Index', gridcolor='rgba(99,179,237,0.08)',
                   range=[0, 110], tickfont=dict(size=10)),
        yaxis=dict(gridcolor='rgba(0,0,0,0)', tickfont=dict(size=11)),
        showlegend=False,
    )
    return fig


# ══════════════════════════════════════════════════════════════════════════════
#  VISUALIZATION: GEOGRAPHIC INTELLIGENCE MAP
# ══════════════════════════════════════════════════════════════════════════════

def render_geo_map(df: pd.DataFrame) -> go.Figure:
    # Jitter nearby points slightly to prevent complete overlap
    np.random.seed(42)
    df = df.copy()
    df['Lat_J'] = df['Lat'] + np.random.uniform(-0.06, 0.06, len(df))
    df['Lon_J'] = df['Lon'] + np.random.uniform(-0.08, 0.08, len(df))

    fig = px.scatter_geo(
        df,
        lat='Lat_J',
        lon='Lon_J',
        color='Fit_Index',
        size='Employees',
        size_max=50,
        hover_name='Company',
        hover_data={
            'Lat_J': False, 'Lon_J': False,
            'Industry': True,
            'City': True,
            'Fit_Index': ':.1f',
            'Employees': ':,',
            'CSR_Budget_FMT': True,
            'Tier': True,
        },
        color_continuous_scale="Viridis",
        color_continuous_midpoint=df['Fit_Index'].median(),
        scope='usa',
        labels={'CSR_Budget_FMT': 'Est. CSR Budget', 'Fit_Index': 'Fit Index'},
    )

    fig.update_traces(
        marker=dict(
            opacity=0.85,
            line=dict(width=1, color='rgba(255,255,255,0.25)')
        )
    )
    fig.update_layout(
        margin=dict(l=0, r=0, t=0, b=0),
        height=500,
        geo=dict(
            bgcolor='rgba(0,0,0,0)',
            lakecolor='rgba(15, 23, 36, 0.8)',
            landcolor='rgba(17, 29, 46, 0.95)',
            subunitcolor='rgba(99,179,237,0.15)',
            countrycolor='rgba(99,179,237,0.3)',
            showlakes=True,
            showland=True,
            showsubunits=True,
        ),
        paper_bgcolor='rgba(0,0,0,0)',
        coloraxis_colorbar=dict(
            title=dict(text='Fit Index', font=dict(size=11, color='#7fb3d3')),
            tickfont=dict(size=10, color='#7fb3d3'),
            bgcolor='rgba(11,21,35,0.8)',
            bordercolor='rgba(99,179,237,0.2)',
            borderwidth=1,
            len=0.6,
        )
    )
    return fig


# ══════════════════════════════════════════════════════════════════════════════
#  VISUALIZATION: SCATTER — Employee Count vs ESG Score
# ══════════════════════════════════════════════════════════════════════════════

def render_esge_scatter(df: pd.DataFrame) -> go.Figure:
    fig = px.scatter(
        df,
        x='Employees',
        y='ESG_Base',
        size='Fit_Index',
        color='Industry',
        hover_name='Company',
        hover_data={'Employees': ':,', 'ESG_Base': True, 'Fit_Index': ':.1f', 'Industry': False},
        size_max=30,
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig.update_traces(marker=dict(opacity=0.82, line=dict(width=0.5, color='rgba(255,255,255,0.15)')))
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(11,21,35,0.5)',
        font=dict(color='#7fb3d3', family='DM Sans'),
        margin=dict(l=10, r=10, t=20, b=10),
        height=360,
        xaxis=dict(title='Total Employees', gridcolor='rgba(99,179,237,0.06)',
                   tickfont=dict(size=10)),
        yaxis=dict(title='ESG Baseline Score', gridcolor='rgba(99,179,237,0.06)',
                   tickfont=dict(size=10)),
        legend=dict(
            bgcolor='rgba(11,21,35,0.7)', bordercolor='rgba(99,179,237,0.15)',
            borderwidth=1, font=dict(size=10, color='#7fb3d3')
        ),
    )
    return fig


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN APPLICATION ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

def main():

    # ── Data Pipeline ────────────────────────────────────────────────────────
    raw_df          = load_prospect_data()
    total_evaluated = len(raw_df)

    exclusion_mask  = raw_df['Company'].isin(EXCLUSION_LIST)
    total_exclusions = exclusion_mask.sum()
    filtered_df     = raw_df[~exclusion_mask].reset_index(drop=True)

    scored_df       = calculate_fit_index(filtered_df)

    # ── Sidebar Filters ───────────────────────────────────────────────────────
    selected_industries, min_fit, hub_filter = render_sidebar(scored_df)

    # Apply sidebar filters
    view_df = scored_df[scored_df['Industry'].isin(selected_industries)].copy()
    view_df = view_df[view_df['Fit_Index'] >= min_fit]
    if hub_filter == "Tier-1 Hubs Only":
        view_df = view_df[view_df['City'].isin(TIER_1_HUBS)]
    elif hub_filter == "Secondary Markets":
        view_df = view_df[~view_df['City'].isin(TIER_1_HUBS)]

    top_25_df = view_df.nlargest(25, 'Fit_Index').reset_index(drop=True)
    total_addressable_emp = top_25_df['Employees'].sum()
    total_csr_budget = top_25_df['Est_CSR_Budget_M'].sum()
    avg_fit_score = top_25_df['Fit_Index'].mean() if not top_25_df.empty else 0
    tier1_count = (top_25_df['Fit_Index'] >= 85).sum() if not top_25_df.empty else 0

    # ════════════════════════════════════════════════════════════════════════
    #  PAGE HEADER
    # ════════════════════════════════════════════════════════════════════════

    st.markdown("""
    <div class="page-header">
        <div class="page-badge">📡 GTM Intelligence Platform — v2.0</div>
        <div class="page-title">Goodera US Prospect Intelligence Map</div>
        <div class="page-subtitle">
            Automated lead scoring, exclusion filtering, and geographic intelligence for 
            high-value corporate CSR platform expansion targets across the United States.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ════════════════════════════════════════════════════════════════════════
    #  KPI BANNER — 5-Column Executive Summary
    # ════════════════════════════════════════════════════════════════════════

    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(kpi_card(
            "Universe Evaluated", str(total_evaluated),
            "Fortune 500-grade US cos", "blue"
        ), unsafe_allow_html=True)
    with c2:
        st.markdown(kpi_card(
            "Active Clients Excluded", str(total_exclusions),
            "IBM · ServiceNow · Amazon", "red"
        ), unsafe_allow_html=True)
    with c3:
        st.markdown(kpi_card(
            "Avg Fit Score (Top 25)", f"{avg_fit_score:.1f}",
            "Out of 100.0 possible", "green"
        ), unsafe_allow_html=True)
    with c4:
        st.markdown(kpi_card(
            "Addressable Employees", f"{total_addressable_emp/1_000_000:.2f}M",
            "Top 25 combined headcount", "blue"
        ), unsafe_allow_html=True)
    with c5:
        st.markdown(kpi_card(
            "Est. CSR Budget Pool", f"${total_csr_budget}M",
            "Top 25 combined potential", "amber"
        ), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ════════════════════════════════════════════════════════════════════════
    #  ANALYTICS OVERVIEW — 3 mini charts
    # ════════════════════════════════════════════════════════════════════════

    st.markdown("""
    <div class="section-header">
        <span class="section-title">📊 Prospect Universe Analytics</span>
        <span class="section-pill">OVERVIEW</span>
    </div>
    <div class="section-desc">
        Distribution analysis across the full filtered prospect universe — before Top-25 isolation.
        Use these panels to validate scoring spread and identify vertical concentration risk.
    </div>
    """, unsafe_allow_html=True)

    ch1, ch2, ch3 = st.columns([1, 1.2, 1.3])
    with ch1:
        st.markdown("<p style='font-size:0.8rem;color:#4a7fa5;font-weight:600;text-transform:uppercase;letter-spacing:0.8px;margin-bottom:6px;'>Industry Composition</p>", unsafe_allow_html=True)
        st.plotly_chart(render_industry_donut(view_df), use_container_width=True, config={'displayModeBar': False})
    with ch2:
        st.markdown("<p style='font-size:0.8rem;color:#4a7fa5;font-weight:600;text-transform:uppercase;letter-spacing:0.8px;margin-bottom:6px;'>Score Distribution + Tier Thresholds</p>", unsafe_allow_html=True)
        st.plotly_chart(render_score_histogram(view_df), use_container_width=True, config={'displayModeBar': False})
    with ch3:
        st.markdown("<p style='font-size:0.8rem;color:#4a7fa5;font-weight:600;text-transform:uppercase;letter-spacing:0.8px;margin-bottom:6px;'>Avg Fit Index by Vertical</p>", unsafe_allow_html=True)
        st.plotly_chart(render_industry_bar(view_df), use_container_width=True, config={'displayModeBar': False})

    # Inline insight
    if not view_df.empty:
        top_ind = view_df.groupby('Industry')['Fit_Index'].mean().idxmax()
        top_ind_score = view_df.groupby('Industry')['Fit_Index'].mean().max()
        st.markdown(f"""
        <div class="insight-box green">
            🔍 <b>Scoring Insight:</b> <b>{top_ind}</b> is the highest-scoring vertical 
            with an average Fit Index of <b>{top_ind_score:.1f}</b> — driven by elevated ESG commitment 
            and strong CSR platform procurement history. Prioritize AE outreach here for fastest pipeline velocity.
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # ════════════════════════════════════════════════════════════════════════
    #  SECTION 1 — TOP 25 PROSPECT RANKINGS
    # ════════════════════════════════════════════════════════════════════════

    st.markdown(f"""
    <div class="section-header">
        <span class="section-title">🏆 Top 25 US Expansion Targets</span>
        <span class="section-pill">RANKED BY FIT INDEX</span>
    </div>
    <div class="section-desc">
        Dynamically ranked by Goodera Fit Index. 
        <b style='color:#fbd38d'>🥇 Tier 1 (≥85)</b> accounts represent immediate outreach priorities.
        Click column headers to re-sort. Download the full ranked list below.
    </div>
    """, unsafe_allow_html=True)

    if top_25_df.empty:
        st.warning("⚠️  No prospects match the current filter configuration. Adjust sidebar filters to expand the view.")
        return

    # ── Table Formatting ─────────────────────────────────────────────────────
    rank_df = top_25_df[[
        'Company', 'Industry', 'City', 'Employees_FMT',
        'CSR_Budget_FMT', 'ESG_Base', 'Fit_Index', 'Hub_Flag', 'Tier'
    ]].copy()

    rank_df.index = rank_df.index + 1   # 1-indexed ranks
    rank_df.index.name = "Rank"

    rank_df.columns = [
        'Company', 'Industry', 'HQ City', 'Headcount',
        'Est. CSR Budget', 'ESG Score', 'Fit Index', 'Hub Status', 'Prospect Tier'
    ]

    styled = (
        rank_df.style
        .background_gradient(subset=['Fit Index'], cmap='YlGn', vmin=0, vmax=100)
        .background_gradient(subset=['ESG Score'],  cmap='Blues', vmin=60, vmax=100)
        .set_properties(**{
            'font-size': '13px',
            'font-family': 'DM Sans, sans-serif',
        })
        .format({'Fit Index': '{:.1f}', 'ESG Score': '{:.0f}'})
    )

    st.dataframe(styled, use_container_width=True, height=450)

    # ── Download Button ───────────────────────────────────────────────────────
    col_dl, col_info = st.columns([2, 3])
    with col_dl:
        csv_payload = top_25_df[[
            'Company', 'Industry', 'City', 'Employees', 'Est_CSR_Budget_M',
            'ESG_Base', 'Fit_Index', 'Hub_Flag', 'Tier'
        ]].to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥  Export Top 25 Ranked Prospects (CSV)",
            data=csv_payload,
            file_name=f"goodera_top25_prospects_{datetime.now().strftime('%Y%m%d')}.csv",
            mime='text/csv',
        )
    with col_info:
        st.markdown(f"""
        <div class="insight-box amber">
            ⚡ <b>{tier1_count} Tier-1 accounts</b> (Fit Index ≥85) identified in current filter view. 
            Combined addressable headcount: <b>{total_addressable_emp:,}</b> employees. 
            Estimated pipeline value: <b>${total_csr_budget}M</b> in CSR budget.
        </div>
        """, unsafe_allow_html=True)

    st.divider()

    # ════════════════════════════════════════════════════════════════════════
    #  SECTION 2 — GEOGRAPHIC INTELLIGENCE MAP
    # ════════════════════════════════════════════════════════════════════════

    st.markdown("""
    <div class="section-header">
        <span class="section-title">🗺️ Geographic Intelligence Map</span>
        <span class="section-pill">US COVERAGE ANALYSIS</span>
    </div>
    <div class="section-desc">
        Interactive geo-scatter of Top 25 prospects. 
        <b>Bubble size</b> = total corporate headcount (addressable user base).
        <b>Color</b> = Goodera Fit Index (Viridis scale: purple → yellow = low → high).
        Hover any bubble for full firmographic and scoring detail.
    </div>
    """, unsafe_allow_html=True)

    st.plotly_chart(render_geo_map(top_25_df), use_container_width=True,
                    config={'displayModeBar': True, 'displaylogo': False,
                            'modeBarButtonsToRemove': ['lasso2d', 'select2d']})

    # Hub concentration insight
    hub_top25 = top_25_df[top_25_df['City'].isin(TIER_1_HUBS)]
    hub_pct = len(hub_top25) / len(top_25_df) * 100 if len(top_25_df) > 0 else 0
    st.markdown(f"""
    <div class="insight-box">
        📍 <b>Hub Concentration:</b> {hub_pct:.0f}% of Top 25 targets 
        ({len(hub_top25)} companies) are headquartered in Tier-1 hubs — validating 
        concentrated GTM motion in SF Bay Area, New York, Chicago, Seattle, and Boston. 
        Remaining {len(top_25_df) - len(hub_top25)} secondary-market accounts represent 
        opportunistic pipeline.
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # ════════════════════════════════════════════════════════════════════════
    #  SECTION 3 — ESG × EMPLOYEE SCALE QUADRANT ANALYSIS
    # ════════════════════════════════════════════════════════════════════════

    st.markdown("""
    <div class="section-header">
        <span class="section-title">🔬 ESG Commitment × Employee Scale Quadrant</span>
        <span class="section-pill">STRATEGIC SEGMENTATION</span>
    </div>
    <div class="section-desc">
        Two-axis prospect segmentation revealing account archetypes.
        Bubble size = Fit Index score. 
        <b>Top-right quadrant</b> (high ESG + large headcount) = ideal "Land & Expand" accounts.
        Colored by industry vertical.
    </div>
    """, unsafe_allow_html=True)

    st.plotly_chart(render_esge_scatter(top_25_df), use_container_width=True,
                    config={'displayModeBar': False})

    # ════════════════════════════════════════════════════════════════════════
    #  FOOTER
    # ════════════════════════════════════════════════════════════════════════

    st.markdown(f"""
    <div class="app-footer">
        GOODERA PROSPECT INTELLIGENCE MAP · v2.0 · Built with Streamlit + Plotly &nbsp;|&nbsp;
        Scoring Model: Weighted Multi-Pillar Fit Index &nbsp;|&nbsp;
        Data as of {datetime.now().strftime('%B %Y')} &nbsp;|&nbsp;
        Portfolio Project — BITS Pilani Dual Degree
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    main()