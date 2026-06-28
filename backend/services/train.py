import os
import sys
import pickle
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier, XGBRegressor

# Setup logging manually for script visibility
import logging
logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s - %(message)s')

from backend.services.feature_engineering import FeatureEngineering

# Constants
RAW_DATA_PATH = "data/raw_underwriting_data.csv"
MODELS_DIR = "backend/models"

NUMERICAL_FEATURES = [
    "applicant_age", "vehicle_age", "annual_mileage", "driving_experience", 
    "previous_claims", "claim_amount_history", "credit_score", 
    "accidents_last_5_years", "violations_last_5_years"
]
CATEGORICAL_FEATURES = ["gender", "state", "vehicle_type", "policy_type"]
ENGINEERED_NUMERICAL_FEATURES = [
    "claim_frequency_ratio", "customer_risk_index", "vehicle_risk_index", 
    "driver_behavior_score", "fraud_risk_index", "premium_risk_multiplier"
]

def generate_and_clean_data(num_records=15000) -> pd.DataFrame:
    logging.info("Generating synthetic raw dataset...")
    np.random.seed(42)
    
    app_ids = [f"APP-{100000 + i}" for i in range(num_records)]
    ages = np.random.randint(18, 76, size=num_records)
    genders = np.random.choice(["Male", "Female", "Non-Binary"], size=num_records)
    states = np.random.choice(["CA", "NY", "TX", "FL", "IL"], size=num_records)
    vehicle_types = np.random.choice(["SUV", "Sedan", "Truck", "Sports", "Coupe"], size=num_records)
    vehicle_ages = np.random.randint(0, 20, size=num_records)
    annual_mileage = np.random.normal(12000, 3500, size=num_records).astype(int)
    annual_mileage = np.clip(annual_mileage, 1000, 80000)
    
    # Enforce driving experience constraint: driving experience <= age - 16
    driving_experience = []
    for age in ages:
        max_exp = max(0, age - 16)
        driving_experience.append(np.random.randint(0, max_exp + 1) if max_exp > 0 else 0)
    driving_experience = np.array(driving_experience)
    
    previous_claims = np.random.choice([0, 1, 2, 3, 4], size=num_records, p=[0.62, 0.23, 0.09, 0.04, 0.02])
    
    claim_history = []
    for claims in previous_claims:
        claim_history.append(0.0 if claims == 0 else float(np.random.exponential(scale=3000) * claims))
    claim_history = np.array(claim_history)
    
    policy_types = np.random.choice(["Basic", "Standard", "Premium"], size=num_records)
    credit_scores = np.random.normal(680, 80, size=num_records).astype(int)
    credit_scores = np.clip(credit_scores, 300, 850)
    
    accidents = np.random.choice([0, 1, 2, 3], size=num_records, p=[0.80, 0.14, 0.04, 0.02])
    violations = np.random.choice([0, 1, 2, 3], size=num_records, p=[0.74, 0.18, 0.06, 0.02])
    
    # Compute Targets
    risk_categories = []
    fraud_flags = []
    premium_amounts = []
    
    for idx in range(num_records):
        age = ages[idx]
        claims = previous_claims[idx]
        acc = accidents[idx]
        credit = credit_scores[idx]
        v_age = vehicle_ages[idx]
        v_type = vehicle_types[idx].upper()
        pol = policy_types[idx]
        
        # Risk target rules
        if age < 25 or claims > 3 or acc > 2 or credit < 600:
            risk = "HIGH"
            risk_score_base = np.random.randint(81, 101)
        elif age > 30 and claims == 0 and credit > 700:
            risk = "LOW"
            risk_score_base = np.random.randint(0, 40)
        else:
            risk = "MEDIUM"
            risk_score_base = np.random.randint(40, 81)
            
        risk_categories.append(risk)
        
        # Fraud flag target
        fraud_prob = 0.03
        if credit < 580: fraud_prob += 0.20
        if claims > 2: fraud_prob += 0.15
        if acc > 1 and driving_experience[idx] < 2: fraud_prob += 0.35
        
        is_fraud = 1 if np.random.rand() < fraud_prob else 0
        fraud_flags.append(is_fraud)
        
        # Premium amount target
        base_premiums = {"SEDAN": 750, "SUV": 950, "TRUCK": 1150, "SPORTS": 1450, "COUPE": 1050}
        base = base_premiums.get(v_type, 900)
        policy_multipliers = {"Basic": 0.85, "Standard": 1.0, "Premium": 1.3}
        mult = policy_multipliers[pol]
        
        adjustment = base * (risk_score_base / 100.0) * 0.8
        premium = int(max(400, base * mult + adjustment - (driving_experience[idx] * 8) + np.random.normal(0, 30)))
        premium_amounts.append(premium)

    df = pd.DataFrame({
        "application_id": app_ids,
        "applicant_age": ages,
        "gender": genders,
        "state": states,
        "vehicle_type": vehicle_types,
        "vehicle_age": vehicle_ages,
        "annual_mileage": annual_mileage,
        "driving_experience": driving_experience,
        "previous_claims": previous_claims,
        "claim_amount_history": claim_history,
        "policy_type": policy_types,
        "credit_score": credit_scores,
        "accidents_last_5_years": accidents,
        "violations_last_5_years": violations,
        "risk_category": risk_categories,
        "fraud_flag": fraud_flags,
        "premium_amount": premium_amounts
    })
    
    # Cleaning & standardization
    df = df.drop_duplicates()
    for col in CATEGORICAL_FEATURES:
        df[col] = df[col].astype(str).str.upper().str.strip()
        
    return df

