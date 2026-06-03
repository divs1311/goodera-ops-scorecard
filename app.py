"""
Goodera Operations & Event Quality Scorecard
=============================================
Production-grade Streamlit application for real-time remote execution monitoring,
event quality quantification, automated operational playbook generation,
and vendor intelligence scoring.

Author   : Built for Founder's Office / Category PM role
Stack    : Streamlit · Plotly · Pandas · Python 3.11+
Deploy   : streamlit run goodera_scorecard.py
"""
from __future__ import annotations

import csv
import io
import json
import math
from dataclasses import dataclass, field
from datetime import datetime, date
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG  (must be first Streamlit call)
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Goodera · Ops Scorecard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://www.goodera.com",
        "Report a bug": None,
        "About": "Goodera Operations & Event Quality Intelligence Platform v2.0",
    },
)

# ─────────────────────────────────────────────────────────────────────────────
# DESIGN SYSTEM  —  dark command-centre aesthetic
# ─────────────────────────────────────────────────────────────────────────────
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=IBM+Plex+Mono:wght@400;600&family=Instrument+Sans:wght@300;400;500;600&display=swap');

/* ── TOKENS ────────────────────────────────────────── */
:root {
    --bg0:          #080c10;
    --bg1:          #0d1219;
    --bg2:          #131a24;
    --bg3:          #1a2232;
    --border:       rgba(255,255,255,0.07);
    --border-hi:    rgba(255,255,255,0.14);

    --g:            #05e89b;   /* green */
    --g-dim:        rgba(5,232,155,0.12);
    --g-glow:       rgba(5,232,155,0.25);
    --a:            #fbbf2a;   /* amber */
    --a-dim:        rgba(251,191,42,0.10);
    --r:            #f04f6a;   /* red */
    --r-dim:        rgba(240,79,106,0.10);
    --b:            #3d9cf5;   /* blue */
    --b-dim:        rgba(61,156,245,0.10);

    --text:         #dde6ef;
    --text-2:       #9ba8b5;
    --text-3:       #5e6e7f;

    --mono:         'IBM Plex Mono', monospace;
    --display:      'Syne', sans-serif;
    --body:         'Instrument Sans', sans-serif;

    --r8:           8px;
    --r12:          12px;
    --r16:          16px;
}

/* ── GLOBAL RESET ───────────────────────────────────── */
html, body, .stApp,
[class*="css"], [data-testid="stAppViewContainer"] {
    background-color: var(--bg0) !important;
    color: var(--text) !important;
    font-family: var(--body) !important;
}
[data-testid="stSidebar"] {
    background: var(--bg1) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stHeader"] { background: transparent !important; }

/* ── TYPOGRAPHY ─────────────────────────────────────── */
h1, h2, h3, h4 {
    font-family: var(--display) !important;
    color: var(--text) !important;
    letter-spacing: -0.02em !important;
}
.stMarkdown p { color: var(--text) !important; }

/* ── CARD-TAB NAV: hide button label, keep full-width click ── */
[data-testid="stButton"] button {
    position: relative;
}
/* The three nav buttons get their label text hidden via colour = transparent */
/* and the card HTML sits above via negative margin trick */
div[data-testid="column"] [data-testid="stButton"] button {
    opacity: 0 !important;
    margin-top: -3.8rem !important;
    height: 3.8rem !important;
    background: transparent !important;
    border: none !important;
    cursor: pointer !important;
    position: relative !important;
    z-index: 10 !important;
    width: 100% !important;
    box-shadow: none !important;
}

/* ── TABS ───────────────────────────────────────────── */
[data-testid="stTabs"] [data-baseweb="tab-list"] {
    background: var(--bg2) !important;
    border-radius: var(--r8) !important;
    padding: 4px !important;
    gap: 2px !important;
    border: 1px solid var(--border) !important;
}
[data-testid="stTabs"] [data-baseweb="tab"] {
    background: transparent !important;
    color: var(--text-2) !important;
    font-family: var(--mono) !important;
    font-size: 0.75rem !important;
    letter-spacing: 0.08em !important;
    border-radius: 6px !important;
    transition: all 0.18s !important;
}
[data-testid="stTabs"] [aria-selected="true"] {
    background: var(--bg3) !important;
    color: var(--g) !important;
    border: 1px solid var(--border-hi) !important;
}
[data-testid="stTabs"] [data-baseweb="tab-highlight"] {
    display: none !important;
}

/* ── SLIDERS ────────────────────────────────────────── */
[data-testid="stSlider"] [data-baseweb="slider"] [role="slider"] {
    background: var(--g) !important;
    border: none !important;
    box-shadow: 0 0 8px var(--g-glow) !important;
}
[data-testid="stSlider"] [data-baseweb="slider"] [data-testid="stSliderTrackFill"] {
    background: var(--g) !important;
}

/* ── INPUTS ─────────────────────────────────────────── */
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stSelectbox"] div[data-baseweb="select"] {
    background: var(--bg2) !important;
    border: 1px solid var(--border-hi) !important;
    border-radius: var(--r8) !important;
    color: var(--text) !important;
    font-family: var(--body) !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stNumberInput"] input:focus {
    border-color: var(--g) !important;
    box-shadow: 0 0 0 2px var(--g-dim) !important;
}

/* ── BUTTONS ─────────────────────────────────────────── */
[data-testid="stDownloadButton"] button,
[data-testid="stButton"] button {
    background: var(--g) !important;
    color: #000 !important;
    font-family: var(--mono) !important;
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    letter-spacing: 0.08em !important;
    border: none !important;
    border-radius: var(--r8) !important;
    transition: opacity 0.15s !important;
}
[data-testid="stDownloadButton"] button:hover,
[data-testid="stButton"] button:hover {
    opacity: 0.85 !important;
}

/* ── ALERTS ─────────────────────────────────────────── */
[data-testid="stAlert"] {
    background: var(--r-dim) !important;
    border: 1px solid var(--r) !important;
    border-radius: var(--r8) !important;
}
[data-testid="stInfo"] {
    background: var(--b-dim) !important;
    border: 1px solid var(--b) !important;
    border-radius: var(--r8) !important;
}
[data-testid="stSuccess"] {
    background: var(--g-dim) !important;
    border: 1px solid var(--g) !important;
    border-radius: var(--r8) !important;
}

/* ── COMPONENT CLASSES ──────────────────────────────── */

/* Score hero panel */
.score-panel {
    background: linear-gradient(135deg, var(--bg2) 0%, var(--bg3) 100%);
    border: 1px solid var(--border-hi);
    border-radius: var(--r16);
    padding: 2rem 2.2rem 1.6rem;
    position: relative;
    overflow: hidden;
}
.score-panel::before {
    content: '';
    position: absolute;
    inset: 0;
    background: radial-gradient(ellipse 80% 60% at 80% 20%, var(--g-glow), transparent);
    pointer-events: none;
}
.score-hero {
    font-family: var(--display);
    font-size: 6.5rem;
    font-weight: 800;
    line-height: 0.9;
    letter-spacing: -0.05em;
}
.score-grade {
    font-family: var(--mono);
    font-size: 0.85rem;
    letter-spacing: 0.1em;
    margin-top: 0.5rem;
}
.score-meta {
    font-family: var(--mono);
    font-size: 0.68rem;
    letter-spacing: 0.08em;
    color: var(--text-3);
    text-transform: uppercase;
    margin-top: 0.3rem;
}

