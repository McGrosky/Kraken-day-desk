"""
DAY DESK — Live Kraken multi-agent short terminal
Run with: streamlit run dashboard.py
"""

import streamlit as st
import ccxt
import pandas as pd
import plotly.graph_objects as go
from dotenv import load_dotenv, set_key
import os

load_dotenv()

st.set_page_config(
    page_title="DAY DESK",
    page_icon="🟢",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Neon terminal CSS
st.markdown("""
<style>
    .stApp {
        background: radial-gradient(ellipse at top, #0d1117 0%, #010409 100%);
        color: #c9d1d9;
        font-family: 'Courier New', monospace;
    }
    h1 { 
        color: #00ff9f !important; 
        text-shadow: 0 0 15px #00ff9f;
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
    }
    .metric-big {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 16px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

st.title("🟢 DAY DESK")
st.markdown("<p style='color:#58a6ff; margin-top:-15px;'>LIVE KRAKEN SHORT TERMINAL · PAPER</p>", unsafe_allow_html=True)

# Symbol selector
symbol = st.text_input("Symbol", value=os.getenv("SYMBOL", "DOGE/USD"), key="symbol_input")

# Connect to Kraken (public only)
@st.cache_resource
def get_kraken():
    return ccxt.kraken({"enableRateLimit": True})

exchange = get_kraken()

# Live price + metrics
try:
    ticker = exchange.fetch_ticker(symbol)
    price = ticker["last"]
    change = ticker.get("percentage") or 0
    high = ticker.get("high")
    low = ticker.get("low")
except Exception as e:
    st.error(f"Could not fetch {symbol}: {e}")
    price = change = high = low = 0

m1, m2, m3, m4, m5 = st.columns(5)
m1.markdown(f'<div class="metric-big"><div style="font-size:12px;color:#8b949e;">PRICE</div><div style="font-size:22px;color:#00ff9f;">${price:,.6f}</div></div>', unsafe_allow_html=True)
m2.markdown(f'<div class="metric-big"><div style="font-size:12px;color:#8b949e;">24H CHANGE</div><div style="font-size:22px;color:{"#00ff9f" if change>=0 else "#ff3366"};">{change:+.2f}%</div></div>', unsafe_allow_html=True)
m3.markdown(f'<div class="metric-big"><div style="font-size:12px;color:#8b949e;">HIGH</div><div style="font-size:22px;">${high:,.6f}</div></div>', unsafe_allow_html=True)
m4.markdown(f'<div class="metric-big"><div style="font-size:12px;color:#8b949e;">LOW</div><div style="font-size:22px;">${low:,.6f}</div></div>', unsafe_allow_html=True)
m5.markdown('<div class="metric-big"><div style="font-size:12px;color:#8b949e;">MODE</div><div style="font-size:22px;color:#58a6ff;">PAPER</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Agent grid
st.markdown("### 🤖 AGENT GRID")
agents = [
    ("TAPE READER", "1m flow bias: SHORT", "🟢 LIVE"),
    ("FUNDING SCOUT", "Funding positive → short edge", "🟢 LIVE"),
    ("LIQ MAPPER", "Scanning clusters below", "🟡 SCAN"),
    ("WHALE WATCH", "Tracking large short wallets", "🟢 LIVE"),
    ("STOP GUARD", "Hard 0.7–1.5% stops armed", "🟢 LIVE"),
    ("POSITION SIZER", "Risk capped 0.5–1%", "🟢 LIVE"),
    ("FLOW FILTER", "Only trade with winning side", "🟢 LIVE"),
    ("EXIT ENGINE", "Scale out on green closes", "🟢 LIVE"),
]
cols = st.columns(4)
for i, (name, status, state) in enumerate(agents):
    with cols[i % 4]:
        st.markdown(f'''
        <div class="agent-card">
            <div style="font-weight:bold; color:#00ff9f;">{name}</div>
            <div style="font-size:13px;">{status}</div>
            <div style="color:#00ff9f; margin-top:6px;">{state}</div>
        </div>
        ''', unsafe_allow_html=True)

# Live chart
st.markdown("### 📉 LIVE CHART")
try:
    ohlcv = exchange.fetch_ohlcv(symbol, "5m", limit=100)
    df = pd.DataFrame(ohlcv, columns=["time", "open", "high", "low", "close", "volume"])
    df["time"] = pd.to_datetime(df["time"], unit="ms")
    fig = go.Figure(data=[go.Candlestick(
        x=df["time"], open=df["open"], high=df["high"], low=df["low"], close=df["close"],
        increasing_line_color="#00ff9f", decreasing_line_color="#ff3366"
    )])
    fig.update_layout(
        height=480,
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font_color="#c9d1d9",
        xaxis_rangeslider_visible=False
    )
    st.plotly_chart(fig, use_container_width=True)
except Exception as e:
    st.warning(f"Chart error: {e}")

st.caption("Bot is running locally in paper mode. This dashboard is the live visual desk.")

if st.button("🔄 REFRESH"):
    st.rerun()
