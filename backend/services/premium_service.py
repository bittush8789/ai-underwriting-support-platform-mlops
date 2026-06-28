import os
import pickle
import pandas as pd
import numpy as np

from backend.services.feature_engineering import FeatureEngineering

class PremiumService:
    def __init__(self, models_dir="backend/models"):
        self.preprocessor_path = os.path.join(models_dir, "preprocessor.pkl")
        self.premium_model_path = os.path.join(models_dir, "premium.pkl")
        
        with open(self.preprocessor_path, "rb") as f:
            self.preprocessor = pickle.load(f)
        with open(self.premium_model_path, "rb") as f:
            self.premium_model = pickle.load(f)

    def predict_premium(self, raw_input_dict: dict) -> int:
        """
        Calculates recommended premium amount using XGBoost regression model.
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
        
        # Predict premium amount
        premium = float(self.premium_model.predict(X_transformed)[0])
        premium = int(max(400, premium)) # Floor rate protection
        
        return premium