/* Dimension pill row */
.dim-pill {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: var(--r8);
    padding: 0.65rem 1rem;
    margin: 0.35rem 0;
    transition: border-color 0.15s;
}
.dim-pill:hover { border-color: var(--border-hi); }
.dim-pill-left  { display: flex; align-items: center; gap: 0.6rem; }
.dim-pill-icon  { font-size: 1rem; }
.dim-pill-name  { font-size: 0.82rem; font-weight: 500; color: var(--text); }
.dim-pill-sub   { font-family: var(--mono); font-size: 0.65rem; color: var(--text-3); }
.dim-pill-score { font-family: var(--mono); font-size: 0.78rem; font-weight: 600; }
.dim-pill-bar-wrap { width: 80px; height: 4px; background: var(--bg3); border-radius: 2px; margin-top: 2px; }
.dim-pill-bar { height: 4px; border-radius: 2px; }

/* Playbook card */
.playbook-wrap {
    background: var(--bg2);
    border: 1px solid rgba(240,79,106,0.25);
    border-radius: var(--r12);
    padding: 1.4rem 1.6rem;
    margin-top: 1.2rem;
}
.playbook-title {
    font-family: var(--display);
    font-size: 1.1rem;
    font-weight: 700;
    color: var(--r);
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 0.5rem;
}
.playbook-row {
    background: var(--bg3);
    border: 1px solid var(--border);
    border-radius: var(--r8);
    padding: 1rem 1.2rem;
    margin: 0.5rem 0;
}
.playbook-idx {
    font-family: var(--mono);
    font-size: 0.65rem;
    letter-spacing: 0.12em;
    color: var(--r);
    text-transform: uppercase;
    margin-bottom: 0.3rem;
}
.playbook-dim   { font-family: var(--display); font-size: 0.95rem; font-weight: 700; }
.playbook-label { font-family: var(--mono); font-size: 0.65rem; color: var(--text-3); letter-spacing: 0.1em; text-transform: uppercase; }
.playbook-val   { font-size: 0.82rem; color: var(--text-2); margin-top: 0.15rem; line-height: 1.5; }
.chip {
    display: inline-block;
    font-family: var(--mono);
    font-size: 0.63rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 0.2rem 0.5rem;
    border-radius: 4px;
    margin-right: 0.3rem;
}
.chip-red   { background: var(--r-dim); color: var(--r); border: 1px solid rgba(240,79,106,0.3); }
.chip-amber { background: var(--a-dim); color: var(--a); border: 1px solid rgba(251,191,42,0.3); }
.chip-green { background: var(--g-dim); color: var(--g); border: 1px solid rgba(5,232,155,0.3); }

/* Vendor cards */
.vendor-card {
    background: var(--bg2);
    border: 1px solid var(--border);
    border-radius: var(--r12);
    padding: 1rem 1.2rem;
    position: relative;
    transition: border-color 0.15s;
}
.vendor-card.preferred {
    border-color: var(--g);
    box-shadow: 0 0 0 1px var(--g-dim), 0 4px 20px var(--g-dim);
}
.pref-badge {
    position: absolute;
    top: -1px; right: 12px;
    background: var(--g);
    color: #000;
    font-family: var(--mono);
    font-size: 0.6rem;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    padding: 0.2rem 0.55rem;
    border-radius: 0 0 6px 6px;
}
.vendor-name  { font-family: var(--display); font-size: 1rem; font-weight: 700; }
.vendor-score { font-family: var(--mono); font-size: 1.6rem; font-weight: 600; }
.vendor-stat-label { font-family: var(--mono); font-size: 0.6rem; color: var(--text-3); text-transform: uppercase; letter-spacing: 0.1em; }
.vendor-stat-val   { font-family: var(--mono); font-size: 0.82rem; font-weight: 600; color: var(--text); }

/* Mini metric chips */
.metric-grid { display: flex; gap: 0.6rem; flex-wrap: wrap; margin-top: 0.8rem; }
.metric-chip {
    background: var(--bg3);
    border: 1px solid var(--border);
    border-radius: var(--r8);
    padding: 0.5rem 0.85rem;
    min-width: 90px;
}
.metric-chip-val   { font-family: var(--mono); font-size: 1.1rem; font-weight: 600; }
.metric-chip-label { font-family: var(--mono); font-size: 0.62rem; color: var(--text-3); text-transform: uppercase; letter-spacing: 0.08em; }

/* Section label */
.section-label {
    font-family: var(--mono);
    font-size: 0.65rem;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: var(--text-3);
    border-bottom: 1px solid var(--border);
    padding-bottom: 0.4rem;
    margin-bottom: 1rem;
}

/* Trend arrow */
.trend-up   { color: var(--g); }
.trend-down { color: var(--r); }
.trend-flat { color: var(--a); }

/* Sidebar overrides */
.sidebar-title {
    font-family: var(--display);
    font-size: 1.3rem;
    font-weight: 800;
    letter-spacing: -0.02em;
}
.sidebar-sub {
    font-family: var(--mono);
    font-size: 0.65rem;
    color: var(--text-3);
    letter-spacing: 0.08em;
    text-transform: uppercase;
}

/* History table */
.history-table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
.history-table th {
    background: var(--bg3);
    font-family: var(--mono);
    font-size: 0.65rem;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: var(--a);
    padding: 0.55rem 0.8rem;
    border-bottom: 1px solid var(--border);
    text-align: left;
}
.history-table td {
    padding: 0.55rem 0.8rem;
    border-bottom: 1px solid var(--border);
    color: var(--text-2);
    vertical-align: middle;
}
.history-table tr:hover td { background: var(--bg2); }

