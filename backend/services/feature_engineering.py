import pandas as pd
import numpy as np

class FeatureEngineering:
    @staticmethod
    def generate_engineered_features(df_cleaned: pd.DataFrame) -> pd.DataFrame:
        """
        Creates custom risk indicators and indices for the underwriting dataset.
        Handles both single-row (inference) and multi-row (training) DataFrames.
        """
        df = df_cleaned.copy()
        
        # 1. claim_frequency_ratio
        df["claim_frequency_ratio"] = df["previous_claims"] / (df["driving_experience"] + 1)
        
        # 2. customer_risk_index
        # Younger age, lower credit score, more accidents/violations increase risk
        age_factor = (65 - df["applicant_age"]) / 25
        credit_factor = (850 - df["credit_score"]) / 100
        df["customer_risk_index"] = (
            (df["accidents_last_5_years"] * 2.5) + 
            (df["violations_last_5_years"] * 1.5) + 
            credit_factor + 
            age_factor
        )
        
        # 3. vehicle_risk_index
        # Sports/Coupes have higher baseline risk; vehicle age adds risk
        type_weights = df["vehicle_type"].map(
            {"SPORTS": 2.0, "COUPE": 1.5, "TRUCK": 1.2, "SUV": 1.0, "SEDAN": 0.8}
        ).fillna(1.0)
        df["vehicle_risk_index"] = type_weights * (1.0 + (df["vehicle_age"] * 0.1))
        
        # 4. driver_behavior_score
        df["driver_behavior_score"] = (df["accidents_last_5_years"] * 0.6) + (df["violations_last_5_years"] * 0.4)
        
        # 5. fraud_risk_index
        # High claims combined with poor credit or low experience are suspicious
        exp_weight = np.where(df["driving_experience"] < 3, 2.5, 1.0)
        credit_ratio = (850 - df["credit_score"]) / 100
        df["fraud_risk_index"] = (df["previous_claims"] * 1.5 * exp_weight) + credit_ratio
        
        # 6. premium_risk_multiplier
        df["premium_risk_multiplier"] = 1.0 + (df["previous_claims"] * 0.2) + (df["accidents_last_5_years"] * 0.25)
        
        return df
