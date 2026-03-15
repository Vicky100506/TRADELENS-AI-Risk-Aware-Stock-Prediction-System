import joblib
from pathlib import Path
from app.core.config import settings


MODEL_PATH = Path(settings.MODEL_PATH)

_model = None


def get_model():
    """
    Load TRADELENS model once and reuse it for all API calls.
    """

    global _model

    if _model is None:

        if not MODEL_PATH.exists():
            raise FileNotFoundError(
                f"Model not found at {MODEL_PATH}. Train model first using train_once.py"
            )

        print("🚀 Loading TRADELENS model...")
        _model = joblib.load(MODEL_PATH)

    return _model