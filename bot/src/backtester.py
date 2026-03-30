import pandas as pd
import numpy as np

def calculate_metrics(df, initial_capital=1000):
    # 1. Calculate Daily Returns
    df['returns'] = df['close'].pct_change()
    
    # 2. Cumulative Returns (Wealth Index)
    df['wealth_index'] = initial_capital * (1 + df['returns']).cumprod()
    
    # 3. Sharpe Ratio (Annualized)
    avg_return = df['returns'].mean()
    volatility = df['returns'].std()
    sharpe_ratio = (avg_return / volatility) * np.sqrt(252) if volatility != 0 else 0
    
    # 4. Max Drawdown
    df['previous_peaks'] = df['wealth_index'].cummax()
    df['drawdown'] = (df['wealth_index'] - df['previous_peaks']) / df['previous_peaks']
    max_drawdown = df['drawdown'].min()
    
    return sharpe_ratio, max_drawdown, df['wealth_index'].iloc[-1]