from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.config import settings
from app.services.data_layer.data_layer import get_latest_data
from app.services.features.feature_engineering import generate_features
from app.services.models.model_loader import get_model
from app.services.risk_engine import calculate_risk_metrics
from app.services.regime_engine import detect_market_regime
from app.services.decision_engine import generate_decision
from app.explainability import ExplainabilityEngine


router = APIRouter()


class PredictionRequest(BaseModel):
    ticker: str


@router.post("/predict")
def predict(request: PredictionRequest):

    ticker = request.ticker.strip().upper()

    # --------------------------------------------
    # Load Model
    # --------------------------------------------

    model = get_model()

    # --------------------------------------------
    # Fetch Market Data
    # --------------------------------------------

    try:
        df = get_latest_data(ticker)

    except ValueError:
        raise HTTPException(
            status_code=400,
            detail=f"Ticker '{ticker}' not found. Please check the symbol."
        )

    if df is None or len(df) < 50:
        raise HTTPException(
            status_code=400,
            detail="Not enough data available for prediction"
        )

    # --------------------------------------------
    # Feature Engineering
    # --------------------------------------------

    features = generate_features(df)
    features = features.dropna()

    if len(features) == 0:
        raise HTTPException(
            status_code=400,
            detail="Feature generation failed"
        )

    latest = features.iloc[-1]

    X = latest[settings.FEATURE_COLUMNS].values.reshape(1, -1)

    # --------------------------------------------
    # Model Prediction
    # --------------------------------------------

    pred = int(model.predict(X)[0])
    prob = float(model.predict_proba(X)[0][1])

    prediction = "UP" if pred == 1 else "DOWN"

    # --------------------------------------------
    # Risk Metrics
    # --------------------------------------------

    risk = calculate_risk_metrics(df)

    # --------------------------------------------
    # Market Regime
    # --------------------------------------------

    regime, regime_confidence = detect_market_regime(df)
    regime_confidence = float(regime_confidence)

    # --------------------------------------------
    # Decision Engine
    # --------------------------------------------

    decision, reason = generate_decision(
        prediction,
        prob,
        risk,
        regime
    )

    # --------------------------------------------
    # Explainability
    # --------------------------------------------

    explanation = ExplainabilityEngine.generate_explanation(
        ticker,
        prob,
        regime,
        regime_confidence,
        risk,
        decision,
        reason
    )

    # --------------------------------------------
    # JSON Response
    # --------------------------------------------

    return {
        "ticker": ticker,
        "prediction": prediction,
        "confidence": prob,
        "regime": regime,
        "regime_confidence": regime_confidence,
        "decision": decision,
        "reason": reason,
        "risk": risk,
        "explanation": explanation
    }