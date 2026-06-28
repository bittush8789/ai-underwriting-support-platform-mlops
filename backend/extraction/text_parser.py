import re
import logging

logger = logging.getLogger("underwriting_platform")

# Mapping dictionaries
STATE_MAPPING = {
    "texas": "TX", "tx": "TX",
    "california": "CA", "ca": "CA",
    "new york": "NY", "ny": "NY",
    "florida": "FL", "fl": "FL",
    "illinois": "IL", "il": "IL"
}

VEHICLE_MAPPING = {
    "sports car": "SPORTS", "sports": "SPORTS",
    "sedan": "SEDAN",
    "suv": "SUV",
    "truck": "TRUCK",
    "coupe": "COUPE"
}

GENDER_MAPPING = {
    "male": "Male", "m": "Male",
    "female": "Female", "f": "Female",
    "non-binary": "Non-Binary", "nonbinary": "Non-Binary", "nb": "Non-Binary"
}

POLICY_MAPPING = {
    "basic": "Basic",
    "standard": "Standard",
    "premium": "Premium"
}

# Default values for missing fields
DEFAULTS = {
    "applicant_age": 35,
    "gender": "Male",
    "state": "TX",
    "vehicle_type": "SUV",
    "vehicle_age": 5,
    "annual_mileage": 12000,
    "driving_experience": 10,
    "previous_claims": 0,
    "claim_amount_history": 0.0,
    "policy_type": "Standard",
    "credit_score": 700,
    "accidents_last_5_years": 0,
    "violations_last_5_years": 0,
    "application_id": "UW-UNKNOWN"
}

def clean_state(value: str) -> str:
    cleaned = value.strip().lower()
    return STATE_MAPPING.get(cleaned, "TX")

def clean_vehicle_type(value: str) -> str:
    cleaned = value.strip().lower()
    return VEHICLE_MAPPING.get(cleaned, "SUV")

def clean_gender(value: str) -> str:
    cleaned = value.strip().lower()
    return GENDER_MAPPING.get(cleaned, "Male")

def clean_policy_type(value: str) -> str:
    cleaned = value.strip().lower()
    return POLICY_MAPPING.get(cleaned, "Standard")

class TextParser:
    @staticmethod
    def parse(text: str) -> tuple[dict, str]:
        """
        Parses underwriting details from unstructured text using Regex.
        Returns a tuple of (extracted_data_dict, application_id).
        """
        extracted = {}
        
        # Regex mappings for fields
        patterns = {
            "applicant_age": r'(?:applicant\s+)?age\s*[:=]\s*(\d+)',
            "gender": r'(?:gender|sex)\s*[:=]\s*([a-zA-Z\-]+)',
            "state": r'state\s*[:=]\s*([a-zA-Z\s]+)',
            "vehicle_type": r'vehicle\s*(?:type)?\s*[:=]\s*([a-zA-Z\s]+)',
            "vehicle_age": r'vehicle\s+age\s*[:=]\s*(\d+)',
            "driving_experience": r'(?:driving\s+)?experience\s*[:=]\s*(\d+)',
            "previous_claims": r'(?:previous|prior)?\s*claims\s*[:=]\s*(\d+)',
            "annual_mileage": r'(?:annual\s+mileage|mileage|miles)\s*[:=]\s*(\d+)',
            "credit_score": r'credit\s*(?:score)?\s*[:=]\s*(\d+)',
            "accidents_last_5_years": r'accidents\s*(?:last\s+5\s*(?:years|y))?\s*[:=]\s*(\d+)',
            "violations_last_5_years": r'violations\s*(?:last\s+5\s*(?:years|y))?\s*[:=]\s*(\d+)',
            "claim_amount_history": r'claim\s*(?:history)?\s*(?:amount)?\s*[:=]\s*\$?\s*(\d+(?:\.\d+)?)',
            "policy_type": r'policy\s*(?:type)?\s*[:=]\s*([a-zA-Z]+)',
            "application_id": r'(?:application\s*(?:id)?|app\s*id)\s*[:=]\s*([a-zA-Z0-9\-]+)'
        }
        
        for field, regex in patterns.items():
            match = re.search(regex, text, re.IGNORECASE)
            if match:
                val = match.group(1).strip()
                try:
                    if field in ["applicant_age", "vehicle_age", "driving_experience", 
                                 "previous_claims", "annual_mileage", "credit_score", 
                                 "accidents_last_5_years", "violations_last_5_years"]:
                        extracted[field] = int(val)
                    elif field == "claim_amount_history":
                        extracted[field] = float(val)
                    elif field == "gender":
                        extracted[field] = clean_gender(val)
                    elif field == "state":
                        extracted[field] = clean_state(val)
                    elif field == "vehicle_type":
                        extracted[field] = clean_vehicle_type(val)
                    elif field == "policy_type":
                        extracted[field] = clean_policy_type(val)
                    else:
                        extracted[field] = val
                except ValueError:
                    logger.warning(f"Could not convert field '{field}' with value '{val}'")
        
        # Pull application ID and remove from standard model inputs
        app_id = extracted.pop("application_id", None) or DEFAULTS["application_id"]
        
        # Fill in missing fields with defaults
        final_data = {}
        for field, default_val in DEFAULTS.items():
            if field != "application_id":
                final_data[field] = extracted.get(field, default_val)
                
        return final_data, app_id
