import os
import pickle
import pandas as pd
import numpy as np
import shap

from backend.services.feature_engineering import FeatureEngineering

class RiskService:
    def __init__(self, models_dir="backend/models"):
        self.preprocessor_path = os.path.join(models_dir, "preprocessor.pkl")
        self.risk_model_path = os.path.join(models_dir, "risk.pkl")
        
        with open(self.preprocessor_path, "rb") as f:
            self.preprocessor = pickle.load(f)
        with open(self.risk_model_path, "rb") as f:
            self.risk_model = pickle.load(f)
            
        try:
            self.explainer = shap.TreeExplainer(self.risk_model)
        except Exception:
            self.explainer = None

    def predict_risk(self, raw_input_dict: dict) -> tuple:
        """
        Calculates risk score (0-100), category (LOW, MEDIUM, HIGH), and risk drivers.
        """
        df = pd.DataFrame([raw_input_dict])
        
        # Standardize categorical columns
        for col in ["gender", "state", "vehicle_type", "policy_type"]:
            if col in df.columns:
                df[col] = df[col].astype(str).str.upper().str.strip()
                
        # Consistency Check: driving experience <= age - 16
        if "driving_experience" in df.columns and "applicant_age" in df.columns:
            df["driving_experience"] = np.minimum(df["driving_experience"], df["applicant_age"] - 16)
            
        # Shared Feature Engineering
        df_eng = FeatureEngineering.generate_engineered_features(df)
        
        # Select features in the correct training alignment order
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
        
        # Predict Class probabilities: LOW: 0, MEDIUM: 1, HIGH: 2
        probs = self.risk_model.predict_proba(X_transformed)[0]
        idx = np.argmax(probs)
        risk_level = ["LOW", "MEDIUM", "HIGH"][idx]
        
        # Continuous weighted projection score
        risk_score = int(probs[0] * 20 + probs[1] * 60 + probs[2] * 100)
        risk_score = max(0, min(100, risk_score))
        
        risk_drivers = {}
        if self.explainer is not None:
            try:
                shap_values = self.explainer.shap_values(X_transformed)
                if isinstance(shap_values, list) and len(shap_values) > 2:
                    vals = shap_values[2][0]
                else:
                    vals = shap_values[0]
                
                feature_importance = pd.DataFrame({
                    'feature': all_cols,
                    'shap_value': vals
                })
                feature_importance['abs_shap'] = feature_importance['shap_value'].abs()
                top_features = feature_importance.sort_values(by='abs_shap', ascending=False).head(3)
                
                for _, row in top_features.iterrows():
                    clean_name = row['feature'].replace('_', ' ').title()
                    risk_drivers[clean_name] = round(row['shap_value'], 4)
            except Exception as e:
                import logging
                logging.error(f"SHAP explanation failed: {e}")
                risk_drivers = {"Error": "Could not calculate drivers"}
        
        return risk_score, risk_level, risk_drivers
