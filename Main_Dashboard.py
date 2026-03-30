import streamlit as st  # MUST BE FIRST
import pandas as pd
import numpy as np
import requests
from datetime import datetime
from utils import apply_terminal_theme
from database import init_db, get_trade_history, get_db_status

# 1. INITIALIZE SYSTEM
st.set_page_config(page_title="TERMINAL ALPHA", layout="wide")
apply_terminal_theme()
init_db()

# 2. DATA PREPARATION (SQL + LIVE)
df_trades = get_trade_history()
trade_count = len(df_trades)
total_pnl = df_trades['pnl'].sum() if not df_trades.empty else 0.0
db_status = get_db_status() # The new health check

def get_ticker_data():
    symbols = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "ADAUSDT"]
    ticker_text = ""
    try:
        response = requests.get("https://api.binance.com/api/v3/ticker/price", timeout=5)
        data = response.json()
        prices = {item['symbol']: float(item['price']) for item in data if item['symbol'] in symbols}
        for sym, price in prices.items():
            ticker_text += f"  |  {sym}: ${price:,.2f} "
        ticker_text += f"  |  SQL_LEDGER: {trade_count} TRADES  |  PNL: ${total_pnl:,.2f} "
        ticker_text = ticker_text + ticker_text # Loop effect
    except:
        ticker_text = " | CONNECTION_DELAY: RE-SYNCING WITH EXCHANGE HUB... | "
    return ticker_text

# --- 3. FIXED TOP TICKER (ABSOLUTE OVERRIDE) ---
st.markdown(f"""
    <style>
    [data-testid="stHeader"] {{ display: none !important; }}
    .block-container {{ padding-top: 0rem !important; }}
    .ticker-fixed-wrap {{
        position: fixed; top: 0; left: 0; width: 100%; height: 45px;
        background-color: #ff9900; z-index: 999999; display: flex;
        align-items: center; overflow: hidden; border-bottom: 2px solid #000;
    }}
    @keyframes marquee {{ 0% {{ transform: translateX(0); }} 100% {{ transform: translateX(-50%); }} }}
    .ticker-text {{
        display: inline-block; white-space: nowrap; animation: marquee 35s linear infinite;
        font-family: 'Courier New', monospace; color: #000; font-size: 16px; font-weight: bold;
    }}
    .main-title-spacer {{ margin-top: 60px; }}
    </style>
    <div class="ticker-fixed-wrap"><div class="ticker-text">{get_ticker_data()}</div></div>
    <div class="main-title-spacer"></div>
    """, unsafe_allow_html=True)

# --- 4. THE BLOOMBERG SIDEBAR (HEALTH CHECK) ---
with st.sidebar:
    st.markdown("### TERMINAL_SYSTEM_STATUS")
    
    # Visual Health Check Tile
    st.markdown(f"""
        <div style="background-color:#1a1a1a; padding:12px; border:1px solid #333; border-radius:4px; margin-bottom:20px;">
            <p style="margin:0; font-size:11px; color:#888; font-family:monospace;">SQL_ENGINE_LINK:</p>
            <p style="margin:0; font-size:15px; font-weight:bold; font-family:monospace; color:{'#00ff00' if 'ONLINE' in db_status else '#ff4444'};">
                {db_status}
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.subheader("COMMAND DIRECTORY")
    st.page_link("pages/01_Strategy_Backtester.py", label="EXEC [01]: BACKTESTER")
    st.page_link("pages/02_Sentiment_Analysis.py", label="EXEC [02]: SENTIMENT")
    st.page_link("pages/03_ML_Prediction.py", label="EXEC [03]: FORECASTER")
    st.page_link("pages/04_Live_Order_Book.py", label="EXEC [04]: LIQUIDITY")
    st.page_link("pages/05_Advanced_ML_Trading.py", label="EXEC [05]: SIGNAL AI")
    st.page_link("pages/06_Decision_Terminal.py", label="EXEC [06]: TERMINAL")

# --- 5. MAIN HUB CONTENT ---
st.title("INSTITUTIONAL INTELLIGENCE HUB")

c1, c2, c3, c4, c5, c6 = st.columns(6)
c1.metric("PORTFOLIO", "$242,105", "+1.2%")
c2.metric("REALIZED PNL", f"${total_pnl:,.2f}", delta=f"{trade_count} Trades")
c3.metric("MARGIN", "12.5%", "SAFE")
c4.metric("SHARPE", "1.82", "INST")
c5.metric("ALPHA", "+4.2%", "BETA: 0.9")
c6.metric("WIN RATE", "64%", "93 DAYS")

st.markdown("---")

col_left, col_right = st.columns([1, 2])
with col_left:
    st.subheader("SYSTEM_LOGS")
    st.code(f"[{datetime.now().strftime('%H:%M:%S')}] SQL_INIT: {db_status}\n[{datetime.now().strftime('%H:%M:%S')}] WS_SYNC: OK", language="bash")

with col_right:
    st.subheader("GLOBAL MARKET PULSE")
    s1, s2 = st.columns(2)
    with s1: st.line_chart(np.random.randn(20), height=150)
    with s2: st.area_chart(np.random.randn(20), height=150)

st.markdown("---")
st.subheader("TERMINAL > PORTFOLIO_LEDGER (SQL PERSISTENCE)")
st.dataframe(df_trades, use_container_width=True, hide_index=True)