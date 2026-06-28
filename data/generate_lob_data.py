import pandas as pd
import numpy as np
import os
import json

np.random.seed(42)

def generate_homeowners_data(num_samples=1000):
    data = []
    for i in range(num_samples):
        app_id = f"APP-HO-{i+100000}"
        property_value = np.random.randint(100000, 2000000)
        year_built = np.random.randint(1900, 2024)
        construction_type = np.random.choice(['FRAME', 'MASONRY', 'VENEER', 'FIRE_RESISTIVE'])
        roof_age = np.random.randint(0, 30)
        property_location = np.random.choice(['URBAN', 'SUBURBAN', 'RURAL'])
        previous_claims = np.random.poisson(0.5)
        flood_zone = np.random.choice([0, 1], p=[0.9, 0.1])
        fire_zone = np.random.choice([0, 1], p=[0.85, 0.15])
        security_systems = np.random.choice([0, 1])
        
        # Risk factors
        risk_score = min(100, max(0, 
            (roof_age * 1.5) + (2024 - year_built)*0.5 + previous_claims * 10 + flood_zone * 20 + fire_zone * 20 - security_systems * 10
        ))
        
        fraud_flag = np.random.choice([0, 1], p=[0.98, 0.02])
        premium_amount = property_value * 0.003 + risk_score * 10
        
        data.append({
            "application_id": app_id,
            "property_value": property_value,
            "year_built": year_built,
            "construction_type": construction_type,
            "roof_age": roof_age,
            "property_location": property_location,
            "previous_property_claims": previous_claims,
            "flood_zone": flood_zone,
            "fire_zone": fire_zone,
            "security_systems": security_systems,
            "risk_score": risk_score,
            "fraud_flag": fraud_flag,
            "premium_amount": premium_amount
        })
    return pd.DataFrame(data)

def generate_commercial_property_data(num_samples=1000):
    data = []
    for i in range(num_samples):
        app_id = f"APP-CP-{i+100000}"
        business_type = np.random.choice(['RETAIL', 'OFFICE', 'WAREHOUSE', 'MANUFACTURING'])
        building_value = np.random.randint(500000, 10000000)
        building_age = np.random.randint(0, 100)
        square_footage = np.random.randint(1000, 100000)
        fire_protection_score = np.random.randint(1, 10)
        location_risk = np.random.choice(['LOW', 'MEDIUM', 'HIGH'])
        previous_loss_history = np.random.randint(0, 5)
        
        risk_score = min(100, max(0, building_age * 0.5 + (10 - fire_protection_score) * 5 + previous_loss_history * 10))
        if location_risk == 'HIGH': risk_score += 20
        elif location_risk == 'MEDIUM': risk_score += 10
            
        fraud_flag = np.random.choice([0, 1], p=[0.97, 0.03])
        premium_amount = building_value * 0.005 + risk_score * 50
        
        data.append({
            "application_id": app_id,
            "business_type": business_type,
            "building_value": building_value,
            "building_age": building_age,
            "square_footage": square_footage,
            "fire_protection_score": fire_protection_score,
            "location_risk": location_risk,
            "previous_loss_history": previous_loss_history,
            "risk_score": risk_score,
            "fraud_flag": fraud_flag,
            "premium_amount": premium_amount
        })
    return pd.DataFrame(data)

if __name__ == "__main__":
    os.makedirs('data', exist_ok=True)
    ho_df = generate_homeowners_data(2000)
    cp_df = generate_commercial_property_data(2000)
    
    ho_df.to_csv('data/homeowners_data.csv', index=False)
    cp_df.to_csv('data/commercial_property_data.csv', index=False)
    print("Synthetic data generated in data/")
