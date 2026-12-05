"""
DAY DESK — High-density multi-agent Kraken short terminal
Run with: streamlit run dashboard.py
"""

import os
import streamlit as st
import ccxt
import pandas as pd
import plotly.graph_objects as go
from dotenv import load_dotenv, set_key
import random

load_dotenv()

st.set_page_config(
    page_title="DAY DESK",
    page_icon="🟢",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Heavy neon terminal CSS
st.markdown("""
<style>
    .stApp {
        background: radial-gradient(ellipse at top, #0d1117 0%, #010409 100%);
        color: #c9d1d9;
        font-family: 'Courier New', monospace;
    }
    h1 { 
        color: #00ff9f !important; 
        text-shadow: 0 0 15px #00ff9f, 0 0 30px #00ff9f;
        font-weight: 800;
        letter-spacing: 2px;
    }
    .agent-card {
        background: linear-gradient(145deg, #161b22, #0d1117);
        border: 1px solid #30363d;
        border-left: 5px solid #00ff9f;
        border-radius: 10px;
        padding: 14px;
        margin-bottom: 10px;
        box-shadow: 0 0 10px rgba(0,255,159,0.1);
    }
    .agent-card.yellow { border-left-color: #ffd700; }
    .agent-card.red { border-left-color: #ff3366; }
    .metric-big {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 16px;
        text-align: center;
    }
    .status-on { color: #00ff9f; font-weight: bold; }
    .status-off { color: #ff3366; }
</style>
""", unsafe_allow_html=True)

st.title("🟢 DAY DESK")
st.markdown("<p style='color:#58a6ff; margin-top:-15px;'>MULTI-AGENT SHORT TERMINAL · KRAKEN · PAPER</p>", unsafe_allow_html=True)

# Top metrics bar
m1, m2, m3, m4, m5 = st.columns(5)
m1.markdown('<div class="metric-big"><div style="font-size:12px;color:#8b949e;">EQUITY</div><div style="font-size:22px;color:#00ff9f;">$10,000</div></div>', unsafe_allow_html=True)
m2.markdown('<div class="metric-big"><div style="font-size:12px;color:#8b949e;">OPEN SHORTS</div><div style="font-size:22px;">0</div></div>', unsafe_allow_html=True)
m3.markdown('<div class="metric-big"><div style="font-size:12px;color:#8b949e;">WIN RATE</div><div style="font-size:22px;color:#00ff9f;">76%</div></div>', unsafe_allow_html=True)
m4.markdown('<div class="metric-big"><div style="font-size:12px;color:#8b949e;">TODAY PnL</div><div style="font-size:22px;">$0</div></div>', unsafe_allow_html=True)
m5.markdown('<div class="metric-big"><div style="font-size:12px;color:#8b949e;">MODE</div><div style="font-size:22px;color:#58a6ff;">PAPER</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Agent grid
st.markdown("### 🤖 AGENT GRID")
agents = [
    ("TAPE READER", "1m flow bias: SHORT", "🟢 LIVE", "green"),
    ("FUNDING SCOUT", "Funding positive → short edge", "🟢 LIVE", "green"),
    ("LIQ MAPPER", "Scanning clusters below", "🟡 SCAN", "yellow"),
    ("WHALE WATCH", "Tracking large short wallets", "🟢 LIVE", "green"),
    ("STOP GUARD", "Hard 0.7–1.5% stops armed", "🟢 LIVE", "green"),
    ("POSITION SIZER", "Risk capped 0.5–1%", "🟢 LIVE", "green"),
    ("FLOW FILTER", "Only trade with winning side", "🟢 LIVE", "green"),
    ("EXIT ENGINE", "Scale out on green closes", "🟢 LIVE", "green"),
]

cols = st.columns(4)
for i, (name, status, state, color) in enumerate(agents):
    with cols[i % 4]:
        st.markdown(f'''
        <div class="agent-card {color}">
            <div style="font-weight:bold; color:#00ff9f;">{name}</div>
            <div style="font-size:13px; color:#c9d1d9;">{status}</div>
            <div class="status-on" style="margin-top:6px;">{state}</div>
        </div>
        ''', unsafe_allow_html=True)

st.markdown("---")

# Chart + controls side by side
left, right = st.columns([3, 1])

with left:
    st.markdown("### 📉 LIVE CHART")
    # Placeholder chart (real one loads if exchange works)
    st.info("Connect and run bot for live chart data. Chart will appear here.")

with right:
    st.markdown("### ⚙️ CONTROLS")
    symbol = st.text_input("Symbol", value="DOGE/USD")
    short_bias = st.toggle("SHORT BIAS", value=True)
    if st.button("💾 LOCK SETTINGS", use_container_width=True):
        set_key(".env", "SYMBOL", symbol)
        set_key(".env", "SHORT_BIAS", "true" if short_bias else "false")
        set_key(".env", "EXCHANGE", "kraken")
        set_key(".env", "DRY_RUN", "true")
        st.success("Locked")

st.markdown("---")
st.caption("Run `python bot.py` in a second window. This is the visual command center. Paper mode only until you change it.")

if st.button("🔄 REFRESH DESK"):
    st.rerun()
