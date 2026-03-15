import numpy as np
import pandas as pd


# =====================================================
# Helper
# =====================================================

def to_scalar(value):
    if hasattr(value, "iloc"):
        value = value.iloc[0]
    return float(value)


class RegimeEngine:
    """
    Detects market regime using rolling volatility.

    Regimes:
    - Stable
    - Neutral
    - Volatile
    """

    @staticmethod
    def detect_market_regime(df: pd.DataFrame):

        if df is None or df.empty:
            return "Neutral", 0.5

        if "Close" not in df.columns:
            return "Neutral", 0.5

        if len(df) < 30:
            return "Neutral", 0.5

        returns = df["Close"].pct_change().dropna()

        if len(returns) < 20:
            return "Neutral", 0.5

        volatility_series = returns.rolling(20).std().dropna()

        if volatility_series.empty:
            return "Neutral", 0.5

        volatility = to_scalar(volatility_series.iloc[-1])

        if np.isnan(volatility):
            return "Neutral", 0.5

        if volatility > 0.035:
            regime = "Volatile"
            confidence = min(volatility / 0.05, 1.0)

        elif volatility < 0.015:
            regime = "Stable"
            confidence = min((0.02 - volatility) / 0.02, 1.0)

        else:
            regime = "Neutral"
            confidence = 0.6

        return regime, float(confidence)


# =====================================================
# Wrapper used by FastAPI
# =====================================================

def detect_market_regime(df: pd.DataFrame):
    return RegimeEngine.detect_market_regime(df)