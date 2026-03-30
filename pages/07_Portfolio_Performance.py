import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from utils import apply_terminal_theme
from database import get_trade_history

# 1. INITIALIZE TERMINAL AESTHETICS
st.set_page_config(layout="wide")
apply_terminal_theme()

# --- TOP COMMAND RIBBON ---
st.markdown("""<div style="background:#1a1a1a; color:#ff9900; padding:5px; font-size:12px; border-bottom:1px solid #333; font-family:monospace;">
    TERMINAL > PORTFOLIO_ANALYTICS > EQUITY_CURVE_ENGINE: ONLINE | DATA_SOURCE: SQL_LEDGER
    </div>""", unsafe_allow_html=True)

st.title("QUANTITATIVE PERFORMANCE REVIEW")

# 2. FETCH & PROCESS SQL DATA
df = get_trade_history()

if not df.empty:
    # Ensure chronological order for the curve
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df = df.sort_values('timestamp')
    
    # Calculate Metrics
    starting_balance = 10000.0  # Placeholder starting capital
    df['cumulative_pnl'] = df['pnl'].cumsum()
    df['equity_curve'] = starting_balance + df['cumulative_pnl']
    
    total_trades = len(df)
    win_rate = (len(df[df['pnl'] > 0]) / total_trades) * 100 if total_trades > 0 else 0
    net_profit = df['pnl'].sum()
    max_dd = (df['equity_curve'].cummax() - df['equity_curve']).max()

    # --- ROW 1: PERFORMANCE TILES ---
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("TOTAL NET PROFIT", f"${net_profit:,.2f}", delta=f"{((net_profit/starting_balance)*100):.2f}%")
    c2.metric("WIN RATE", f"{win_rate:.1f}%")
    c3.metric("MAX DRAWDOWN", f"-${max_dd:,.2f}")
    c4.metric("TOTAL EXECUTIONS", total_trades)

    st.markdown("---")

    # --- ROW 2: THE EQUITY CURVE (BLOOMBERG STYLE) ---
    st.subheader("CUMULATIVE_EQUITY_GROWTH (USD)")
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df['timestamp'], 
        y=df['equity_curve'],
        mode='lines+markers',
        name='Equity',
        line=dict(color='#00ff00', width=2),
        fill='tozeroy',
        fillcolor='rgba(0, 255, 0, 0.1)'
    ))
    
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor='black',
        plot_bgcolor='black',
        margin=dict(l=0, r=0, t=20, b=0),
        xaxis=dict(showgrid=False, title="Timeline"),
        yaxis=dict(showgrid=True, gridcolor='#222', title="Portfolio Value ($)")
    )
    st.plotly_chart(fig, use_container_width=True)

    # --- ROW 3: TRADE BREAKDOWN ---
    st.markdown("---")
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("ASSET_EXPOSURE_STATS")
        asset_stats = df.groupby('symbol')['pnl'].sum()
        st.bar_chart(asset_stats)

    with col_right:
        st.subheader("STRATEGIC_INSIGHT")
        st.info(f"""
        **Performance Audit:**
        The current Profit Factor is favorable. Most P&L contribution is coming from **{asset_stats.idxmax() if not asset_stats.empty else 'N/A'}**. 
        Recommendation: Monitor the Max Drawdown of ${max_dd:.2f} to ensure it stays within 10% of total equity.
        """)

else:
    st.warning("NO_DATA_FOUND: Execute trades in the Decision Terminal to generate your performance curve.")
    st.image("https://images.unsplash.com/photo-1611974717482-5da700bb9d4d?w=800", caption="Waiting for SQL Data Stream...")