import streamlit as st

def apply_terminal_theme():
    st.markdown("""
        <style>
        /* PAGE SWITCH ANIMATION */
        @keyframes scanlineFade {
            0% { opacity: 0; filter: brightness(2); }
            100% { opacity: 1; filter: brightness(1); }
        }
        .stApp {
            animation: scanlineFade 0.4s ease-out;
            background-color: #000000;
            color: #d1d1d1;
            font-family: 'Courier New', monospace;
        }

        /* DATA DENSITY & SIDEBAR */
        .block-container { padding: 1rem 2rem; max-width: 98%; }
        [data-testid="stSidebar"] { background-color: #0d0d0d; border-right: 1px solid #333; }
        [data-testid="stSidebar"] * { color: #ff9900 !important; }
        
        /* METRICS & HEADERS */
        .stMetric { background: #0d0d0d; border-left: 3px solid #ff9900; padding: 10px !important; }
        h1, h2, h3 { color: #ff9900 !important; text-transform: uppercase; border-bottom: 1px solid #333; }
        
        /* HIDE STREAMLIT DEFAULTS */
        [data-testid="stHeader"] { display: none !important; }
        footer { visibility: hidden; }
        </style>
    """, unsafe_allow_html=True)