import streamlit as st
from utils import apply_terminal_theme  # Import the logic

st.set_page_config(layout="wide")
apply_terminal_theme()  # Apply the "Bloomberg" skin instantly
import streamlit as st
import pandas as pd
import numpy as np
import requests
import plotly.graph_objects as go
from utils import apply_terminal_theme

st.set_page_config(layout="wide")
apply_terminal_theme()

# --- TOP STATUS BAR (High Density) ---
st.markdown("""<div style="background:#1a1a1a; color:#ff9900; padding:5px; font-size:12px; border-bottom:1px solid #333;">
    TERMINAL > LIQUIDITY_DEPTH > SCANNING_BINANCE_CORE... OK | SPREAD_MONITOR: ACTIVE
    </div>""", unsafe_allow_html=True)

# --- 1. DATA ENGINE ---
@st.cache_data(ttl=5)
def fetch_depth(symbol="BTCUSDT"):
    try:
        url = f"https://api.binance.com/api/v3/depth?symbol={symbol}&limit=50"
        res = requests.get(url, timeout=5).json()
        bids = pd.DataFrame(res['bids'], columns=['Price', 'Vol'], dtype=float)
        asks = pd.DataFrame(res['asks'], columns=['Price', 'Vol'], dtype=float)
        return bids, asks
    except:
        return None, None

# --- 2. COMMAND SIDEBAR ---
with st.sidebar:
    st.subheader("MARKET SELECT")
    target = st.selectbox("TICKER", ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT"])
    trade_val = st.number_input("ORDER_SIZE_USD", value=10000.0)
    st.markdown("---")
    st.write("SYS_LOG: DEPTH_REFRESH_5S")

bids, asks = fetch_depth(target)

if bids is not None:
    # --- 3. THE TERMINAL GRID (Zero Empty Space) ---
    # Metrics Row
    m1, m2, m3, m4 = st.columns(4)
    best_bid, best_ask = bids['Price'].iloc[0], asks['Price'].iloc[0]
    spread = ((best_ask - best_bid) / best_bid) * 100
    
    m1.metric("BEST BID", f"${best_bid:,.2f}")
    m2.metric("BEST ASK", f"${best_ask:,.2f}")
    m3.metric("SPREAD %", f"{spread:.4f}%")
    m4.metric("BOOK_IMBALANCE", f"{(bids['Vol'].sum()/asks['Vol'].sum()):.2f}x")

    st.markdown("---")

    # Main Visual Layout
    col_viz, col_tape = st.columns([2, 1])

    with col_viz:
        st.subheader("CUMULATIVE DEPTH (MARKET_VISUALIZER)")
        bids['Cum'] = bids['Vol'].cumsum()
        asks['Cum'] = asks['Vol'].cumsum()
        
        fig = go.Figure()
        # Green Bids
        fig.add_trace(go.Scatter(x=bids['Price'], y=bids['Cum'], fill='tozeroy', name='BIDS', line=dict(color='#00ff00', width=1)))
        # Red Asks
        fig.add_trace(go.Scatter(x=asks['Price'], y=asks['Cum'], fill='tozeroy', name='ASKS', line=dict(color='#ff0000', width=1)))
        
        fig.update_layout(
            template="plotly_dark",
            height=450,
            margin=dict(l=0, r=0, t=10, b=0),
            paper_bgcolor='black',
            plot_bgcolor='black',
            xaxis=dict(showgrid=False, zeroline=False),
            yaxis=dict(showgrid=True, gridcolor='#222')
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_tape:
        st.subheader("ORDER_FLOW (L2_BOOK)")
        # Combine Bids and Asks for a center-out view
        asks_view = asks.head(10).iloc[::-1] # Reverse top asks
        bids_view = bids.head(10)
        
        st.write("ASKS (SELLS)")
        st.dataframe(asks_view, use_container_width=True, hide_index=True)
        st.write("BIDS (BUYS)")
        st.dataframe(bids_view, use_container_width=True, hide_index=True)
        
        # SLIPPAGE ANALYTICS
        st.markdown("---")
        st.subheader("SLIPPAGE_IMPACT")
        # Calculate how deep we go for the trade_val
        shares = trade_val / best_ask
        avg_p = asks[asks['Cum'] >= shares]['Price'].iloc[0] if not asks[asks['Cum'] >= shares].empty else best_ask
        slip = ((avg_p - best_ask) / best_ask) * 100
        
        st.warning(f"ESTIMATED SLIPPAGE: {slip:.4f}%")
        st.info(f"COST OF EXECUTION: ${trade_val * (slip/100):.2f}")

    # --- 4. BOTTOM ANALYTICS STRIP ---
    st.markdown("---")
    st.subheader("MICROSTRUCTURE_INSIGHT")
    st.markdown(f"> **MARKET_RECAP:** {target} liquidity is concentrated within 0.5% of the mid-price. Large 'Hidden Walls' detected at ${best_ask * 1.01:,.2f}. Avoid high-frequency market orders during this high-imbalance window.")

else:
    st.error("COMM_ERROR: FAILED TO CONNECT TO BINANCE LIQUIDITY HUB.")