"""
XGBoost Model Training
======================
Trains an XGBClassifier on the Indian Heart Disease synthetic dataset.
Outputs Accuracy, Precision, Recall, F1-Score and persists the model.
"""

import os
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from xgboost import XGBClassifier

from backend.ml.data_generator import generate_dataset, save_dataset
from backend.ml.pipeline import HeartDiseasePreprocessor, FEATURE_COLUMNS, TARGET_COLUMN

MODEL_DIR = os.path.dirname(__file__)
MODEL_PATH = os.path.join(MODEL_DIR, "model.pkl")
PREPROCESSOR_PATH = os.path.join(MODEL_DIR, "preprocessor.pkl")


def train_model():
    """Full training pipeline: generate data → preprocess → train → evaluate → save."""

    # 1. Generate dataset
    print("=" * 60)
    print("  CLINICAL DSS — XGBoost Training Pipeline")
    print("=" * 60)

    df = generate_dataset()
    print(f"\n📊 Dataset: {len(df)} samples, {df.shape[1]} features")
    print(f"   Positive class ratio: {df[TARGET_COLUMN].mean():.2%}")
    print(f"   Missing values:\n{df.isnull().sum().to_string()}\n")

    # 2. Train / Test split BEFORE preprocessing (prevent data leakage)
    df_train, df_test = train_test_split(df, test_size=0.2, random_state=42, stratify=df[TARGET_COLUMN])

    # 3. Fit preprocessor on training data
    preprocessor = HeartDiseasePreprocessor()
    X_train, y_train = preprocessor.fit_transform(df_train)

    # Transform test data (no SMOTE)
    X_test = preprocessor.transform(df_test)
    y_test = df_test[TARGET_COLUMN].values

    print(f"🔄 After SMOTE: {len(X_train)} training samples")
    print(f"   Test set: {len(X_test)} samples\n")

    # 4. Train XGBoost
    model = XGBClassifier(
        n_estimators=300,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_alpha=0.1,
        reg_lambda=1.0,
        random_state=42,
        eval_metric="logloss",
    )
    model.fit(X_train, y_train, verbose=False)

    # 5. Evaluate
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]

    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)

    print("━" * 40)
    print("  MODEL EVALUATION METRICS")
    print("━" * 40)
    print(f"  Accuracy  : {acc:.4f}")
    print(f"  Precision : {prec:.4f}")
    print(f"  Recall    : {rec:.4f}")
    print(f"  F1-Score  : {f1:.4f}")
    print("━" * 40)
    print(f"\n{classification_report(y_test, y_pred, target_names=['Low Risk', 'High Risk'])}")

    # 6. Save model and preprocessor
    joblib.dump(model, MODEL_PATH)
    joblib.dump(preprocessor, PREPROCESSOR_PATH)
    print(f"💾 Model saved to {MODEL_PATH}")
    print(f"💾 Preprocessor saved to {PREPROCESSOR_PATH}")

    # Also save the dataset for reference
    csv_path = os.path.join(MODEL_DIR, "heart_attack_india.csv")
    df.to_csv(csv_path, index=False)
    print(f"💾 Dataset saved to {csv_path}")

    return model, preprocessor


if __name__ == "__main__":
    train_model()