def train_pipeline():
    os.makedirs(os.path.dirname(RAW_DATA_PATH), exist_ok=True)
    os.makedirs(MODELS_DIR, exist_ok=True)
    
    df = generate_and_clean_data()
    df.to_csv(RAW_DATA_PATH, index=False)
    logging.info(f"Saved raw data to {RAW_DATA_PATH}")
    
    # Feature Engineering
    logging.info("Applying feature engineering...")
    df_engineered = FeatureEngineering.generate_engineered_features(df)
    
    # Preprocessor transformations
    numerical_cols = NUMERICAL_FEATURES + ENGINEERED_NUMERICAL_FEATURES
    categorical_cols = CATEGORICAL_FEATURES
    
    preprocessor = ColumnTransformer(transformers=[
        ("num", StandardScaler(), numerical_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categorical_cols)
    ])
    
    # Fit preprocessor
    all_inputs = numerical_cols + categorical_cols
    X = df_engineered[all_inputs]
    
    logging.info("Fitting and exporting preprocessing pipeline...")
    preprocessor.fit(X)
    X_transformed = preprocessor.transform(X)
    
    with open(f"{MODELS_DIR}/preprocessor.pkl", "wb") as f:
        pickle.dump(preprocessor, f)
        
    # 1. Train Risk Classifier
    logging.info("Training Risk Model...")
    mapping = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
    y_risk = df_engineered["risk_category"].map(mapping).astype(int)
    
    risk_model = XGBClassifier(n_estimators=100, max_depth=5, learning_rate=0.1, random_state=42, eval_metric="mlogloss")
    risk_model.fit(X_transformed, y_risk)
    
    with open(f"{MODELS_DIR}/risk.pkl", "wb") as f:
        pickle.dump(risk_model, f)
        
    # 2. Train Fraud Classifier
    logging.info("Training Fraud Model...")
    y_fraud = df_engineered["fraud_flag"].astype(int)
    
    fraud_model = XGBClassifier(n_estimators=100, max_depth=4, learning_rate=0.1, random_state=42, eval_metric="logloss")
    fraud_model.fit(X_transformed, y_fraud)
    
    with open(f"{MODELS_DIR}/fraud.pkl", "wb") as f:
        pickle.dump(fraud_model, f)
        
    # 3. Train Premium Regressor
    logging.info("Training Premium Regressor Model...")
    y_premium = df_engineered["premium_amount"].astype(float)
    
    premium_model = XGBRegressor(n_estimators=120, max_depth=5, learning_rate=0.1, random_state=42)
    premium_model.fit(X_transformed, y_premium)
    
    with open(f"{MODELS_DIR}/premium.pkl", "wb") as f:
        pickle.dump(premium_model, f)
        
    logging.info("Training runner completed successfully. Serialized pickles saved to backend/models/")

if __name__ == "__main__":
    train_pipeline()
