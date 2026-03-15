"""
TRADELENS AI
Training Pipeline
"""

import os
import joblib

from app.services.data_layer.data_layer import load_sp100_data
from app.services.features.feature_engineering import generate_features
from app.services.models.model_trainer import ModelTrainer


# =====================================================
# TRAIN FUNCTION
# =====================================================

def train():

    print("\n==========================================")
    print("TRADELENS AI - TRAINING PIPELINE")
    print("==========================================\n")

    # -------------------------------------------------
    # 1. Load Data
    # -------------------------------------------------

    print("Loading stock universe...\n")

    data = load_sp100_data()

    if data is None or len(data) == 0:
        raise ValueError("No data loaded")

    print("Data loaded successfully")
    print("Rows:", len(data))


    # -------------------------------------------------
    # 2. Generate Features
    # -------------------------------------------------

    print("\nGenerating features...")

    features_df = generate_features(data)

    if features_df is None or len(features_df) == 0:
        raise ValueError("Feature generation failed")

    print("Feature dataset shape:", features_df.shape)


    # -------------------------------------------------
    # 3. Train Model
    # -------------------------------------------------

    print("\nTraining model...")

    model = ModelTrainer.train_model(features_df)

    print("\nModel training completed")


    # -------------------------------------------------
    # 4. Save Model
    # -------------------------------------------------

    print("\nSaving model...")

    # Create folder if it doesn't exist
    os.makedirs("saved_models", exist_ok=True)

    model_path = "saved_models/tradelens_model.pkl"

    joblib.dump(model, model_path)

    print("Model saved to:", model_path)


    print("\n==========================================")
    print("TRAINING COMPLETE")
    print("==========================================\n")


# =====================================================
# RUN TRAINING
# =====================================================

if __name__ == "__main__":
    train()