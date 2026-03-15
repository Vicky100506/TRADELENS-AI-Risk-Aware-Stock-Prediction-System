from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, classification_report


class ModelTrainer:

    @staticmethod
    def train_model(features_df):

        # ==============================
        # Remove non-feature columns
        # ==============================

        ignore_cols = ["Date", "ticker", "target"]

        feature_cols = [c for c in features_df.columns if c not in ignore_cols]

        print("\nUsing features:")
        print(feature_cols)

        # ==============================
        # Prepare dataset
        # ==============================

        X = features_df[feature_cols]
        y = features_df["target"]

        split_index = int(len(X) * 0.8)

        X_train = X.iloc[:split_index]
        X_test = X.iloc[split_index:]

        y_train = y.iloc[:split_index]
        y_test = y.iloc[split_index:]

        # ==============================
        # Model
        # ==============================

        model = XGBClassifier(
            n_estimators=300,
            max_depth=6,
            learning_rate=0.05,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            n_jobs=-1
        )

        # ==============================
        # Train
        # ==============================

        model.fit(X_train, y_train)

        # ==============================
        # Predict
        # ==============================

        preds = model.predict(X_test)

        accuracy = accuracy_score(y_test, preds)

        print("\nModel Performance")
        print("Accuracy:", accuracy)

        print("\nClassification Report:")
        print(classification_report(y_test, preds))

        return model