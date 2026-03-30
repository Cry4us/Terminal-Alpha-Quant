import sqlite3
import pandas as pd
from datetime import datetime

DB_NAME = "trading_suite.db"

def init_db():
    """Initializes the database and creates tables if they don't exist."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    # Table for Trade History
    c.execute('''CREATE TABLE IF NOT EXISTS trades
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  timestamp DATETIME,
                  symbol TEXT,
                  type TEXT,
                  price REAL,
                  units REAL,
                  pnl REAL)''')
    # Table for Account Balance history (to track growth)
    c.execute('''CREATE TABLE IF NOT EXISTS portfolio_history
                 (timestamp DATETIME, balance REAL)''')
    conn.commit()
    conn.close()

def log_trade(symbol, trade_type, price, units, pnl=0.0):
    """Saves an executed trade to the SQL database."""
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("INSERT INTO trades (timestamp, symbol, type, price, units, pnl) VALUES (?, ?, ?, ?, ?, ?)",
              (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), symbol, trade_type, price, units, pnl))
    conn.commit()
    conn.close()

def get_trade_history():
    """Fetches all trades into a Pandas DataFrame for analysis."""
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM trades ORDER BY timestamp DESC", conn)
    conn.close()
    return df
def get_db_status():
    """Verifies if the SQL engine is responsive."""
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.execute("SELECT 1") # A simple 'ping' query
        conn.close()
        return "🟢 ONLINE"
    except Exception:
        return "🔴 OFFLINE"