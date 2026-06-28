import re
from typing import Dict, Any

class FieldMapper:
    """Handles auto error correction, spelling standardizations, and synonym mappings."""
    
    STATE_MAPPING = {
        "texas": "TX", "tx": "TX", "texs": "TX", "teaxs": "TX",
        "california": "CA", "ca": "CA", "cali": "CA",
        "new york": "NY", "ny": "NY",
        "florida": "FL", "fl": "FL",
        "illinois": "IL", "il": "IL"
    }

    VEHICLE_MAPPING = {
        "sports car": "SPORTS", "sports": "SPORTS", "sport": "SPORTS",
        "sedan": "SEDAN", "seden": "SEDAN",
        "suv": "SUV", "s.u.v.": "SUV",
        "truck": "TRUCK", "pickup": "TRUCK",
        "coupe": "COUPE"
    }

    GENDER_MAPPING = {
        "male": "Male", "m": "Male", "man": "Male",
        "female": "Female", "f": "Female", "woman": "Female",
        "non-binary": "Non-Binary", "nonbinary": "Non-Binary", "nb": "Non-Binary"
    }

    POLICY_MAPPING = {
        "basic": "Basic",
        "standard": "Standard", "std": "Standard",
        "premium": "Premium", "prem": "Premium"
    }

    @classmethod
    def correct_state(cls, state_str: str) -> str:
        clean = re.sub(r'[^a-zA-Z]', '', str(state_str).lower())
        return cls.STATE_MAPPING.get(clean, state_str)

    @classmethod
    def correct_vehicle_type(cls, veh_str: str) -> str:
        clean = str(veh_str).lower().strip()
        for key, val in cls.VEHICLE_MAPPING.items():
            if key in clean:
                return val
        return veh_str.upper()

    @classmethod
    def correct_gender(cls, gen_str: str) -> str:
        clean = str(gen_str).lower().strip()
        return cls.GENDER_MAPPING.get(clean, gen_str.capitalize())

    @classmethod
    def correct_policy_type(cls, pol_str: str) -> str:
        clean = str(pol_str).lower().strip()
        for key, val in cls.POLICY_MAPPING.items():
            if key in clean:
                return val
        return pol_str.capitalize()

    @classmethod
    def auto_correct(cls, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        """Runs all error correction mappings on the extracted payload."""
        corrected = extracted_data.copy()
        
        if "state" in corrected and isinstance(corrected["state"], str):
            corrected["state"] = cls.correct_state(corrected["state"])
            
        if "vehicle_type" in corrected and isinstance(corrected["vehicle_type"], str):
            corrected["vehicle_type"] = cls.correct_vehicle_type(corrected["vehicle_type"])
            
        if "gender" in corrected and isinstance(corrected["gender"], str):
            corrected["gender"] = cls.correct_gender(corrected["gender"])
            
        if "policy_type" in corrected and isinstance(corrected["policy_type"], str):
            corrected["policy_type"] = cls.correct_policy_type(corrected["policy_type"])
            
        return corrected
