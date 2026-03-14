"""
ML Preprocessing Pipeline
==========================
Handles missing values via IterativeImputer and class balancing via SMOTE.
"""

import numpy as np
import pandas as pd
from sklearn.experimental import enable_iterative_imputer  # noqa: F401
from sklearn.impute import IterativeImputer
from sklearn.preprocessing import StandardScaler
from imblearn.over_sampling import SMOTE

FEATURE_COLUMNS = [
    "age", "gender", "bmi", "smoking", "alcohol",
    "physical_activity", "systolic_bp", "diastolic_bp",
    "cholesterol", "diabetes",
]

TARGET_COLUMN = "heart_attack_risk"

# Columns that need scaling
CONTINUOUS_COLS = ["age", "bmi", "systolic_bp", "diastolic_bp", "cholesterol"]


class HeartDiseasePreprocessor:
    """End-to-end preprocessing: imputation → scaling → SMOTE."""

    def __init__(self):
        self.imputer = IterativeImputer(max_iter=10, random_state=42)
        self.scaler = StandardScaler()
        self._is_fitted = False

    def fit_transform(self, df: pd.DataFrame):
        """Fit on training data and return (X, y) with SMOTE applied."""
        X = df[FEATURE_COLUMNS].copy()
        y = df[TARGET_COLUMN].values

        # 1. Iterative Imputation
        X_imputed = pd.DataFrame(
            self.imputer.fit_transform(X),
            columns=FEATURE_COLUMNS,
        )

        # 2. Standard Scaling on continuous features
        X_imputed[CONTINUOUS_COLS] = self.scaler.fit_transform(X_imputed[CONTINUOUS_COLS])

        # 3. SMOTE for class balancing
        smote = SMOTE(random_state=42)
        X_resampled, y_resampled = smote.fit_resample(X_imputed, y)

        self._is_fitted = True
        return X_resampled, y_resampled

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Transform new data (no SMOTE, no refit)."""
        if not self._is_fitted:
            raise RuntimeError("Preprocessor not fitted. Call fit_transform first.")

        X = df[FEATURE_COLUMNS].copy()
        X_imputed = pd.DataFrame(
            self.imputer.transform(X),
            columns=FEATURE_COLUMNS,
        )
        X_imputed[CONTINUOUS_COLS] = self.scaler.transform(X_imputed[CONTINUOUS_COLS])
        return X_imputed

    def transform_single(self, input_dict: dict) -> pd.DataFrame:
        """Transform a single patient record (dict) → DataFrame row."""
        row = pd.DataFrame([input_dict])[FEATURE_COLUMNS]
        return self.transform(row)
