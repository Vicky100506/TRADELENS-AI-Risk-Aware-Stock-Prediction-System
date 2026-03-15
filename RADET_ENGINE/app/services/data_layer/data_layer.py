"""
Production Smart Hybrid Data Layer
----------------------------------
• Historical data via yfinance
• Optional real-time + candles via Finnhub
• Safe for REST API usage
• Includes fallback logic
• Multi-stock loader for model training
"""

import yfinance as yf
import finnhub
import pandas as pd
import time
from typing import Dict, Optional

from app.core.config import settings


class DataLayer:

    def __init__(
        self,
        finnhub_api_key: Optional[str] = None,
        max_calls_per_minute: int = 60
    ):

        self.max_calls_per_minute = max_calls_per_minute
        self.call_delay = 60 / max_calls_per_minute

        api_key = finnhub_api_key or getattr(settings, "FINNHUB_API_KEY", None)

        if api_key:
            self.finnhub_client = finnhub.Client(api_key=api_key)
        else:
            self.finnhub_client = None


    # ==========================================================
    # 1️⃣ HISTORICAL DATA (PRIMARY FOR MODEL / API)
    # ==========================================================

    def get_latest_data(
        self,
        ticker: str,
        period: str = "6mo"
    ) -> pd.DataFrame:

        """
        Fetch historical OHLCV data using yfinance
        """

        df = yf.download(
            ticker,
            period=period,
            auto_adjust=True,
            progress=False
        )

        if df.empty:
            raise ValueError(f"No data found for {ticker}")

        df.reset_index(inplace=True)
        df.rename(columns={"Date": "date"}, inplace=True)

        df.sort_values("date", inplace=True)
        df.dropna(inplace=True)

        return df


    # ==========================================================
    # 2️⃣ FINNHUB HISTORICAL CANDLES (OPTIONAL)
    # ==========================================================

    def get_finnhub_candles(
        self,
        ticker: str,
        resolution: str = "D",
        days: int = 180
    ) -> pd.DataFrame:

        """
        Alternative historical candles using Finnhub
        """

        if not self.finnhub_client:
            raise ValueError("Finnhub API key not configured")

        now = int(time.time())
        past = now - (days * 86400)

        candles = self.finnhub_client.stock_candles(
            ticker,
            resolution,
            past,
            now
        )

        if candles["s"] != "ok":
            raise ValueError("Finnhub candle data unavailable")

        df = pd.DataFrame({
            "date": pd.to_datetime(candles["t"], unit="s"),
            "Open": candles["o"],
            "High": candles["h"],
            "Low": candles["l"],
            "Close": candles["c"],
            "Volume": candles["v"]
        })

        time.sleep(self.call_delay)

        return df


    # ==========================================================
    # 3️⃣ REAL-TIME QUOTE
    # ==========================================================

    def get_realtime_quote(self, ticker: str) -> Dict:

        if not self.finnhub_client:
            raise ValueError("Finnhub API key not configured")

        quote = self.finnhub_client.quote(ticker)

        time.sleep(self.call_delay)

        return {
            "ticker": ticker,
            "current_price": quote.get("c"),
            "high": quote.get("h"),
            "low": quote.get("l"),
            "open": quote.get("o"),
            "previous_close": quote.get("pc"),
            "timestamp": quote.get("t")
        }


    # ==========================================================
    # 4️⃣ SMART HYBRID FETCH
    # ==========================================================

    def get_data(
        self,
        ticker: str,
        use_finnhub: bool = False
    ) -> pd.DataFrame:

        """
        Smart fetch with fallback
        """

        if use_finnhub and self.finnhub_client:
            try:
                return self.get_finnhub_candles(ticker)
            except Exception:
                pass

        return self.get_latest_data(ticker)


# ==========================================================
# Singleton Instance (Used Across API)
# ==========================================================

data_layer = DataLayer()


# ==========================================================
# Convenience Function for API usage
# ==========================================================

def get_latest_data(ticker: str) -> pd.DataFrame:
    return data_layer.get_latest_data(ticker)


# ==========================================================
# 5️⃣ LOAD MULTI-STOCK DATA (FOR MODEL TRAINING)
# ==========================================================

def load_sp100_data(period="5y"):

    tickers = [
        "AAPL","MSFT","NVDA","AMZN","GOOGL","META","TSLA",
        "AMD","INTC","QCOM","AVGO","TXN",
        "JPM","BAC","GS","MS","V","MA",
        "UNH","JNJ","PFE","MRK","ABBV",
        "WMT","COST","HD","NKE","LOW",
        "XOM","CVX","COP",
        "CAT","BA","GE","HON",
        "NFLX","DIS","PYPL","ADBE","CRM"
    ]

    all_data = []

    print(f"\nLoading {len(tickers)} stocks...\n")

    for ticker in tickers:

        df = yf.download(
            ticker,
            period=period,
            auto_adjust=True,
            progress=False
        )

        if df.empty:
            continue

        df = df.reset_index()

        # flatten any multiindex
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        df = df[["Date","Open","High","Low","Close","Volume"]]

        df["ticker"] = ticker

        all_data.append(df)

    combined = pd.concat(all_data, ignore_index=True)

    combined.sort_values(["ticker","Date"], inplace=True)

    print("\nCombined dataset shape:", combined.shape)

    return combined