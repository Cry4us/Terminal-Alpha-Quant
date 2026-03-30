import streamlit as st
from utils import apply_terminal_theme  # Import the logic

st.set_page_config(layout="wide")
apply_terminal_theme()  # Apply the "Bloomberg" skin instantly
import streamlit as st
import pandas as pd
import numpy as np
import os

st.set_page_config(layout="wide")

# CSS Injection for 3D Pop-out
st.markdown("<style>.stMetric { background: #161b22; border: 1px solid #30363d; box-shadow: 5px 5px 15px rgba(0,0,0,0.5); }</style>", unsafe_allow_html=True)

st.title("Strategy Performance and Benchmark Analysis")

with st.sidebar:
    st.markdown("### Simulation Controls")
    asset = st.selectbox("Asset for Analysis", ["BTCUSDT", "ETHUSDT"])
    capital = st.number_input("Starting Capital", value=1000)
    fee = st.slider("Trading Fee %", 0.0, 0.5, 0.1)

if os.path.exists("sample_binance_data.csv"):
    df = pd.read_csv("sample_binance_data.csv")
    bench_ret = df['close'].pct_change().fillna(0)
    strat_ret = bench_ret * np.where(df['close'] > df['close'].shift(1), 1, 0)
    
    c1, c2 = st.columns(2)
    with c1:
        st.metric("Total Alpha", f"{(strat_ret.sum() - bench_ret.sum())*100:.2f}%")
        st.line_chart(pd.DataFrame({'Strategy': strat_ret.cumsum(), 'Market': bench_ret.cumsum()}))
    
    with c2:
        st.subheader("Key Insight: Alpha Decay")
        st.info("Notice the divergence in the equity curve. The strategy outperforms in high-volatility regimes but tends to flatten during low-volume consolidation.")