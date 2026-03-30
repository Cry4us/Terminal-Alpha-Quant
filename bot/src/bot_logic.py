import pandas as pd
import pandas_ta as ta

class TradingStrategy:
    def __init__(self, rsi_period=14, ema_period=200):
        self.rsi_period = rsi_period
        self.ema_period = ema_period

    def calculate_indicators(self, df):
        """Adds RSI and EMA to the dataframe."""
        # RSI: Identifies if a coin is oversold (<30) or overbought (>70)
        df['RSI'] = ta.rsi(df['close'], length=self.rsi_period)
        
        # EMA: Identifies the long-term trend
        df['EMA_200'] = ta.ema(df['close'], length=self.ema_period)
        return df

    def check_signals(self, df):
        """Returns BUY, SELL, or HOLD based on strategy."""
        last_row = df.iloc[-1]
        
        # Strategy: Buy only if trend is UP (Price > EMA) and RSI is LOW (<30)
        if last_row['close'] > last_row['EMA_200'] and last_row['RSI'] < 30:
            return "🚀 BUY SIGNAL"
        elif last_row['RSI'] > 70:
            return "⚠️ SELL SIGNAL"
        else:
            return "⚖️ HOLDING"