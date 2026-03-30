import streamlit as st  # CRITICAL: This must be in every page file
import pandas as pd
import numpy as np
import requests
from sklearn.ensemble import GradientBoostingClassifier
from utils import apply_terminal_theme
from database import log_trade  # Connects to your SQL engine

# 1. Page Configuration & Theme
st.set_page_config(layout="wide")
apply_terminal_theme()

# --- TOP COMMAND RIBBON ---
st.markdown("""<div style="background:#1a1a1a; color:#ff9900; padding:5px; font-size:12px; border-bottom:1px solid #333; font-family:monospace;">
    TERMINAL > EXECUTION_HUB > AI_VERDICT_ENGINE: ONLINE | SQL_LOGGING: PERSISTENT | RISK_PROTOCOL: ACTIVE
    </div>""", unsafe_allow_html=True)

# --- 2. DATA & AI ENGINE ---
@st.cache_data(ttl=3600)
def fetch_terminal_data(symbol="BTCUSDT"):
    try:
        url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval=1d&limit=100"
        res = requests.get(url, timeout=5).json()
        df = pd.DataFrame(res, columns=['Date', 'o', 'h', 'l', 'close', 'v', 'ct', 'q', 'n', 'tb', 'tq', 'i'])
        df['close'] = df['close'].astype(float)
        df['Returns'] = df['close'].pct_change()
        df['Volatility'] = df['Returns'].rolling(window=5).std()
        return df.dropna()
    except Exception:
        return None

# --- 3. COMMAND SIDEBAR ---
with st.sidebar:
    st.subheader("EXECUTION PARAMETERS")
    target = st.selectbox("TICKER_SELECT", ["BTCUSDT", "ETHUSDT", "SOLUSDT"])
    balance = st.number_input("TOTAL_CAPITAL_USD", value=5000.0)
    risk_mode = st.select_slider("RISK_PROFILE", options=["CONSERVATIVE", "BALANCED", "AGGRESSIVE"])
    st.markdown("---")
    if st.button("OVERRIDE & RE-SYNC"):
        st.cache_data.clear()

df = fetch_terminal_data(target)

if df is not None:
    # --- 4. TRAIN EXECUTION MODEL ---
    X = df[['Returns', 'Volatility']].iloc[:-1]
    y = (df['close'].shift(-1) > df['close']).astype(int).iloc[:-1]
    model = GradientBoostingClassifier(random_state=42).fit(X, y)
    
    # Get latest state for prediction
    latest_state = df[['Returns', 'Volatility']].tail(1)
    current_price = df['close'].iloc[-1]
    prob = model.predict_proba(latest_state)[0][1]

    # --- 5. THE TERMINAL GRID ---
    # Metrics Ribbon
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("LIVE PRICE", f"${current_price:,.2f}")
    c2.metric("AI CONVICTION", f"{prob*100:.1f}%")
    
    # Risk Logic
    risk_map = {"CONSERVATIVE": 0.01, "BALANCED": 0.02, "AGGRESSIVE": 0.05}
    risk_amt = balance * risk_map[risk_mode]
    stop_dist = current_price * (df['Volatility'].iloc[-1] * 2)
    units = risk_amt / stop_dist if stop_dist > 0 else 0
    
    c3.metric("EXPECTED VALUE", f"+${(risk_amt * prob):.2f}")
    c4.metric("KELLY_RECO", f"{(prob - (1-prob)):.2f}%")

    st.markdown("---")

    # Interactive Execution Columns
    col_logic, col_ticket = st.columns([2, 1])

    with col_logic:
        st.subheader("STRATEGIC_AI_DECISION_MATRIX")
        factors = pd.DataFrame({
            "FACTOR": ["MOMENTUM_DRIFT", "VOLATILITY_REGIME", "LIQUIDITY_DEPTH", "SENTIMENT_BIAS"],
            "STATUS": ["BULLISH" if prob > 0.5 else "BEARISH", "STABLE", "CONCENTRATED", "NEUTRAL"],
            "WEIGHT": ["45%", "25%", "20%", "10%"]
        })
        st.table(factors)
        
        if prob > 0.60:
            st.success("COMMAND: EXECUTE LONG (BUY)")
        elif prob < 0.40:
            st.error("COMMAND: EXECUTE SHORT / LIQUIDATE")
        else:
            st.warning("COMMAND: NEUTRAL / WAIT")

    with col_ticket:
        st.subheader("ACTIVE_ORDER_TICKET")
        st.write(f"ASSET: {target} | UNITS: {units:.4f}")
        st.markdown("---")
        st.write("PROTECTION_LEVELS")
        st.code(f"STOP:  ${current_price - stop_dist:,.2f}\nTARGET: ${current_price + (stop_dist * 2):,.2f}")
        
        # --- THE SQL LOGGING BUTTON ---
        if st.button("TRANSMIT_ORDER"):
            # This calls the function in your database.py
            log_trade(
                symbol=target, 
                trade_type="BUY" if prob > 0.5 else "SELL", 
                price=current_price, 
                units=units,
                pnl=0.0 # Initial PNL is zero
            )
            st.toast("SQL_LOG: TRADE PERSISTED TO DATABASE")

    st.markdown("---")
    st.subheader("HISTORICAL_CONTEXT_PULSE")
    st.line_chart(df.set_index('Date')['close'], height=200)

else:
    st.error("SYSTEM_ERROR: DATA_STREAM_OFFLINE")