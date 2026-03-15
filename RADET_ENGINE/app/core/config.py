"""
Global Configuration for RADET / TRADELENS AI
"""


class Settings:

    # ==========================================
    # API SETTINGS
    # ==========================================

    API_TITLE = "TRADELENS AI"
    API_DESCRIPTION = "AI-powered stock prediction and decision engine"
    API_VERSION = "1.0.0"

    # ==========================================
    # API KEYS
    # ==========================================

    FINNHUB_API_KEY = "YOUR_FINNHUB_KEY"

    # ==========================================
    # MODEL CONFIG
    # ==========================================

    MODEL_PATH = "saved_models/tradelens_model.pkl"

    # ==========================================
    # FEATURE COLUMNS
    # MUST match feature_engineering.py
    # ==========================================

    FEATURE_COLUMNS = [
        "Open",
        "High",
        "Low",
        "Close",
        "Volume",
        "returns_1",
        "returns_5",
        "returns_10",
        "volatility_10",
        "volatility_20",
        "momentum_5",
        "momentum_10",
        "momentum_20",
        "sma_10",
        "sma_20",
        "ema_10",
        "ema_20",
        "rsi_14",
        "atr_14"
    ]

    # ==========================================
    # DATA SETTINGS
    # ==========================================

    DEFAULT_LOOKBACK_PERIOD = "6mo"
    TRAINING_PERIOD = "5y"

    # ==========================================
    # DECISION ENGINE THRESHOLDS
    # ==========================================

    BUY_THRESHOLD = 0.60
    SELL_THRESHOLD = 0.40

    # ==========================================
    # RISK ENGINE SETTINGS
    # ==========================================

    VAR_CONFIDENCE_LEVEL = 0.95
    CVAR_CONFIDENCE_LEVEL = 0.95


settings = Settings()