/* ── SCROLLBAR ───────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--bg1); }
::-webkit-scrollbar-thumb { background: var(--bg3); border-radius: 3px; }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────
DIMENSIONS: dict[str, float] = {
    "logistics":   0.20,
    "host":        0.25,
    "volunteer":   0.25,
    "impact":      0.20,
    "post_event":  0.10,
}
DIMENSION_LABELS: dict[str, str] = {
    "logistics":   "Logistics & Setup",
    "host":        "Host Quality",
    "volunteer":   "Volunteer Engagement",
    "impact":      "Impact Delivery",
    "post_event":  "Post-Event Comms",
}
DIMENSION_ICONS: dict[str, str] = {
    "logistics":   "🚛",
    "host":        "🎤",
    "volunteer":   "🙋",
    "impact":      "📦",
    "post_event":  "📬",
}
DIMENSION_DESC: dict[str, str] = {
    "logistics":   "Venue setup, material delivery, tech infra",
    "host":        "Facilitation quality, crowd management",
    "volunteer":   "Orientation, task clarity, engagement loops",
    "impact":      "Output targets, tally accuracy, beneficiary reach",
    "post_event":  "Survey dispatch, debrief, impact report",
}

RED_ZONE_THRESHOLD  = 0.60
AMBER_ZONE_THRESHOLD = 0.80
MAX_RAW = 100.0

EVENT_TYPES = [
    "Pack-a-Kit", "Plantation Drive", "Beach Cleanup", "Food Drive",
    "Skill Training", "School Renovation", "Blood Donation Camp",
    "Awareness Campaign", "Marathon / Walkathon", "Other"
]

GRADE_CONFIG: dict[str, dict] = {
    "A+": {"colour": "#05e89b", "label": "Exceptional", "emoji": "🏆"},
    "A":  {"colour": "#05e89b", "label": "Strong",      "emoji": "✅"},
    "B":  {"colour": "#fbbf2a", "label": "Good",        "emoji": "🟡"},
    "C":  {"colour": "#f5873a", "label": "Average",     "emoji": "⚠️"},
    "D":  {"colour": "#f04f6a", "label": "At Risk",     "emoji": "🚨"},
}

# ─────────────────────────────────────────────────────────────────────────────
# DATA CLASSES
# ─────────────────────────────────────────────────────────────────────────────
@dataclass
class DimensionScore:
    key:             str
    label:           str
    raw_score:       float
    weight:          float
    weighted_score:  float = 0.0
    max_possible:    float = 0.0
    pct_of_max:      float = 0.0
    zone:            str   = "green"   # green | amber | red

    def __post_init__(self) -> None:
        self.max_possible   = self.weight * MAX_RAW
        self.weighted_score = (self.raw_score / MAX_RAW) * self.max_possible
        self.pct_of_max     = self.weighted_score / self.max_possible if self.max_possible else 0.0
        if   self.pct_of_max < RED_ZONE_THRESHOLD:   self.zone = "red"
        elif self.pct_of_max < AMBER_ZONE_THRESHOLD:  self.zone = "amber"
        else:                                          self.zone = "green"

    @property
    def is_red_zone(self) -> bool: return self.zone == "red"


@dataclass
class EventScorecard:
    event_name:   str
    event_date:   str
    location:     str
    event_type:   str
    headcount:    int
    dimensions:   list[DimensionScore]
    total_score:  float = 0.0
    grade_key:    str   = ""
    red_zones:    list[DimensionScore] = field(default_factory=list)
    amber_zones:  list[DimensionScore] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.total_score = sum(d.weighted_score for d in self.dimensions)
        self.red_zones   = [d for d in self.dimensions if d.zone == "red"]
        self.amber_zones = [d for d in self.dimensions if d.zone == "amber"]
        self.grade_key   = _score_to_grade_key(self.total_score)

    @property
    def grade_cfg(self) -> dict: return GRADE_CONFIG[self.grade_key]

    @property
    def grade_label(self) -> str:
        return f"{self.grade_cfg['emoji']}  {self.grade_key}  ·  {self.grade_cfg['label']}"


@dataclass
class Vendor:
    name:             str
    turnaround_days:  float
    cost_efficiency:  float
    reliability_pct:  float
    region:           str   = "All India"
    notes:            str   = ""
    composite_score:  float = 0.0
    is_preferred:     bool  = False
    tier:             str   = ""   # Tier 1 / Tier 2 / Tier 3

# ─────────────────────────────────────────────────────────────────────────────
# CORE LOGIC
# ─────────────────────────────────────────────────────────────────────────────
def _score_to_grade_key(score: float) -> str:
    if score >= 90: return "A+"
    if score >= 80: return "A"
    if score >= 70: return "B"
    if score >= 60: return "C"
    return "D"

def _score_colour(score: float) -> str:
    if score >= 75: return "#05e89b"
    if score >= 60: return "#fbbf2a"
    return "#f04f6a"

def _zone_colour(zone: str) -> str:
    return {"green": "#05e89b", "amber": "#fbbf2a", "red": "#f04f6a"}.get(zone, "#9ba8b5")

def _normalise(value: float, lo: float, hi: float) -> float:
    return (value - lo) / (hi - lo) if hi != lo else 0.5

def compute_vendor_scores(vendors: list[Vendor]) -> list[Vendor]:
    if len(vendors) < 2:
        if vendors:
            vendors[0].composite_score = 1.0
            vendors[0].is_preferred    = True
            vendors[0].tier            = "Tier 1"
        return vendors

    reliabilities = [v.reliability_pct  for v in vendors]
    costs         = [v.cost_efficiency  for v in vendors]
    turnarounds   = [v.turnaround_days  for v in vendors]
    r_lo, r_hi    = min(reliabilities),  max(reliabilities)
    c_lo, c_hi    = min(costs),          max(costs)
    t_lo, t_hi    = min(turnarounds),    max(turnarounds)

    for v in vendors:
        r_n  = _normalise(v.reliability_pct,               r_lo, r_hi)
        c_n  = _normalise(v.cost_efficiency,               c_lo, c_hi)
        it_n = _normalise(t_hi - v.turnaround_days,        0,    t_hi - t_lo) if t_hi != t_lo else 0.5
        v.composite_score = round(r_n * 0.40 + c_n * 0.35 + it_n * 0.25, 4)

    ranked = sorted(vendors, key=lambda v: v.composite_score, reverse=True)
    total  = len(ranked)
    for i, v in enumerate(ranked):
        v.is_preferred = (i == 0)
        if   i < total * 0.33: v.tier = "Tier 1"
        elif i < total * 0.66: v.tier = "Tier 2"
        else:                   v.tier = "Tier 3"
    return vendors


PLAYBOOK_CATALOGUE: dict[str, dict[str, str]] = {
    "logistics": {
        "dimension":   "Logistics & Setup",
        "signal":      "Material delivery delay / venue not ready at T-0",
        "root_causes": "Procurement lead time underestimated; vendor SLA breach; last-mile logistics failure",
        "immediate":   "① Activate backup kit buffer (standard: 15% buffer stock).\n② Call vendor escalation point immediately.\n③ Reroute from nearest fulfillment hub.",
        "systemic":    "Enforce T-5 day delivery SLA with penalty clause. Build a regional buffer inventory playbook.",
        "owner":       "Central Logistics Team",
        "kpi":         "Kit delivery by T-2 | Setup completion by T-1 hr",
        "priority":    "P1",
    },
    "host": {
        "dimension":   "Host Quality",
        "signal":      "Low crowd energy / icebreaker failure / timeline drift",
        "root_causes": "Host not briefed on event arc; no run-of-show document; over-reliance on improvisation",
        "immediate":   "① Co-facilitate with CSR coordinator immediately.\n② Distribute printed run-of-show to all leads.\n③ Inject energy break / team activity.",
        "systemic":    "Mandatory host briefing call 48 hrs pre-event. Score host on micro-criteria post every event.",
        "owner":       "Program Delivery Team",
        "kpi":         "Volunteer NPS ≥ 75 | Timeline adherence ≥ 90%",
        "priority":    "P1",
    },
    "volunteer": {
        "dimension":   "Volunteer Engagement",
        "signal":      "Volunteers idle / confused about roles / low energy mid-event",
        "root_causes": "Insufficient pre-event orientation; task ambiguity; no recognition loops",
        "immediate":   "① Redistribute role cards on the spot.\n② Announce a mid-event milestone celebration.\n③ Assign team leads to each pod.",
        "systemic":    "Share digital role cards 72 hrs prior. Implement live tally visibility. Add micro-recognition at 25/50/75% milestones.",
        "owner":       "Volunteer Success Team",
        "kpi":         "Role clarity score ≥ 85% | Active participation rate ≥ 90%",
        "priority":    "P1",
    },
    "impact": {
        "dimension":   "Impact Delivery",
        "signal":      "Output units below target at T+1 hr check-in",
        "root_causes": "Targets set without historical baseline; material shortage; workflow bottleneck at packaging station",
        "immediate":   "① Recalibrate live target based on current pace.\n② Deploy real-time tally tracker.\n③ Merge underperforming stations.",
        "systemic":    "Build a per-event-type capacity model (volunteers × minutes → units). Lock targets 7 days prior.",
        "owner":       "Category / Impact Team",
        "kpi":         "Target achievement ≥ 95% | Zero material stockout",
        "priority":    "P2",
    },
    "post_event": {
        "dimension":   "Post-Event Comms",
        "signal":      "Survey response rate < 40% | No impact report within 72 hrs",
        "root_causes": "Survey link not sent within golden window (2 hrs post-event); debrief not scheduled; impact numbers not consolidated",
        "immediate":   "① Send QR-code survey link immediately.\n② Book stakeholder debrief within 24 hrs.\n③ Pull photo evidence pack.",
        "systemic":    "Automate post-event survey via WhatsApp + email at T+30 min. Template impact report in 4-hr turnaround SLA.",
        "owner":       "Client Success & Comms Team",
        "kpi":         "Survey response ≥ 70% | Impact report within 72 hrs",
        "priority":    "P2",
    },
}

def generate_playbook_html(red_zones: list[DimensionScore]) -> str:
    if not red_zones:
        return ""
    rows = ""
    for i, dim in enumerate(red_zones, 1):
        cat  = PLAYBOOK_CATALOGUE.get(dim.key, {})
        p    = cat.get("priority", "P2")
        chip = f'<span class="chip chip-red">{p}</span>'
        rows += f"""
        <div class="playbook-row">
            <div class="playbook-idx">{chip} Issue #{i} · {cat.get('dimension', dim.label)}</div>
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:1rem; margin-top:0.6rem;">
                <div>
                    <div class="playbook-label">Signal Detected</div>
                    <div class="playbook-val">{cat.get('signal','—')}</div>
                </div>
                <div>
                    <div class="playbook-label">Root Cause Hypothesis</div>
                    <div class="playbook-val">{cat.get('root_causes','—')}</div>
                </div>
                <div>
                    <div class="playbook-label">🔥 Immediate Fix</div>
                    <div class="playbook-val" style="white-space:pre-line;">{cat.get('immediate','—')}</div>
                </div>
                <div>
                    <div class="playbook-label">🛠 Systemic Fix</div>
                    <div class="playbook-val">{cat.get('systemic','—')}</div>
                </div>
            </div>
            <div style="margin-top:0.7rem; display:flex; gap:1rem;">
                <div>
                    <span class="playbook-label">Owner: </span>
                    <span class="playbook-val">{cat.get('owner','Central Ops')}</span>
                </div>
                <div>
                    <span class="playbook-label">KPI Gate: </span>
                    <span class="playbook-val">{cat.get('kpi','—')}</span>
                </div>
            </div>
        </div>"""
    return f"""
    <div class="playbook-wrap">
        <div class="playbook-title">🚨 Automated Ops Playbook — {len(red_zones)} Red Zone(s) Detected</div>
        {rows}
    </div>"""

def generate_playbook_text(red_zones: list[DimensionScore]) -> str:
    if not red_zones:
        return "No red zones detected — all dimensions above threshold."
    lines = ["AUTOMATED OPS PLAYBOOK", "=" * 60]
    for i, dim in enumerate(red_zones, 1):
        cat = PLAYBOOK_CATALOGUE.get(dim.key, {})
        lines += [
            f"\n[ISSUE #{i}] {cat.get('dimension', dim.label)}  |  Priority: {cat.get('priority','P2')}",
            f"  Signal       : {cat.get('signal','')}",
            f"  Root Cause   : {cat.get('root_causes','')}",
            f"  Immediate Fix: {cat.get('immediate','').replace(chr(10), ' | ')}",
            f"  Systemic Fix : {cat.get('systemic','')}",
            f"  Owner        : {cat.get('owner','')}",
            f"  KPI Gate     : {cat.get('kpi','')}",
        ]
    return "\n".join(lines)

# ─────────────────────────────────────────────────────────────────────────────
# VISUALIZATIONS
# ─────────────────────────────────────────────────────────────────────────────
PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="IBM Plex Mono, monospace", color="#9ba8b5", size=11),
    margin=dict(l=10, r=10, t=36, b=10),
    legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=10)),
)

def build_radar(dimensions: list[DimensionScore]) -> go.Figure:
    labels  = [f"{DIMENSION_ICONS[d.key]} {d.label}" for d in dimensions]
    actuals = [d.raw_score for d in dimensions]
    target  = [75.0] * len(dimensions)

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=target + [target[0]], theta=labels + [labels[0]],
        mode="lines", name="Target  75",
        line=dict(color="#fbbf2a", width=1.5, dash="dot"),
    ))
    fig.add_trace(go.Scatterpolar(
        r=actuals + [actuals[0]], theta=labels + [labels[0]],
        mode="lines+markers", name="Event Score", fill="toself",
        line=dict(color="#05e89b", width=2.5),
        marker=dict(size=7, color="#05e89b"),
        fillcolor="rgba(5,232,155,0.10)",
    ))
    fig.update_layout(
        **PLOT_LAYOUT,
        polar=dict(
            bgcolor="rgba(19,26,36,0.8)",
            radialaxis=dict(visible=True, range=[0, 100], gridcolor="#1a2232", linecolor="#1a2232", tickfont=dict(size=9)),
            angularaxis=dict(gridcolor="#1a2232", linecolor="#1a2232"),
        ),
        title=dict(text="Performance Radar", font=dict(family="Syne, sans-serif", size=14, color="#dde6ef")),
    )
    return fig

def build_dimension_bar(dimensions: list[DimensionScore]) -> go.Figure:
    labels    = [f"{DIMENSION_ICONS[d.key]}  {d.label}" for d in dimensions]
    actuals   = [round(d.weighted_score, 2)  for d in dimensions]
    max_pts   = [round(d.max_possible,   2)  for d in dimensions]
    bar_cols  = [_zone_colour(d.zone)        for d in dimensions]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Max Points", y=labels, x=max_pts, orientation="h",
        marker=dict(color="rgba(255,255,255,0.04)", line=dict(color="#1a2232", width=1)),
    ))
    fig.add_trace(go.Bar(
        name="Weighted Score", y=labels, x=actuals, orientation="h",
        marker=dict(color=bar_cols),
        text=[f"{v:.1f} / {m:.1f}" for v, m in zip(actuals, max_pts)],
        textposition="outside",
        textfont=dict(family="IBM Plex Mono, monospace", size=10),
    ))
    fig.update_layout(
        **PLOT_LAYOUT,
        barmode="overlay",
        xaxis=dict(title="Points", range=[0, 32], gridcolor="#1a2232", zeroline=False),
        yaxis=dict(showgrid=False),
        title=dict(text="Weighted Breakdown", font=dict(family="Syne, sans-serif", size=14, color="#dde6ef")),
    )
    return fig

def build_gauge(score: float, grade_colour: str) -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number=dict(font=dict(family="Syne, sans-serif", size=40, color=grade_colour), suffix=" pts"),
        gauge=dict(
            axis=dict(range=[0, 100], tickcolor="#5e6e7f", tickfont=dict(size=9)),
            bar=dict(color=grade_colour, thickness=0.25),
            bgcolor="rgba(0,0,0,0)",
            bordercolor="rgba(0,0,0,0)",
            steps=[
                dict(range=[0,  60], color="rgba(240,79,106,0.12)"),
                dict(range=[60, 80], color="rgba(251,191,42,0.10)"),
                dict(range=[80,100], color="rgba(5,232,155,0.08)"),
            ],
            threshold=dict(line=dict(color="#fbbf2a", width=2), thickness=0.7, value=75),
        ),
    ))
    fig.update_layout(
        **PLOT_LAYOUT,
        height=220,
        title=dict(text="Total Score Gauge", font=dict(family="Syne, sans-serif", size=13, color="#dde6ef")),
    )
    return fig

def build_vendor_chart(vendors: list[Vendor]) -> go.Figure:
    sv     = sorted(vendors, key=lambda v: v.composite_score, reverse=True)
    names  = [v.name for v in sv]
    scores = [round(v.composite_score * 100, 1) for v in sv]
    cols   = ["#05e89b" if v.is_preferred else ("#fbbf2a" if v.tier == "Tier 2" else "#3d9cf5") for v in sv]

    fig = go.Figure(go.Bar(
        x=scores, y=names, orientation="h",
        marker=dict(color=cols, line=dict(color="rgba(0,0,0,0)")),
        text=[f"{s:.1f}  [{v.tier}]" for s, v in zip(scores, sv)],
        textposition="outside",
        textfont=dict(family="IBM Plex Mono, monospace", size=10),
    ))
    fig.update_layout(
        **PLOT_LAYOUT,
        xaxis=dict(title="Composite Score", range=[0, 115], gridcolor="#1a2232", zeroline=False),
        yaxis=dict(showgrid=False, autorange="reversed"),
        title=dict(text="Vendor Intelligence Ranking", font=dict(family="Syne, sans-serif", size=14, color="#dde6ef")),
    )
    return fig

def build_spider_comparison(vendors: list[Vendor]) -> go.Figure:
    cats = ["Reliability", "Cost Efficiency", "Speed", "Composite"]
    fig  = go.Figure()
    t_lo, t_hi = min(v.turnaround_days for v in vendors), max(v.turnaround_days for v in vendors)

    for v in vendors:
        speed = (1 - _normalise(v.turnaround_days, t_lo, t_hi)) * 100 if t_hi != t_lo else 50.0
        vals  = [v.reliability_pct, v.cost_efficiency * 10, speed, v.composite_score * 100]
        fig.add_trace(go.Scatterpolar(
            r=vals + [vals[0]], theta=cats + [cats[0]],
            mode="lines+markers", name=v.name, fill="toself",
            fillcolor=f"rgba({_hex_to_rgb('#05e89b' if v.is_preferred else '#3d9cf5')},0.07)",
            line=dict(width=2),
        ))
    fig.update_layout(
        **PLOT_LAYOUT,
        polar=dict(
            bgcolor="rgba(19,26,36,0.8)",
            radialaxis=dict(visible=True, range=[0, 100], gridcolor="#1a2232"),
            angularaxis=dict(gridcolor="#1a2232"),
        ),
        title=dict(text="Vendor Comparison Radar", font=dict(family="Syne, sans-serif", size=14, color="#dde6ef")),
    )
    return fig

def _hex_to_rgb(hex_color: str) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"{r},{g},{b}"

# ─────────────────────────────────────────────────────────────────────────────
# EXPORT BUILDERS
# ─────────────────────────────────────────────────────────────────────────────
def export_scorecard_txt(sc: EventScorecard) -> str:
    sep = "─" * 62
    lines = [
        "  GOODERA OPERATIONS & EVENT QUALITY SCORECARD",
        f"  Generated : {datetime.now().strftime('%d %b %Y, %H:%M IST')}",
        sep,
        f"  Event     : {sc.event_name}",
        f"  Date      : {sc.event_date}  |  Location  : {sc.location}",
        f"  Type      : {sc.event_type}  |  Headcount : {sc.headcount}",
        "",
        f"  TOTAL SCORE : {sc.total_score:.1f} / 100",
        f"  GRADE       : {sc.grade_label}",
        f"  RED ZONES   : {len(sc.red_zones)}  |  AMBER ZONES : {len(sc.amber_zones)}",
        "",
        sep,
        f"  {'DIMENSION':<26} {'RAW':>5}  {'WEIGHTED':>9}  {'MAX':>5}  {'ZONE':>6}",
        f"  {sep}",
    ]
    for d in sc.dimensions:
        zone = d.zone.upper()
        lines.append(f"  {d.label:<26} {d.raw_score:>5.0f}  {d.weighted_score:>9.2f}  {d.max_possible:>5.1f}  {zone:>6}")
    lines += [
        "",
        sep,
        generate_playbook_text(sc.red_zones),
    ]
    return "\n".join(lines)

def export_scorecard_json(sc: EventScorecard) -> str:
    data = {
        "event": {
            "name": sc.event_name, "date": sc.event_date,
            "location": sc.location, "type": sc.event_type, "headcount": sc.headcount,
        },
        "scores": {
            "total": round(sc.total_score, 2),
            "grade": sc.grade_key,
            "dimensions": [
                {"key": d.key, "label": d.label, "raw": d.raw_score,
                 "weighted": round(d.weighted_score, 2), "zone": d.zone}
                for d in sc.dimensions
            ],
        },
        "red_zones":   [d.key for d in sc.red_zones],
        "amber_zones": [d.key for d in sc.amber_zones],
        "generated_at": datetime.now().isoformat(),
    }
    return json.dumps(data, indent=2)

def export_vendor_csv(vendors: list[Vendor]) -> str:
    out = io.StringIO()
    w   = csv.writer(out)
    w.writerow(["Rank", "Vendor", "Region", "Turnaround (days)", "Cost Efficiency (/10)",
                "Reliability (%)", "Composite Score", "Tier", "Preferred", "Notes"])
    for i, v in enumerate(sorted(vendors, key=lambda x: x.composite_score, reverse=True), 1):
        w.writerow([i, v.name, v.region, v.turnaround_days, v.cost_efficiency,
                    v.reliability_pct, round(v.composite_score, 4),
                    v.tier, "YES" if v.is_preferred else "", v.notes])
    return out.getvalue()

# ─────────────────────────────────────────────────────────────────────────────
# SESSION STATE INIT
# ─────────────────────────────────────────────────────────────────────────────
def _init_state() -> None:
    defaults: dict[str, Any] = {
        "event_name":       "Goodera CSR Pack-a-Kit Drive",
        "event_date":       datetime.today().strftime("%Y-%m-%d"),
        "location":         "Bengaluru",
        "event_type":       "Pack-a-Kit",
        "headcount":        120,
        "logistics_score":  72.0,
        "host_score":       80.0,
        "volunteer_score":  65.0,
        "impact_score":     55.0,
        "post_event_score": 45.0,
        "num_vendors":      4,
        "vendors": [
            {"name": "SwiftKit Co.",   "region": "South India", "turnaround": 2.5, "cost": 8.5, "reliability": 94.0, "notes": "Preferred last quarter"},
            {"name": "LogiServe",      "region": "Pan India",   "turnaround": 4.0, "cost": 7.2, "reliability": 87.0, "notes": "Good for large volumes"},
            {"name": "QuickPackers",   "region": "West India",  "turnaround": 3.0, "cost": 6.8, "reliability": 78.0, "notes": "Inconsistent on timing"},
            {"name": "ImpactBase",     "region": "North India", "turnaround": 5.5, "cost": 9.0, "reliability": 91.0, "notes": "Premium quality kits"},
        ],
        "history": [],
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
def render_sidebar() -> None:
    with st.sidebar:
        st.markdown(
            '<div class="sidebar-title">⚡ Goodera</div>'
            '<div class="sidebar-sub">Ops Intelligence Platform</div>',
            unsafe_allow_html=True,
        )
        st.divider()

        st.markdown('<div class="section-label">Event Details</div>', unsafe_allow_html=True)
        st.session_state["event_name"] = st.text_input(
            "Event Name", st.session_state["event_name"], placeholder="CSR Pack-a-Kit Drive"
        )
        col1, col2 = st.columns(2)
        with col1:
            st.session_state["event_date"] = st.text_input("Date", st.session_state["event_date"])
        with col2:
            st.session_state["headcount"] = st.number_input("Volunteers", 1, 5000, st.session_state["headcount"])

        st.session_state["location"] = st.text_input("Location", st.session_state["location"])
        st.session_state["event_type"] = st.selectbox(
            "Event Type", EVENT_TYPES,
            index=EVENT_TYPES.index(st.session_state["event_type"])
            if st.session_state["event_type"] in EVENT_TYPES else 0,
        )

        st.divider()
        st.markdown('<div class="section-label">Scoring Weights</div>', unsafe_allow_html=True)
        for k, label in DIMENSION_LABELS.items():
            st.caption(f"{DIMENSION_ICONS[k]}  {label}  ·  **{int(DIMENSIONS[k]*100)}%**")

        st.divider()
        st.markdown(
            '<div class="sidebar-sub" style="font-size:0.6rem;line-height:1.6;">'
            '🟢 GREEN  ≥ 80% of max pts<br>'
            '🟡 AMBER  60–79% of max pts<br>'
            '🔴 RED    &lt; 60% of max pts'
            '</div>',
            unsafe_allow_html=True,
        )

# ─────────────────────────────────────────────────────────────────────────────
# TAB 1 — EXECUTION SCORECARD
# ─────────────────────────────────────────────────────────────────────────────
def render_scorecard_tab() -> None:
    # ── Input sliders ──────────────────────────────────────────────────────
    st.markdown('<div class="section-label">Execution Dimension Scores  ·  Move sliders to reflect on-ground observations</div>', unsafe_allow_html=True)

    raw_scores: dict[str, float] = {}
    cols = st.columns(5)
    for i, (key, weight) in enumerate(DIMENSIONS.items()):
        with cols[i]:
            val = st.slider(
                f"{DIMENSION_ICONS[key]}  {DIMENSION_LABELS[key]}",
                min_value=0, max_value=100,
                value=int(st.session_state[f"{key}_score"]),
                step=5,
                key=f"sl_{key}",
                help=DIMENSION_DESC[key],
            )
            st.session_state[f"{key}_score"] = float(val)
            raw_scores[key] = float(val)

    # ── Build scorecard ─────────────────────────────────────────────────────
    dim_objects = [
        DimensionScore(key=k, label=DIMENSION_LABELS[k], raw_score=raw_scores[k], weight=DIMENSIONS[k])
        for k in DIMENSIONS
    ]
    sc = EventScorecard(
        event_name  = st.session_state["event_name"],
        event_date  = st.session_state["event_date"],
        location    = st.session_state["location"],
        event_type  = st.session_state["event_type"],
        headcount   = st.session_state["headcount"],
        dimensions  = dim_objects,
    )
    gc = sc.grade_cfg

    st.divider()

    # ── Hero + Dimension pills ───────────────────────────────────────────────
    hero_col, pills_col = st.columns([1, 1], gap="large")

    with hero_col:
        st.markdown(f"""
        <div class="score-panel">
            <div class="score-meta">{sc.event_type}  ·  {sc.location}  ·  {sc.event_date}</div>
            <div class="score-hero" style="color:{gc['colour']};">{sc.total_score:.1f}</div>
            <div class="score-grade" style="color:{gc['colour']};">{sc.grade_label}</div>
            <div class="metric-grid">
                <div class="metric-chip">
                    <div class="metric-chip-val" style="color:#f04f6a;">{len(sc.red_zones)}</div>
                    <div class="metric-chip-label">Red Zones</div>
                </div>
                <div class="metric-chip">
                    <div class="metric-chip-val" style="color:#fbbf2a;">{len(sc.amber_zones)}</div>
                    <div class="metric-chip-label">Amber Zones</div>
                </div>
                <div class="metric-chip">
                    <div class="metric-chip-val" style="color:#9ba8b5;">{sc.headcount}</div>
                    <div class="metric-chip-label">Volunteers</div>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with pills_col:
        st.markdown('<div class="section-label">Dimension Breakdown</div>', unsafe_allow_html=True)
        for d in dim_objects:
            zone_colour = _zone_colour(d.zone)
            bar_pct     = d.pct_of_max * 100
            st.markdown(f"""
            <div class="dim-pill">
                <div class="dim-pill-left">
                    <span class="dim-pill-icon">{DIMENSION_ICONS[d.key]}</span>
                    <div>
                        <div class="dim-pill-name">{d.label}</div>
                        <div class="dim-pill-bar-wrap">
                            <div class="dim-pill-bar" style="width:{bar_pct:.0f}%; background:{zone_colour};"></div>
                        </div>
                    </div>
                </div>
                <div style="text-align:right;">
                    <div class="dim-pill-score" style="color:{zone_colour};">{d.weighted_score:.1f} / {d.max_possible:.0f}</div>
                    <div class="dim-pill-sub">{d.raw_score:.0f} raw  ·  {d.zone.upper()}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.divider()

    # ── Charts ───────────────────────────────────────────────────────────────
    chart_l, chart_r, chart_g = st.columns([2, 2, 1.4], gap="large")
    with chart_l:
        st.plotly_chart(build_radar(dim_objects),         use_container_width=True, config={"displayModeBar": False})
    with chart_r:
        st.plotly_chart(build_dimension_bar(dim_objects), use_container_width=True, config={"displayModeBar": False})
    with chart_g:
        st.plotly_chart(build_gauge(sc.total_score, gc["colour"]), use_container_width=True, config={"displayModeBar": False})

    st.divider()

    # ── Playbook ──────────────────────────────────────────────────────────────
    if sc.red_zones:
        st.markdown(generate_playbook_html(sc.red_zones), unsafe_allow_html=True)
    elif sc.amber_zones:
        st.info(f"⚠️  **{len(sc.amber_zones)} Amber Zone(s)** — Monitor closely. No immediate escalation needed.")
    else:
        st.success("✅  All dimensions in the Green Zone — excellent execution!")

    st.divider()

    # ── Save to history + Exports ─────────────────────────────────────────────
    col_save, col_dl1, col_dl2, _ = st.columns([1, 1, 1, 2])
    with col_save:
        if st.button("💾  Save to History"):
            entry = {
                "event":    sc.event_name,
                "date":     sc.event_date,
                "score":    round(sc.total_score, 1),
                "grade":    sc.grade_key,
                "red_zones": len(sc.red_zones),
            }
            st.session_state["history"].append(entry)
            st.success("Saved!")
    with col_dl1:
        st.download_button(
            "⬇ Export TXT",
            export_scorecard_txt(sc),
            file_name=f"goodera_scorecard_{sc.event_date}.txt",
            mime="text/plain",
        )
    with col_dl2:
        st.download_button(
            "⬇ Export JSON",
            export_scorecard_json(sc),
            file_name=f"goodera_scorecard_{sc.event_date}.json",
            mime="application/json",
        )

    # ── History ───────────────────────────────────────────────────────────────
    if st.session_state["history"]:
        st.divider()
        st.markdown('<div class="section-label">Event History  ·  This Session</div>', unsafe_allow_html=True)
        rows = "".join(
            f"<tr><td>{h['date']}</td><td>{h['event']}</td>"
            f"<td style='font-family:var(--mono);color:{_score_colour(h['score'])};'>{h['score']}</td>"
            f"<td style='font-family:var(--mono);'>{h['grade']}</td>"
            f"<td style='font-family:var(--mono);color:#f04f6a;'>{h['red_zones']}</td></tr>"
            for h in reversed(st.session_state["history"])
        )
        st.markdown(
            f'<table class="history-table"><thead><tr>'
            f'<th>Date</th><th>Event</th><th>Score</th><th>Grade</th><th>Red Zones</th>'
            f'</tr></thead><tbody>{rows}</tbody></table>',
            unsafe_allow_html=True,
        )

# ─────────────────────────────────────────────────────────────────────────────
# TAB 2 — VENDOR SCORING MATRIX
# ─────────────────────────────────────────────────────────────────────────────
def render_vendor_tab() -> None:
    st.markdown('<div class="section-label">Vendor Intelligence Matrix  ·  Rank suppliers across 3 operational axes</div>', unsafe_allow_html=True)

    # ── Vendor count ──────────────────────────────────────────────────────────
    num_v = st.number_input("Number of Vendors", 2, 10, st.session_state["num_vendors"], key="num_v_input")
    st.session_state["num_vendors"] = int(num_v)

    v_data = st.session_state["vendors"]
    while len(v_data) < num_v:
        v_data.append({"name": f"Vendor {len(v_data)+1}", "region": "All India",
                       "turnaround": 4.0, "cost": 7.0, "reliability": 80.0, "notes": ""})
    v_data = v_data[:num_v]

    # ── Vendor input rows ────────────────────────────────────────────────────
    REGIONS = ["All India", "North India", "South India", "East India", "West India",
               "Pan India", "Metro Only", "Tier 2 Cities"]

    st.markdown('<div class="section-label">Vendor Input Table</div>', unsafe_allow_html=True)
    header_cols = st.columns([2, 1.5, 1.2, 1.2, 1.2, 2])
    for label, col in zip(["Vendor Name", "Region", "Turnaround (days)", "Cost Score (/10)", "Reliability (%)", "Notes"], header_cols):
        col.markdown(f'<div style="font-family:var(--mono);font-size:0.65rem;color:var(--text-3);text-transform:uppercase;letter-spacing:0.08em;padding-bottom:0.3rem;">{label}</div>', unsafe_allow_html=True)

    for i in range(int(num_v)):
        c1, c2, c3, c4, c5, c6 = st.columns([2, 1.5, 1.2, 1.2, 1.2, 2])
        v_data[i]["name"]        = c1.text_input("",  v_data[i]["name"],        key=f"vn_{i}", label_visibility="collapsed")
        v_data[i]["region"]      = c2.selectbox("",   REGIONS, index=REGIONS.index(v_data[i]["region"]) if v_data[i]["region"] in REGIONS else 0, key=f"vr_{i}", label_visibility="collapsed")
        v_data[i]["turnaround"]  = c3.number_input("", 0.5, 30.0, float(v_data[i]["turnaround"]), 0.5, key=f"vt_{i}", label_visibility="collapsed")
        v_data[i]["cost"]        = c4.slider("",       1.0, 10.0, float(v_data[i]["cost"]),   0.5, key=f"vc_{i}", label_visibility="collapsed")
        v_data[i]["reliability"] = c5.slider("",       0.0, 100.0, float(v_data[i]["reliability"]), 1.0, key=f"vrel_{i}", label_visibility="collapsed")
        v_data[i]["notes"]       = c6.text_input("",  v_data[i].get("notes",""), key=f"vno_{i}", label_visibility="collapsed")

    st.session_state["vendors"] = v_data

    vendors = compute_vendor_scores([
        Vendor(
            name=v["name"], region=v["region"],
            turnaround_days=float(v["turnaround"]),
            cost_efficiency=float(v["cost"]),
            reliability_pct=float(v["reliability"]),
            notes=v.get("notes", ""),
        )
        for v in v_data
    ])

    # ── Results ───────────────────────────────────────────────────────────────
    st.divider()
    pref = next((v for v in vendors if v.is_preferred), None)
    if pref:
        st.success(
            f"🏆  **Recommended Partner: {pref.name}**  ·  "
            f"Composite Score: **{pref.composite_score*100:.1f}**  ·  "
            f"Region: {pref.region}  ·  Tier: {pref.tier}"
        )

    # ── Vendor summary cards ──────────────────────────────────────────────────
    st.markdown('<div class="section-label">Vendor Intelligence Cards</div>', unsafe_allow_html=True)
    sorted_v = sorted(vendors, key=lambda v: v.composite_score, reverse=True)
    card_cols = st.columns(min(len(sorted_v), 4))

    for i, v in enumerate(sorted_v):
        with card_cols[i % len(card_cols)]:
            tier_chip_cls = {"Tier 1": "chip-green", "Tier 2": "chip-amber", "Tier 3": "chip-red"}.get(v.tier, "chip-amber")
            score_colour  = "#05e89b" if v.is_preferred else ("#fbbf2a" if v.tier == "Tier 2" else "#3d9cf5")
            pref_html     = '<div class="pref-badge">✦ PREFERRED</div>' if v.is_preferred else ""
            st.markdown(f"""
            <div class="vendor-card {'preferred' if v.is_preferred else ''}">
                {pref_html}
                <div style="display:flex;align-items:flex-start;justify-content:space-between;margin-bottom:0.6rem;">
                    <div>
                        <div class="vendor-name">{v.name}</div>
                        <div style="font-family:var(--mono);font-size:0.65rem;color:var(--text-3);">{v.region}</div>
                    </div>
                    <div class="vendor-score" style="color:{score_colour};">{v.composite_score*100:.1f}</div>
                </div>
                <span class="chip {tier_chip_cls}">{v.tier}</span>
                <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:0.5rem;margin-top:0.8rem;">
                    <div>
                        <div class="vendor-stat-label">Reliability</div>
                        <div class="vendor-stat-val" style="color:#05e89b;">{v.reliability_pct:.0f}%</div>
                    </div>
                    <div>
                        <div class="vendor-stat-label">Cost Score</div>
                        <div class="vendor-stat-val">{v.cost_efficiency:.1f}/10</div>
                    </div>
                    <div>
                        <div class="vendor-stat-label">Lead Time</div>
                        <div class="vendor-stat-val">{v.turnaround_days:.1f}d</div>
                    </div>
                </div>
                {"" if not v.notes else f'<div style="margin-top:0.6rem;font-size:0.75rem;color:var(--text-3);border-top:1px solid var(--border);padding-top:0.5rem;">{v.notes}</div>'}
            </div>
            """, unsafe_allow_html=True)

    # ── Charts ────────────────────────────────────────────────────────────────
    st.divider()
    vc1, vc2 = st.columns(2, gap="large")
    with vc1:
        st.plotly_chart(build_vendor_chart(vendors),           use_container_width=True, config={"displayModeBar": False})
    with vc2:
        st.plotly_chart(build_spider_comparison(vendors),      use_container_width=True, config={"displayModeBar": False})

    # ── Scoring methodology explainer ─────────────────────────────────────────
    with st.expander("📐  How the Composite Score is Calculated"):
        st.markdown("""
        Each vendor is scored on three normalised axes, ensuring fair comparison regardless of absolute values:

        | Axis | Weight | Logic |
        |---|---|---|
        | **Reliability (%)** | 40% | Higher = better. Normalised 0→1 across vendor pool. |
        | **Cost Efficiency (/10)** | 35% | Higher score = better value for money. Normalised 0→1. |
        | **Speed (inverse turnaround)** | 25% | Shorter lead time = higher score. Inverted and normalised. |

        **Composite = 0.40 × Reliability + 0.35 × Cost + 0.25 × Speed**

        Tiers are assigned by percentile rank within the current vendor pool:
        - 🟢 **Tier 1** — Top third
        - 🟡 **Tier 2** — Middle third
        - 🔴 **Tier 3** — Bottom third
        """)

    # ── Export ────────────────────────────────────────────────────────────────
    st.divider()
    dl_col, _ = st.columns([1, 3])
    with dl_col:
        st.download_button(
            "⬇ Export Vendor Rankings (CSV)",
            export_vendor_csv(vendors),
            file_name=f"goodera_vendors_{datetime.today().strftime('%Y%m%d')}.csv",
            mime="text/csv",
        )

# ─────────────────────────────────────────────────────────────────────────────
# TAB 3 — ABOUT / FRAMEWORK
# ─────────────────────────────────────────────────────────────────────────────
def render_about_tab() -> None:
    st.markdown("""
    ## Goodera Ops Intelligence Platform

    This tool is purpose-built for **remote real-time monitoring** of CSR event execution.
    It operationalises the insight-to-action cycle that the Founder's Office and Category teams depend on.

    ---

    ### Scoring Framework

    | Dimension | Weight | What it captures |
    |---|---|---|
    | 🚛 Logistics & Setup | 20% | Venue readiness, material delivery, tech infrastructure |
    | 🎤 Host Quality | 25% | Facilitation energy, crowd management, run-of-show adherence |
    | 🙋 Volunteer Engagement | 25% | Role clarity, participation rate, on-ground energy |
    | 📦 Impact Delivery | 20% | Output vs target, real-time tally accuracy, beneficiary reach |
    | 📬 Post-Event Comms | 10% | Survey dispatch, debrief scheduling, impact report turnaround |

    ### Zone Logic
    - 🔴 **Red Zone** — Dimension score < 60% of its max contribution → Immediate playbook triggered
    - 🟡 **Amber Zone** — 60–79% of max → Monitor; no escalation
    - 🟢 **Green Zone** — ≥ 80% of max → Strong execution

    ### Grade Scale
    | Grade | Score | Interpretation |
    |---|---|---|
    | A+ | ≥ 90 | Exceptional — benchmark event |
    | A  | 80–89 | Strong execution |
    | B  | 70–79 | Solid; minor improvements needed |
    | C  | 60–69 | Average; systemic gaps present |
    | D  | < 60  | At-risk; full playbook deployment required |

    ---

    ### Vendor Scoring Methodology
    Composite score uses **normalised multi-criteria ranking** across reliability, cost efficiency,
    and lead time — ensuring the ranking is relative to the current vendor pool, not absolute thresholds.

    ---
    *Built as a Founder's Office + Category PM portfolio project.*
    """)

# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────
def main() -> None:
    _init_state()
    render_sidebar()

    st.markdown(
        '<h1 style="font-family:Syne,sans-serif;font-size:2rem;font-weight:800;'
        'letter-spacing:-0.03em;margin-bottom:0.1rem;">Operations & Event Quality Scorecard</h1>'
        '<p style="color:var(--text-3);font-family:IBM Plex Mono,monospace;font-size:0.72rem;'
        'letter-spacing:0.08em;text-transform:uppercase;margin-bottom:1.5rem;">'
        'Goodera · Real-Time Execution Intelligence · v2.0</p>',
        unsafe_allow_html=True,
    )

    # ── Card-tab navigation ───────────────────────────────────────────────
    NAV_ITEMS = [
        {
            "key":   "scorecard",
            "icon":  "⚡",
            "title": "Execution Scorecard",
            "desc":  "Score 5 dimensions · auto-generate ops playbook",
        },
        {
            "key":   "vendor",
            "icon":  "🏪",
            "title": "Vendor Intelligence",
            "desc":  "Rank suppliers by reliability, cost & speed",
        },
        {
            "key":   "framework",
            "icon":  "📐",
            "title": "Framework & Methodology",
            "desc":  "Scoring weights, zone logic & grade scale",
        },
    ]

    if "active_tab" not in st.session_state:
        st.session_state["active_tab"] = "scorecard"

    # Render three clickable card buttons in a row
    card_cols = st.columns(3, gap="medium")
    for col, item in zip(card_cols, NAV_ITEMS):
        is_active = st.session_state["active_tab"] == item["key"]
        border_col  = "var(--g)"  if is_active else "var(--border)"
        bg_col      = "var(--bg3)" if is_active else "var(--bg2)"
        title_col   = "var(--g)"  if is_active else "var(--text)"
        icon_size   = "1.6rem"

        with col:
            # The card is rendered as HTML for full style control
            st.markdown(
                f"""
                <div style="
                    background:{bg_col};
                    border:1.5px solid {border_col};
                    border-radius:var(--r12);
                    padding:1.1rem 1.2rem 0.9rem;
                    margin-bottom:0.2rem;
                    transition:border-color 0.15s,background 0.15s;
                ">
                    <div style="font-size:{icon_size};line-height:1;margin-bottom:0.5rem;">{item['icon']}</div>
                    <div style="
                        font-family:var(--display);
                        font-size:0.95rem;
                        font-weight:700;
                        color:{title_col};
                        letter-spacing:-0.01em;
                        margin-bottom:0.3rem;
                    ">{item['title']}</div>
                    <div style="
                        font-family:var(--mono);
                        font-size:0.65rem;
                        color:var(--text-3);
                        letter-spacing:0.04em;
                        line-height:1.4;
                    ">{item['desc']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            # Invisible Streamlit button covers the card area
            if st.button(
                f"{item['icon']} {item['title']}",
                key=f"nav_{item['key']}",
                use_container_width=True,
            ):
                st.session_state["active_tab"] = item["key"]
                st.rerun()

    st.markdown(
        "<hr style='border:none;border-top:1px solid var(--border);margin:0.5rem 0 1.5rem;'>",
        unsafe_allow_html=True,
    )

    # Render active section
    active = st.session_state["active_tab"]
    if   active == "scorecard": render_scorecard_tab()
    elif active == "vendor":    render_vendor_tab()
    elif active == "framework": render_about_tab()

if __name__ == "__main__":
    main()
