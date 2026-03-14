"""
SHAP Explainability Layer
=========================
Generates SHAP waterfall plots and feature importance dictionaries
for individual predictions.
"""

import io
import base64
import os
import joblib
import numpy as np
import pandas as pd
import shap
import matplotlib
matplotlib.use("Agg")  # non-interactive backend
import matplotlib.pyplot as plt

from backend.ml.pipeline import FEATURE_COLUMNS

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")
PREPROCESSOR_PATH = os.path.join(os.path.dirname(__file__), "preprocessor.pkl")

# Human-readable feature labels for the plot
FEATURE_LABELS = {
    "age": "Age",
    "gender": "Gender (1=M)",
    "bmi": "BMI",
    "smoking": "Smoking",
    "alcohol": "Alcohol",
    "physical_activity": "Physical Activity",
    "systolic_bp": "Systolic BP",
    "diastolic_bp": "Diastolic BP",
    "cholesterol": "Total Cholesterol",
    "diabetes": "Diabetes",
}


class ShapExplainer:
    """Wraps SHAP TreeExplainer for the trained XGBoost model."""

    def __init__(self):
        self.model = joblib.load(MODEL_PATH)
        self.preprocessor = joblib.load(PREPROCESSOR_PATH)
        self.explainer = shap.TreeExplainer(self.model)

    def explain(self, input_dict: dict) -> dict:
        """
        Generate SHAP explanation for a single patient.

        Args:
            input_dict: raw patient features (unscaled)

        Returns:
            {
                "risk_score": float (0-100),
                "risk_label": str,
                "shap_image": str (base64 PNG),
                "feature_importances": dict[str, float],
            }
        """
        # Preprocess
        X = self.preprocessor.transform_single(input_dict)

        # Predict probability
        prob = self.model.predict_proba(X)[0, 1]
        risk_score = round(float(prob) * 100, 1)
        risk_label = (
            "Low Risk" if risk_score < 30 else
            "Moderate Risk" if risk_score < 60 else
            "High Risk"
        )

        # SHAP values
        shap_values = self.explainer(X)

        # Build feature importance dict with readable labels
        feature_importances = {}
        for i, col in enumerate(FEATURE_COLUMNS):
            label = FEATURE_LABELS.get(col, col)
            feature_importances[label] = round(float(shap_values.values[0, i]), 4)

        # Generate waterfall plot
        shap_image = self._waterfall_plot(shap_values, input_dict)

        return {
            "risk_score": risk_score,
            "risk_label": risk_label,
            "shap_image": shap_image,
            "feature_importances": feature_importances,
        }

    def _waterfall_plot(self, shap_values, input_dict: dict) -> str:
        """Render SHAP waterfall plot to base64 PNG string."""
        # Replace feature names with readable labels + actual values
        display_data = shap_values[0]
        new_feature_names = []
        for col in FEATURE_COLUMNS:
            label = FEATURE_LABELS.get(col, col)
            val = input_dict.get(col, "?")
            new_feature_names.append(f"{label} = {val}")
        display_data.feature_names = new_feature_names

        fig, ax = plt.subplots(figsize=(10, 6))
        plt.sca(ax)
        shap.plots.waterfall(display_data, max_display=10, show=False)
        plt.title("Feature Contributions to Heart Attack Risk", fontsize=14, fontweight="bold", pad=20)
        plt.tight_layout()

        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        buf.seek(0)
        return base64.b64encode(buf.read()).decode("utf-8")
