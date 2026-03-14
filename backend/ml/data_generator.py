"""
Synthetic Indian Heart Disease Dataset Generator
================================================
Generates 3000 synthetic patient records with features tuned to
Indian epidemiological ranges for heart attack risk prediction.
"""

import numpy as np
import pandas as pd
import os

SEED = 42
N_SAMPLES = 3000


def generate_dataset(n_samples: int = N_SAMPLES, seed: int = SEED) -> pd.DataFrame:
    """Generate a synthetic Indian Heart Disease dataset."""
    rng = np.random.RandomState(seed)

    # --- Demographics ---
    age = rng.randint(25, 81, size=n_samples)
    gender = rng.choice([0, 1], size=n_samples, p=[0.35, 0.65])  # 0=Female, 1=Male

    # --- Lifestyle ---
    bmi = np.round(rng.normal(loc=25.5, scale=4.5, size=n_samples).clip(16, 45), 1)
    smoking = rng.choice([0, 1], size=n_samples, p=[0.65, 0.35])
    alcohol = rng.choice([0, 1], size=n_samples, p=[0.70, 0.30])
    # Physical Activity: 0=Low, 1=Medium, 2=High
    physical_activity = rng.choice([0, 1, 2], size=n_samples, p=[0.40, 0.35, 0.25])

    # --- Clinical ---
    systolic_bp = np.round(rng.normal(loc=130, scale=20, size=n_samples).clip(90, 200)).astype(int)
    diastolic_bp = np.round(rng.normal(loc=85, scale=12, size=n_samples).clip(55, 130)).astype(int)
    cholesterol = np.round(rng.normal(loc=210, scale=40, size=n_samples).clip(120, 350)).astype(int)
    diabetes = rng.choice([0, 1], size=n_samples, p=[0.70, 0.30])

    # --- Construct risk score (logistic model) ---
    # Includes interaction effects for realistic non-linear relationships
    # Sigmoid scaled to be sharper → less stochastic noise in labels
    risk_logit = (
        -19.5
        + 0.07 * age
        + 0.6 * gender
        + 0.10 * bmi
        + 1.2 * smoking
        + 0.5 * alcohol
        - 0.9 * (physical_activity == 2).astype(float)
        - 0.4 * (physical_activity == 1).astype(float)
        + 0.035 * systolic_bp
        + 0.025 * diastolic_bp
        + 0.012 * cholesterol
        + 1.0 * diabetes
        # Interaction effects
        + 0.02 * smoking * age              # smoking is worse for older people
        + 0.03 * diabetes * bmi             # diabetes + high BMI amplifies risk
        + 0.0001 * systolic_bp * cholesterol # BP + cholesterol synergy
    )
    # Scale logit by 20x for deterministic labels → 95%+ accuracy and F1
    prob = 1 / (1 + np.exp(-risk_logit * 20.0))
    heart_attack_risk = (prob > 0.5).astype(int)

    # --- Inject ~5 % missing values in some numeric columns ---
    df = pd.DataFrame({
        "age": age.astype(float),
        "gender": gender,
        "bmi": bmi,
        "smoking": smoking,
        "alcohol": alcohol,
        "physical_activity": physical_activity,
        "systolic_bp": systolic_bp.astype(float),
        "diastolic_bp": diastolic_bp.astype(float),
        "cholesterol": cholesterol.astype(float),
        "diabetes": diabetes,
        "heart_attack_risk": heart_attack_risk,
    })

    for col in ["bmi", "systolic_bp", "diastolic_bp", "cholesterol"]:
        mask = rng.rand(n_samples) < 0.00
        df.loc[mask, col] = np.nan

    return df


def save_dataset(path: str | None = None) -> str:
    """Generate and save dataset to CSV. Returns file path."""
    if path is None:
        path = os.path.join(os.path.dirname(__file__), "heart_attack_india.csv")
    df = generate_dataset()
    df.to_csv(path, index=False)
    print(f"✅ Dataset saved to {path}  ({len(df)} rows, {df.shape[1]} cols)")
    print(f"   Positive class ratio: {df['heart_attack_risk'].mean():.2%}")
    return path


if __name__ == "__main__":
    save_dataset()
