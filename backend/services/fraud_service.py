import os
import pickle
import pandas as pd
import numpy as np

from backend.services.feature_engineering import FeatureEngineering

class FraudService:
    def __init__(self, models_dir="backend/models"):
        self.preprocessor_path = os.path.join(models_dir, "preprocessor.pkl")
        self.fraud_model_path = os.path.join(models_dir, "fraud.pkl")
        
        with open(self.preprocessor_path, "rb") as f:
            self.preprocessor = pickle.load(f)
        with open(self.fraud_model_path, "rb") as f:
            self.fraud_model = pickle.load(f)

    def predict_fraud(self, raw_input_dict: dict) -> int:
        """
        Calculates continuous fraud score probability (0-100%).
        """
        df = pd.DataFrame([raw_input_dict])
        
        # Standardize categorical columns
        for col in ["gender", "state", "vehicle_type", "policy_type"]:
            if col in df.columns:
                df[col] = df[col].astype(str).str.upper().str.strip()
                
        # Consistency Check
        if "driving_experience" in df.columns and "applicant_age" in df.columns:
            df["driving_experience"] = np.minimum(df["driving_experience"], df["applicant_age"] - 16)
            
        # Shared Feature Engineering
        df_eng = FeatureEngineering.generate_engineered_features(df)
        
        # Select features in correct training alignment order
        numerical_cols = [
            "applicant_age", "vehicle_age", "annual_mileage", "driving_experience", 
            "previous_claims", "claim_amount_history", "credit_score", 
            "accidents_last_5_years", "violations_last_5_years",
            "claim_frequency_ratio", "customer_risk_index", "vehicle_risk_index", 
            "driver_behavior_score", "fraud_risk_index", "premium_risk_multiplier"
        ]
        categorical_cols = ["gender", "state", "vehicle_type", "policy_type"]
        all_cols = numerical_cols + categorical_cols
        
        X = df_eng[all_cols]
        X_transformed = self.preprocessor.transform(X)
        
        # Get probability of positive class (fraud_flag == 1)
        probs = self.fraud_model.predict_proba(X_transformed)[0]
        fraud_score = int(probs[1] * 100)
        
        return max(0, min(100, fraud_score))
