import csv
import io
import json
import os
import time
import streamlit as st
import pandas as pd
import streamlit.components.v1 as components
from dashboard.utils.api_client import api_client
from dashboard.charts.distribution import render_category_donut, render_category_bar
from dashboard.charts.timeline import render_activity_timeline

# Page configuration
st.set_page_config(
    page_title="VisionXtension",
    page_icon="◉",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for rich aesthetics

def build_activity_export_csv(rows):
    output = io.StringIO()
    fieldnames = [
        "timestamp",
        "domain",
        "title",
        "category",
        "activity_type",
        "duration_seconds",
        "session_id",
        "url",
    ]
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        writer.writerow({
            "timestamp": row.get("timestamp") or "",
            "domain": row.get("domain") or "",
            "title": row.get("title") or "",
            "category": row.get("category") or "",
            "activity_type": row.get("activity_type") or "",
            "duration_seconds": row.get("duration_seconds") or 0,
            "session_id": row.get("session_id") or "",
            "url": row.get("url") or "",
        })
    return output.getvalue()


THEME_FILE = os.path.join(os.getcwd(), ".visionxtension_theme.json")


def ensure_dashboard_state():
    if "theme" not in st.session_state:
        try:
            if os.path.exists(THEME_FILE):
                with open(THEME_FILE, "r", encoding="utf-8") as f:
                    stored = json.load(f)
                saved_theme = stored.get("theme", "dark")
                if saved_theme in {"system", "light", "dark"}:
                    st.session_state.theme = saved_theme
                else:
                    st.session_state.theme = "dark"
            else:
                st.session_state.theme = "dark"
        except Exception:
            st.session_state.theme = "dark"
    if "auto_run" not in st.session_state:
        st.session_state.auto_run = False
    if "recording" not in st.session_state:
        st.session_state.recording = False


def persist_theme(theme_value):
    try:
        with open(THEME_FILE, "w", encoding="utf-8") as f:
            json.dump({"theme": theme_value}, f)
    except Exception:
        pass


def apply_global_theme_css(theme):
    theme = theme if theme in {"system", "light", "dark"} else "dark"

    if theme == "light":
        css = """
        <style>
            .stApp, .stMain, .main {
                background: #f8fafc !important;
                color: #0f172a !important;
            }
            .stSidebar {
                background: #eef2f7 !important;
                color: #0f172a !important;
            }
            [data-testid="stSidebar"] {
                background: #eef2f7 !important;
            }
            .stButton > button,
            .stSelectbox > div,
            .stTextInput > div,
            .stTextArea > div,
            .stDataFrame,
            .stDataFrame > div,
            .stTabs [role="tablist"] > div,
            .stExpander,
            .stMetric,
            .card,
            .detail-panel,
            .website-card,
            .feed-item,
            .more-actions-shell {
                background: #ffffff !important;
                color: #0f172a !important;
                border-color: rgba(15, 23, 42, 0.09) !important;
            }
            .stButton > button {
                border: 1px solid rgba(15, 23, 42, 0.10) !important;
                color: #0f172a !important;
            }
            .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp div, .stApp span,
            .stSidebar p, .stSidebar h1, .stSidebar h2, .stSidebar h3 {
                color: #0f172a !important;
            }
            .stMarkdown, .stDataFrame, .stDataFrame div, .stCodeBlock, .stCaption, .stSubheader,
            .stMetric label, .stMetric div[data-testid="stMetricValue"] {
                color: #0f172a !important;
            }
            .brand-title, .brand-subtitle {
                color: #0f172a !important;
            }
        </style>
        """
    elif theme == "dark":
        css = """
        <style>
            .stApp, .stMain, .main {
                background: #0b1220 !important;
                color: #e2e8f0 !important;
            }
            .stSidebar {
                background: #1e232b !important;
                color: #e2e8f0 !important;
            }
            [data-testid="stSidebar"] {
                background: #1e232b !important;
            }
            .stButton > button,
            .stSelectbox > div,
            .stTextInput > div,
            .stTextArea > div,
            .stDataFrame,
            .stDataFrame > div,
            .stTabs [role="tablist"] > div,
            .stExpander,
            .stMetric,
            .card,
            .detail-panel,
            .website-card,
            .feed-item,
            .more-actions-shell {
                background: #0f1724 !important;
                color: #e2e8f0 !important;
                border-color: rgba(148, 163, 184, 0.12) !important;
            }
            .stButton > button {
                border: 1px solid rgba(148, 163, 184, 0.12) !important;
                color: #e2e8f0 !important;
            }
            .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp div, .stApp span,
            .stSidebar p, .stSidebar h1, .stSidebar h2, .stSidebar h3 {
                color: #e2e8f0 !important;
            }
            .stMarkdown, .stDataFrame, .stDataFrame div, .stCodeBlock, .stCaption, .stSubheader,
            .stMetric label, .stMetric div[data-testid="stMetricValue"] {
                color: #e2e8f0 !important;
            }
            .brand-title, .brand-subtitle {
                color: #f8fafc !important;
            }
        </style>
        """
    else:
        css = """
        <style>
            @media (prefers-color-scheme: light) {
                .stApp, .stMain, .main { background: #f8fafc !important; color: #0f172a !important; }
                .stSidebar { background: #eef2f7 !important; color: #0f172a !important; }
                [data-testid="stSidebar"] { background: #eef2f7 !important; }
                .stButton > button, .stSelectbox > div, .stTextInput > div, .stTextArea > div,
                .stDataFrame, .stDataFrame > div, .stTabs [role="tablist"] > div,
                .stExpander, .stMetric, .card, .detail-panel, .website-card, .feed-item, .more-actions-shell {
                    background: #ffffff !important; color: #0f172a !important; border-color: rgba(15, 23, 42, 0.09) !important;
                }
                .stButton > button { border: 1px solid rgba(15, 23, 42, 0.10) !important; color: #0f172a !important; }
                .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp div, .stApp span, .stSidebar p, .stSidebar h1, .stSidebar h2, .stSidebar h3 { color: #0f172a !important; }
                .stMarkdown, .stDataFrame, .stDataFrame div, .stCodeBlock, .stCaption, .stSubheader, .stMetric label, .stMetric div[data-testid="stMetricValue"] { color: #0f172a !important; }
                .brand-title, .brand-subtitle { color: #0f172a !important; }
            }
            @media (prefers-color-scheme: dark) {
                .stApp, .stMain, .main { background: #0b1220 !important; color: #e2e8f0 !important; }
                .stSidebar { background: #1e232b !important; color: #e2e8f0 !important; }
                [data-testid="stSidebar"] { background: #1e232b !important; }
                .stButton > button, .stSelectbox > div, .stTextInput > div, .stTextArea > div,
                .stDataFrame, .stDataFrame > div, .stTabs [role="tablist"] > div,
                .stExpander, .stMetric, .card, .detail-panel, .website-card, .feed-item, .more-actions-shell {
                    background: #0f1724 !important; color: #e2e8f0 !important; border-color: rgba(148, 163, 184, 0.12) !important;
                }
                .stButton > button { border: 1px solid rgba(148, 163, 184, 0.12) !important; color: #e2e8f0 !important; }
                .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp div, .stApp span, .stSidebar p, .stSidebar h1, .stSidebar h2, .stSidebar h3 { color: #e2e8f0 !important; }
                .stMarkdown, .stDataFrame, .stDataFrame div, .stCodeBlock, .stCaption, .stSubheader, .stMetric label, .stMetric div[data-testid="stMetricValue"] { color: #e2e8f0 !important; }
                .brand-title, .brand-subtitle { color: #f8fafc !important; }
            }
        </style>
        """
    st.markdown(css, unsafe_allow_html=True)


def render_theme_controls():
    ensure_dashboard_state()
    theme = st.session_state.theme
    apply_global_theme_css(theme)

    st.markdown("""
    <style>
      .top-header-shell {
        width: 100%;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        padding: 0 0 18px 0;
        margin-bottom: 12px;
        border-bottom: 1px solid rgba(148, 163, 184, 0.14);
      }
      .brand-block {
        display: flex;
        align-items: center;
        gap: 12px;
      }
      .brand-mark {
        width: 38px;
        height: 38px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: linear-gradient(135deg, rgba(20, 184, 166, 0.22), rgba(59,130,246,0.18));
        border: 1px solid rgba(148,163,184,0.16);
        color: #e2e8f0;
        font-size: 0.95rem;
        font-weight: 700;
      }
      .brand-text {
        line-height: 1.15;
      }
      .brand-title {
        margin: 0;
        font-size: 1.2rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        color: #f8fafc;
      }
      .brand-subtitle {
        margin: 2px 0 0;
        font-size: 0.72rem;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: #94a3b8;
      }
      .header-actions {
        display: flex;
        align-items: center;
        gap: 10px;
      }
      .status-pill {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 7px 10px;
        border-radius: 999px;
        background: rgba(16,185,129,0.08);
        border: 1px solid rgba(16,185,129,0.18);
        color: #bbf7d0;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.04em;
        text-transform: uppercase;
      }
      .dot-live {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: #34d399;
        box-shadow: 0 0 0 4px rgba(52, 211, 153, 0.12);
      }
      .more-actions-shell {
        margin-top: 10px;
        padding: 14px;
        border-radius: 14px;
        background: rgba(15,23,42,0.95);
        border: 1px solid rgba(148,163,184,0.12);
        box-shadow: 0 16px 42px rgba(2, 6, 23, 0.32);
      }
      .more-actions-title {
        margin: 0 0 12px 0;
        font-size: 0.72rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #94a3b8;
      }
      .menu-section {
        padding-top: 8px;
      }
      .menu-section-title {
        margin: 0 0 8px 0;
        font-size: 0.66rem;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #64748b;
      }
      .menu-section .stButton > button {
        width: 100%;
        min-height: 34px;
        border-radius: 10px;
        background: rgba(255,255,255,0.025);
        border: 1px solid rgba(148,163,184,0.08);
        color: #e2e8f0;
        font-size: 0.8rem;
        font-weight: 500;
        text-align: left;
        padding: 0 10px;
        margin: 4px 0;
      }
      .menu-trigger {
        min-width: 40px;
        width: 40px;
        height: 40px;
        border-radius: 12px;
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(148,163,184,0.12);
        color: #f8fafc;
        font-size: 1.55rem;
        line-height: 1;
        padding: 0;
      }
    </style>
    """, unsafe_allow_html=True)

    header_cols = st.columns([7, 3])
    with header_cols[0]:
        st.markdown("""
        <div class="brand-block">
          <div class="brand-mark">V</div>
          <div class="brand-text">
            <h3 class="brand-title">VisionXtension</h3>
            <div class="brand-subtitle">AI Browser Intelligence</div>
          </div>
        </div>
        """, unsafe_allow_html=True)
    with header_cols[1]:
        st.markdown("""
        <div class="header-actions">
          <div class="status-pill"><span class="dot-live"></span>Monitoring</div>
        </div>
        """, unsafe_allow_html=True)
        menu_trigger = st.button("⋯", key="dashboard_menu_trigger", help="More actions", use_container_width=False)

    if menu_trigger:
        st.session_state.menu_open = not st.session_state.get("menu_open", False)

    # Compact single VisionXtension action menu anchored to header
    if st.session_state.get("menu_open", False):
        menu_sections = [
            ("Appearance", [
                ("System", "theme_system", "system"),
                ("Light", "theme_light", "light"),
                ("Dark", "theme_dark", "dark"),
            ]),
            ("Data", [
                ("Download Data", "download_data_btn", "download"),
                ("Clear Cache", "clear_cache_btn", "clear_cache"),
            ]),
            ("Automation", [
                ("Auto Run", "auto_run_toggle", "auto_run"),
            ]),
            ("Utilities", [
                ("Print", "print_btn", "print"),
                ("Record Screen", "record_btn", "record"),
            ]),
        ]

        # Render compact popup (narrow column) to avoid large page section
        st.markdown("<div class='more-actions-shell' style='width:260px;margin-left:auto'>", unsafe_allow_html=True)
        st.markdown("<div class='more-actions-title'>VISIONXTENSION</div>", unsafe_allow_html=True)

        for section_name, items in menu_sections:
            st.markdown(f"<div class='menu-section-title'>{section_name}</div>", unsafe_allow_html=True)
            for label, key, action in items:
                # Appearance options: show as buttons and reflect active state
                if action in {"system", "light", "dark"}:
                    clicked = st.button(label, key=key, use_container_width=True)
                    if clicked:
                        st.session_state.theme = action if action in {"light", "dark"} else "system"
                        persist_theme(st.session_state.theme)
                        apply_global_theme_css(st.session_state.theme)
                elif action == "download":
                    if st.button(label, key=key, use_container_width=True):
                        rows = api_client.get_activities(limit=10000)
                        csv_text = build_activity_export_csv(rows)
                        st.download_button(
                            label="Download CSV",
                            data=csv_text,
                            file_name="visionxtension_activity.csv",
                            mime="text/csv",
                            key="download_activity_csv",
                        )
                elif action == "clear_cache":
                    if st.button(label, key=key, use_container_width=True):
                        if hasattr(st, 'confirm') and st.confirm("Are you sure you want to clear temporary cache? This will not delete historical activity."):
                            if hasattr(st, "cache_data"):
                                st.cache_data.clear()
                            if hasattr(st, "cache_resource"):
                                st.cache_resource.clear()
                            st.success("Temporary cache cleared.")
                        else:
                            st.info("Clear cache cancelled.")
                elif action == "auto_run":
                    # Use a checkbox to reflect/persist auto_run
                    current = st.session_state.get("auto_run", False)
                    new = st.checkbox("Auto Run", value=current, key=key)
                    if new != current:
                        st.session_state.auto_run = new
                elif action == "print":
                    if st.button(label, key=key, use_container_width=True):
                        components.html("<script>window.print();</script>", height=0)
                elif action == "record":
                    if st.button(label, key=key, use_container_width=True):
                        # Not available in Streamlit sandbox; inform user
                        st.info("Screen recording is not available in this environment.")

        st.markdown("</div>", unsafe_allow_html=True)

    theme_bg = "#0b1220" if theme == "dark" else "#edf3fa"
    theme_fg = "#e6eef6" if theme == "dark" else "#111827"
    st.markdown(f"""
    <style>
      .main {{ background-color: {theme_bg}; color: {theme_fg}; }}
      .stApp {{ background-color: {theme_bg}; color: {theme_fg}; }}
      .stSidebar {{ background: {'#1e232b' if theme == 'dark' else '#eef2f7'}; color: {'#e6eef6' if theme == 'dark' else '#111827'}; }}
      .stButton > button {{
        background: {'rgba(255,255,255,0.04)' if theme == 'dark' else 'rgba(15, 23, 42, 0.04)'};
        color: {theme_fg};
        border: 1px solid rgba(255,255,255,0.08);
      }}
      .brand-title, .brand-subtitle {{ color: {theme_fg} !important; }}
    </style>
    """, unsafe_allow_html=True)


st.markdown("""
<style>
  /* Professional dark theme for VisionXtension dashboard */
  .main {
    background-color: #0b1220;
    color: #e6eef6;
    font-family: Inter, system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial;
  }
  .stMetric {
    background-color: #0f1724 !important;
    padding: 14px !important;
    border-radius: 10px !important;
    border: 1px solid rgba(255,255,255,0.04) !important;
  }
  .stMetric label { color: #94a3b8 !important; font-size: 12px !important; }
  .stMetric div[data-testid="stMetricValue"] { color: #60f0d0 !important; font-size: 20px !important; font-weight:700 !important; }
    .card { background-color: #0f1724; padding: 18px; border-radius: 10px; border: 1px solid rgba(255,255,255,0.04); margin-bottom: 16px; }
    /* Websites grid and card styles */
    .website-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
    .website-card { background: linear-gradient(180deg, rgba(255,255,255,0.01), rgba(255,255,255,0.008)); border: 1px solid rgba(255,255,255,0.03); padding: 14px; border-radius: 10px; }
    .website-header { display:flex; justify-content:space-between; align-items:flex-start; gap:12px }
    .website-title { font-size:15px; font-weight:700; color:#e6eef6 }
    .website-sub { font-size:12px; color:#9aa6b2 }
    .website-meta { text-align:right }
    .website-meta .big { font-weight:700; color:#60f0d0 }
    .website-meta .small { color:#94a3b8; font-size:12px }
    .view-btn { margin-top:10px; display:inline-block; padding:8px 12px; background:rgba(6,182,212,0.08); color:#06b6d4; border-radius:8px; font-weight:600; border:1px solid rgba(6,182,212,0.06) }

    /* Detail view */
    .detail-panel { background-color:#071021; border:1px solid rgba(255,255,255,0.02); padding:18px; border-radius:10px }
    .detail-metrics { display:flex; gap:18px }
    .detail-row { padding:12px 0; border-bottom:1px solid rgba(255,255,255,0.02) }
    .timeline-item { padding:10px 0 }
  .live-pulse { display:inline-block; width:10px; height:10px; border-radius:50%; background:linear-gradient(90deg,#2dd4bf,#06b6d4); box-shadow:0 0 10px rgba(45,212,191,0.15); margin-right:8px }
  .feed-item { background-color: transparent; border-left:4px solid rgba(6,182,212,0.12); padding:12px 14px; margin-bottom:10px; font-size:13px }
  .tab-badge { display:inline-block; padding:4px 10px; border-radius:999px; font-size:11px; font-weight:600; margin-right:6px }
  .tab-active { background-color: rgba(16,185,129,0.12); color: #34d399 }
  .tab-bg { background-color: rgba(148,163,184,0.06); color: #94a3b8 }
  h1,h2,h3 { color: #e6eef6 !important }

  /* Sidebar header */
  .sidebar-header {
    padding: 16px 14px 14px;
    margin: 0 0 12px 0;
    border-radius: 16px;
    background: linear-gradient(180deg, rgba(15,23,42,0.9), rgba(15,23,42,0.72));
    border: 1px solid rgba(255,255,255,0.06);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.03);
  }
  .brand-row {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 10px;
  }
  .brand-avatar {
    width: 54px;
    height: 54px;
    border-radius: 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, rgba(94,234,212,0.22), rgba(59,130,246,0.18));
    border: 1px solid rgba(148,163,184,0.18);
    color: #e6eef6;
    font-weight: 700;
    font-size: 1.15rem;
    letter-spacing: 0.04em;
  }
  .brand-copy { display: flex; flex-direction: column; }
  .brand { font-size: 18px; font-weight:700; color:#f8fafc; margin:0; line-height:1.2 }
  .sub { color:#9aa6b2; font-size:12px; margin: 3px 0 0; }
  .badges { display:flex; gap:8px; flex-wrap:wrap; margin-top: 10px }
  .chip { padding:6px 10px; border-radius:10px; font-size:12px; font-weight:600; letter-spacing: 0.01em }
  .chip-ok { background:linear-gradient(90deg,#065f46,#064e3b); color:#d1fae5 }
  .chip-off { background:rgba(255,255,255,0.02); color:#94a3b8 }

  /* Sidebar layout */
  .stSidebar {
    background: #1e232b;
    border-right: 1px solid rgba(255,255,255,0.04);
  }
  .stSidebar .block-container {
    padding-top: 1rem;
    padding-left: 1rem;
    padding-right: 1rem;
  }
  .stSidebar .stButton > button {
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: flex-start;
    padding: 0.8rem 0.9rem;
    border-radius: 12px;
    border: 1px solid rgba(255,255,255,0.08);
    background: rgba(255,255,255,0.02);
    color: #e5e7eb;
    font-size: 1.05rem;
    font-weight: 500;
    line-height: 1.2;
    text-align: left;
    margin: 0.2rem 0;
    transition: all 0.2s ease;
  }
  .stSidebar .stButton > button:hover {
    background: rgba(148,163,184,0.08);
    border-color: rgba(255,255,255,0.12);
    transform: translateY(-1px);
  }
  .stSidebar .stButton > button:focus {
    outline: none;
    box-shadow: 0 0 0 2px rgba(34,197,94,0.25);
  }
  .stSidebar h1,
  .stSidebar h2,
  .stSidebar h3,
  .stSidebar p {
    margin-bottom: 0.5rem;
  }

</style>
""", unsafe_allow_html=True)


def main():
    ensure_dashboard_state()
    apply_global_theme_css(st.session_state.get("theme", "dark"))

    # Sidebar brand and real status chips
    health = api_client.check_health()
    backend_status = health.get("backend", "disconnected")
    ai_provider = health.get("ai_provider", "none") or "none"
    ai_status = health.get("ai_status", "none")

    badge_html = f"""
    <div class='sidebar-header'>
      <div class='brand-row'>
        <div class='brand-avatar'>V</div>
        <div class='brand-copy'>
          <div class='brand'>VisionXtension</div>
          <div class='sub'>AI Browser Intelligence</div>
        </div>
      </div>
      <div class='badges'>
        <span class='chip {'chip-ok' if backend_status=='connected' else 'chip-off'}'>Backend • {backend_status.title()}</span>
        <span class='chip {'chip-ok' if ai_status=='connected' else 'chip-off'}'>AI Provider • {ai_provider.upper()}</span>
      </div>
    </div>
    """

    st.sidebar.markdown(badge_html, unsafe_allow_html=True)

    # Sidebar navigation - grouped and clickable buttons for better UX
    if 'page' not in st.session_state:
        st.session_state.page = 'Overview'
    if 'selected_domain' not in st.session_state:
        st.session_state.selected_domain = None

    st.sidebar.markdown("**LIVE**")
    if st.sidebar.button("Overview"):
        st.session_state.page = 'Overview'
        st.session_state.selected_domain = None
    if st.sidebar.button("Live Activity"):
        st.session_state.page = 'Live'
        st.session_state.selected_domain = None

    st.sidebar.markdown("---")
    st.sidebar.markdown("**BROWSER**")
    if st.sidebar.button("Open Tabs"):
        st.session_state.page = 'Open Tabs'
        st.session_state.selected_domain = None
    if st.sidebar.button("Tab History"):
        st.session_state.page = 'Tab History'
        st.session_state.selected_domain = None
    if st.sidebar.button("Websites"):
        st.session_state.page = 'Websites'
        st.session_state.selected_domain = None

    st.sidebar.markdown("---")
    st.sidebar.markdown("**ANALYTICS**")
    if st.sidebar.button("Sessions"):
        st.session_state.page = 'Sessions'
        st.session_state.selected_domain = None
    if st.sidebar.button("Analytics"):
        st.session_state.page = 'Analytics'
        st.session_state.selected_domain = None
    if st.sidebar.button("AI Insights"):
        st.session_state.page = 'AI Insights'
        st.session_state.selected_domain = None

    st.sidebar.markdown("---")
    st.sidebar.markdown("**SYSTEM**")
    if st.sidebar.button("Privacy"):
        st.session_state.page = 'Privacy'
        st.session_state.selected_domain = None
    if st.sidebar.button("Settings"):
        st.session_state.page = 'Settings'
        st.session_state.selected_domain = None

    st.sidebar.markdown("---")
    st.sidebar.markdown("**SYSTEM STATUS**")
    # Real-time health badges (bottom)
    bs = backend_status.lower()
    ai_badge = (ai_status or 'not_configured').lower()
    db_status = 'connected' if os.path.exists(os.path.join(os.getcwd(), 'visionxtention.db')) else 'disconnected'

    def status_span(label, state):
        cls = 'status-ok' if state == 'connected' else ('status-neutral' if state in ('not_configured','none') else 'status-off')
        return f"<div style='margin-top:8px'><strong>{label}:</strong> <span class='{cls}'>{state.title()}</span></div>"

    status_html = status_span('Backend', bs) + status_span('Database', db_status) + status_span('AI', ai_badge)
    st.sidebar.markdown(status_html, unsafe_allow_html=True)

    render_theme_controls()

    # Route to page renderer
    page = st.session_state.page
    if st.session_state.selected_domain:
        render_website_detail(st.session_state.selected_domain)
    elif page == 'Overview':
        render_overview_and_feed()
    elif page == 'Live':
        render_realtime_overview_standalone()
    elif page == 'Tab History':
        render_tab_intelligence()
    elif page == 'Websites':
        render_websites()
    elif page == 'Open Tabs':
        render_realtime_overview_standalone()
    elif page == 'Sessions':
        render_sessions()
    elif page == 'Analytics':
        render_analytics()
    elif page == 'AI Insights':
        render_insights()
    elif page == 'Privacy':
        render_privacy()
    elif page == 'Settings':
        render_settings()


def render_realtime_panel():
    st.markdown("### <span class='live-pulse'></span> Real-Time Browser Overview", unsafe_allow_html=True)
    state = api_client.get_browser_state()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Open Tabs", state.get("total_open_tabs", 0))
    c2.metric("Active Website", state.get("active_tab_domain", "None"))
    c3.metric("Background Tabs", state.get("background_tabs_count", 0))
    c4.metric("Windows Count", state.get("window_count", 0))
    c5.metric("Time on Current Tab", state.get("time_spent_formatted", "0s"))

    tabs_detail = state.get("open_tabs_detail", [])
    if tabs_detail:
        with st.expander(f"📋 Open Browser Tab Bar ({len(tabs_detail)} Open Tabs)", expanded=True):
            tabs_df = pd.DataFrame(tabs_detail)
            if "active" in tabs_df.columns:
                tabs_df["Status"] = tabs_df["active"].apply(lambda a: "🟢 Active Tab" if a else "⚪ Background Tab")
            st.dataframe(
                tabs_df[["Status", "title", "domain", "url"]],
                width="stretch"
            )
    else:
        with st.expander("📌 Active Page Details & Open Domains", expanded=False):
            st.write(f"**Active Page Title**: {state.get('active_tab_title', 'N/A')}")
            st.write(f"**Active URL**: `{state.get('active_tab_url', 'N/A')}`")
            st.write(f"**Last Activity Timestamp**: {state.get('last_activity_timestamp', 'N/A')}")
            st.write(f"**Open Domains**: {', '.join(state.get('currently_open_domains', [])) or 'None'}")


def render_websites():
    st.title("Websites — Browser Activity")
    st.caption("A consolidated view of tracked websites with totals and sessions")

    tabs_intel = api_client.get_tab_intelligence()
    if not tabs_intel:
        st.info("No activity recorded yet.")
        return

    cols = st.columns(3)
    for idx, item in enumerate(tabs_intel):
        col = cols[idx % 3]
        with col:
            st.markdown(
                f"""
                <div class="website-card">
                    <div class="website-header">
                        <div>
                            <div class="website-title">{item.get('domain', 'Unknown')}</div>
                            <div class="website-sub">{item.get('category', 'General')}</div>
                        </div>
                        <div class="website-meta">
                            <div class="big">{item.get('total_duration_formatted', '0m')}</div>
                            <div class="small">{item.get('times_opened', 0)} visits • {item.get('session_count', 0)} sessions</div>
                        </div>
                    </div>
                    <div style="margin-top: 12px; display: flex; justify-content: space-between; align-items: center; gap: 8px; color: #94a3b8; font-size: 12px;">
                        <span>Last active: {item.get('last_active_ago', 'N/A')}</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button("View history", key=f"website_{idx}_{item.get('domain', 'unknown')}"):
                st.session_state.selected_domain = item.get('domain')
                st.rerun()


def render_website_detail(domain: str):
    st.title(f"{domain}")
    st.caption(f"Detailed activity history for {domain}")

    activities = api_client.get_activities(limit=1000)
    domain_activities = [a for a in activities if a.get('domain') == domain]
    if not domain_activities:
        st.info("No recorded history for this website.")
        st.button("Back to Websites", on_click=lambda: st.session_state.__setitem__('selected_domain', None))
        return

    # Summary metrics
    total_secs = sum(a.get('duration_seconds', 0) for a in domain_activities)
    visits = len(domain_activities)
    sessions = len({a.get('session_id') for a in domain_activities if a.get('session_id')})
    last_active = max(a.get('timestamp') for a in domain_activities)

    left, right = st.columns([1, 2])
    with left:
        st.markdown('<div class="detail-panel">', unsafe_allow_html=True)
        st.markdown(f"**Total Time**  \n\n {total_secs//60}m {total_secs%60}s")
        st.markdown(f"**Visits**  \n\n {visits}")
        st.markdown(f"**Sessions**  \n\n {sessions}")
        st.markdown(f"**Last Active**  \n\n {last_active}")
        if st.button("Back to Websites"):
            st.session_state.selected_domain = None
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.subheader("Activity History & Timeline")
        domain_activities.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        for a in domain_activities:
            start = a.get('timestamp')
            dur = a.get('duration_seconds', 0)
            end = a.get('end_time') if a.get('end_time') else (start if dur == 0 else 'Now')
            title = a.get('title') or domain
            st.markdown(f"<div class='timeline-item'><div style='display:flex;justify-content:space-between'><div><strong>{start}</strong><div style='color:#9aa6b2'>{title}</div></div><div style='text-align:right;color:#94a3b8'>{dur//60}m {dur%60}s</div></div></div>", unsafe_allow_html=True)


def render_overview_and_feed():
    st.title("VisionXtension")
    st.caption("AI-powered browser intelligence")

    if st.session_state.auto_run:
        st.caption("Auto run is enabled. Refreshes are active.")

    # Real-Time Overview Section
    render_realtime_panel()

    st.markdown("---")

    # General Daily Metrics
    stats = api_client.get_daily_statistics()
    total_time_sec = stats.get("total_time_seconds", 0)

    if total_time_sec <= 0:
        st.info("No activity recorded yet.")
        st.caption("Start monitoring from the Chrome extension to begin recording browser activity.")
        return

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Browser Time", stats.get("total_time_formatted", "0h 0m"))
    col2.metric("Productive Time", "0h 0m")
    col3.metric("Productivity Score", f"{stats.get('productivity_score', 0)} / 100")
    col4.metric("Categories Active", len(stats.get("category_distribution", {})))

    st.markdown("---")

    col_chart, col_feed = st.columns([1.2, 0.8])

    with col_chart:
        st.subheader("Category Distribution & Timeline")
        cat_dist = stats.get("category_distribution", {})
        if cat_dist:
            fig1 = render_category_donut(cat_dist)
            st.plotly_chart(fig1, width="stretch")

        activities = api_client.get_activities(limit=50)
        if activities:
            fig_timeline = render_activity_timeline(activities)
            st.plotly_chart(fig_timeline, width="stretch")

    with col_feed:
        st.subheader("Live Activity Feed")
        st.caption("Real-time timestamped browser events stream")
        live_feed = api_client.get_live_feed(limit=12)
        if live_feed:
            for item in live_feed:
                st.markdown(f"""
                <div class="feed-item">
                    <strong style="color: #06b6d4;">● {item['timestamp_str']}</strong> — 
                    <strong>{item['domain']}</strong> 
                    <span style="float: right; color: #94a3b8;">{item['duration_formatted']}</span><br/>
                    <span style="color: #cbd5e1;">{item['title']}</span><br/>
                    <small style="color: #64748b;">Category: {item['category']} | Action: {item['activity_type']}</small>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No activity recorded yet.")


def render_realtime_overview_standalone():
    st.title("Live Activity")
    st.caption("Real-time browser monitoring and tab activity")
    render_realtime_panel()


def render_tab_intelligence():
    st.title("Tab History Intelligence")
    st.caption("Per-domain revisit statistics, average session durations, and total usage breakdown")

    tabs_intel = api_client.get_tab_intelligence()
    if not tabs_intel:
        st.info("No activity recorded yet.")
        return

    # High-level highlights
    top_time = max(tabs_intel, key=lambda x: x["total_duration_seconds"]) if tabs_intel else None
    top_revisited = max(tabs_intel, key=lambda x: x["times_opened"]) if tabs_intel else None

    c1, c2 = st.columns(2)
    if top_time:
        c1.metric("🏆 Most Time-Consuming Site", top_time["domain"], top_time["total_duration_formatted"])
    if top_revisited:
        c2.metric("🔄 Most Frequently Revisited", top_revisited["domain"], f"{top_revisited['times_opened']} times")

    st.markdown("---")

    st.subheader("Per-Website History Breakdown")
    for t in tabs_intel:
        status_badge = "🟢 Currently Open" if t["is_currently_open"] else "⚪ Closed"
        with st.expander(f"**{t['domain']}** ({t['category']}) — {t['total_duration_formatted']} total | {t['times_opened']} visits | {status_badge}"):
            cols = st.columns(4)
            cols[0].write(f"**Times Opened**: {t['times_opened']}")
            cols[0].write(f"**Total Usage**: {t['total_duration_formatted']}")
            cols[1].write(f"**Sessions Count**: {t['session_count']}")
            cols[1].write(f"**Avg Session**: {t['avg_session_duration_formatted']}")
            cols[2].write(f"**First Opened**: {t['first_opened']}")
            cols[2].write(f"**Last Opened**: {t['last_opened']}")
            cols[3].write(f"**Last Active**: {t['last_active_ago']}")
            cols[3].write(f"**Status**: {status_badge}")

    st.markdown("---")
    st.subheader("Summary Table")
    df = pd.DataFrame(tabs_intel)
    if not df.empty:
        st.dataframe(
            df[[
                "domain", "category", "times_opened", "total_duration_formatted",
                "session_count", "avg_session_duration_formatted", "last_active_ago", "is_currently_open"
            ]],
            width="stretch"
        )


def render_activity():
    st.title("Browser Activity Explorer")
    category_filter = st.selectbox("Filter by Category", ["All", "Programming", "Education", "Research", "Communication", "Entertainment", "Social Media", "Shopping", "Productivity"])

    activities = api_client.get_activities(limit=200, category=category_filter)
    if activities:
        df = pd.DataFrame(activities)
        st.dataframe(df[["id", "timestamp", "domain", "title", "category", "duration_seconds", "ai_summary"]], width="stretch")
    else:
        st.info("No activity recorded yet.")


def render_sessions():
    st.title("Session Detection & Clustering")
    sessions = api_client.get_sessions()
    if sessions:
        for sess in sessions:
            with st.expander(f"Session #{sess['id']} — {sess['session_type']} ({sess['duration_seconds'] // 60}m)"):
                st.write(f"**Start Time**: {sess['start_time']}")
                st.write(f"**Primary Category**: {sess['primary_category']}")
                st.write(f"**AI Summary**: {sess.get('summary', 'N/A')}")
    else:
        st.info("No activity recorded yet.")


def render_analytics():
    st.title("Advanced Analytics & Productivity Trends")
    stats = api_client.get_daily_statistics()
    weekly = api_client.get_weekly_statistics()

    cat_dist = stats.get("category_distribution", {})
    if not cat_dist and not weekly.get("category_comparison"):
        st.info("No activity recorded yet.")
        return

    st.subheader("Time Distribution by Category")
    c1, c2 = st.columns(2)
    with c1:
        fig_donut = render_category_donut(cat_dist)
        st.plotly_chart(fig_donut, width="stretch")
    with c2:
        fig_bar = render_category_bar(cat_dist)
        st.plotly_chart(fig_bar, width="stretch")

    st.markdown("---")
    st.subheader("Productivity Score Breakdown")
    p_score = stats.get("productivity_score", 0)
    st.metric("Overall Productivity Score", f"{p_score} / 100")
    
    breakdown = stats.get("productivity_breakdown", {})
    if breakdown:
        b_df = pd.DataFrame(list(breakdown.items()), columns=["Category", "Score Contribution"])
        st.table(b_df)

    st.markdown("---")
    st.subheader("Weekly Activity Summary")
    category_comp = weekly.get("category_comparison", {})
    if category_comp:
        w_df = pd.DataFrame.from_dict(category_comp, orient="index")
        st.dataframe(w_df, width="stretch")


def render_insights():
    st.title("AI Insights")
    health = api_client.check_health()
    ai_status = health.get("ai_status", "none")

    if ai_status == "none" or ai_status == "not_configured":
        st.warning("AI summary unavailable — configure an AI provider.")
        st.caption("Core browser tracking and analytics continue to operate normally without an AI key.")
        return

    insights = api_client.get_insights()
    summary_text = insights.get("summary", "No activity recorded yet.")

    if not summary_text or summary_text == "No activity recorded yet.":
        st.info("No activity recorded yet.")
    else:
        st.success(f"**AI Daily Summary**: {summary_text}")
        st.subheader("Key Findings")
        st.write(f"• **Main Activity**: {insights.get('main_activity', 'None')}")
        st.write(f"• **Longest Focused Session**: {insights.get('longest_session_duration', '0s')}")
        st.write(f"• **Top Categories**: {', '.join(insights.get('top_categories', [])) or 'None'}")


def render_privacy():
    st.title("Privacy Center")
    st.info("VisionXtension is strictly consent-based. Screenshots are processed in-memory and discarded by default.")

    privacy_data = api_client.get_privacy_settings()

    st.subheader("Privacy Controls")
    monitoring_toggle = st.checkbox("Enable Browser Monitoring", value=privacy_data.get("monitoring_enabled", False))
    visual_ai_toggle = st.checkbox("Enable Visual AI Context", value=privacy_data.get("visual_ai_enabled", False))
    privacy_mode_toggle = st.checkbox("Privacy Mode (Pre-Capture Redaction)", value=privacy_data.get("privacy_mode", True))

    st.subheader("Excluded Domains")
    excluded = privacy_data.get("excluded_domains", [])
    excluded_input = st.text_area("Domains to Exclude (one per line)", value="\n".join(excluded))

    if st.button("Save Privacy Settings"):
        new_list = [d.strip() for d in excluded_input.split("\n") if d.strip()]
        api_client.update_privacy_settings({
            "monitoring_enabled": monitoring_toggle,
            "visual_ai_enabled": visual_ai_toggle,
            "privacy_mode": privacy_mode_toggle,
            "excluded_domains": new_list
        })
        st.success("Privacy settings updated!")

    st.markdown("---")
    st.subheader("Data Purge")
    if st.button("DELETE ALL ACTIVITY DATA"):
        if api_client.delete_all_activities():
            st.success("All activity history deleted!")


def render_settings():
    st.title("System Settings & AI Provider Configuration")
    st.caption("Configure AI providers, API keys, and visual analysis policies")

    health = api_client.check_health()
    current_provider = health.get("ai_provider", "none")

    # Read current .env
    env_path = os.path.join(os.getcwd(), ".env")
    env_values = {}
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                if "=" in line and not line.strip().startswith("#"):
                    k, v = line.strip().split("=", 1)
                    env_values[k.strip()] = v.strip()

    st.subheader("AI Provider Selection")
    provider_choice = st.selectbox(
        "Select Active AI Provider",
        ["none", "mock", "gemini", "openai"],
        index=["none", "mock", "gemini", "openai"].index(env_values.get("AI_PROVIDER", "none"))
    )

    st.markdown("---")
    st.subheader("API Keys & Provider Configuration")

    gemini_key = st.text_input(
        "Gemini API Key (Google AI)",
        value=env_values.get("GEMINI_API_KEY", ""),
        type="password"
    )
    
    openai_key = st.text_input(
        "OpenAI API Key (GPT-4o)",
        value=env_values.get("OPENAI_API_KEY", ""),
        type="password"
    )

    visual_interval = st.slider(
        "Visual AI Screenshot Capture Interval (Seconds)",
        min_value=10,
        max_value=120,
        value=int(env_values.get("VISUAL_AI_INTERVAL_SECONDS", 30))
    )

    if st.button("Save Configuration"):
        # Write to .env
        env_content = f"""# VisionXtension System Configuration
ENVIRONMENT=development
DEBUG=True

HOST=127.0.0.1
PORT=8000
API_V1_PREFIX=/api/v1
PROJECT_NAME=VisionXtension
CORS_ORIGINS=["*"]

DATABASE_URL=sqlite:///./visionxtention.db

AI_PROVIDER={provider_choice}

GEMINI_API_KEY={gemini_key}
GEMINI_MODEL=gemini-1.5-flash

OPENAI_API_KEY={openai_key}
OPENAI_MODEL=gpt-4o-mini

VISUAL_AI_INTERVAL_SECONDS={visual_interval}
ENABLE_SCREENSHOT_STORAGE=false
MAX_SCREENSHOT_RETENTION_DAYS=7

DEFAULT_PRIVACY_MODE=true
DEFAULT_MONITORING=false
"""
        with open(env_path, "w", encoding="utf-8") as f:
            f.write(env_content)

        st.success(f"System settings updated! AI Provider set to '{provider_choice}'. Restart backend server to reload environment changes.")


if __name__ == "__main__":
    main()
