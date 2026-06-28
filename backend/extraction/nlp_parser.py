import re
import logging
from typing import Dict, Any, Tuple
from backend.extraction.field_mapper import FieldMapper

logger = logging.getLogger("underwriting_platform")

class NLPParser:
    """
    Advanced parser that simulates NLP extraction with confidence scoring
    and missing field detection.
    """
    
    REQUIRED_FIELDS = [
        "application_id", "applicant_age", "gender", "state", "vehicle_type", 
        "vehicle_age", "driving_experience", "annual_mileage", "previous_claims", 
        "credit_score", "accidents_last_5_years", "violations_last_5_years", "policy_type"
    ]
    
    @staticmethod
    def extract_with_confidence(text: str) -> Tuple[Dict[str, Any], Dict[str, float], list]:
        """
        Extracts fields, calculates confidence per field, and detects missing fields.
        Returns: (extracted_data, confidence_scores, missing_fields)
        """
        extracted = {}
        confidence = {}
        
        patterns = {
            "applicant_age": r'(?:applicant\s+)?age\s*[:=-]?\s*(\d+)',
            "gender": r'(?:gender|sex)\s*[:=-]?\s*([a-zA-Z\-]+)',
            "state": r'state\s*[:=-]?\s*([a-zA-Z\s]+)',
            "vehicle_type": r'vehicle\s*(?:type)?\s*[:=-]?\s*([a-zA-Z\s]+)',
            "vehicle_age": r'vehicle\s+age\s*(?:\(years\))?\s*[:=-]?\s*(\d+)',
            "driving_experience": r'(?:driving\s+)?experience\s*[:=-]?\s*(\d+)',
            "previous_claims": r'(?:previous|prior)?\s*claims\s*[:=-]?\s*(\d+)',
            "annual_mileage": r'(?:annual\s+mileage|mileage|miles)\s*[:=-]?\s*(\d+)',
            "credit_score": r'credit\s*(?:score)?\s*[:=-]?\s*(\d+)',
            "accidents_last_5_years": r'accidents\s*(?:last\s+5\s*(?:years|y))?\s*[:=-]?\s*(\d+)',
            "violations_last_5_years": r'violations\s*(?:last\s+5\s*(?:years|y))?\s*[:=-]?\s*(\d+)',
            "claim_amount_history": r'claim\s*(?:history)?\s*(?:amount)?\s*(?:\(\$\))?\s*[:=-]?\s*\$?\s*(\d+(?:\.\d+)?)',
            "policy_type": r'policy\s*(?:type)?\s*[:=-]?\s*([a-zA-Z]+)',
            "application_id": r'(?:application\s*(?:id)?|app\s*id)\s*[:=-]?\s*([a-zA-Z0-9\-]+)'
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
                    else:
                        extracted[field] = val
                    
                    # Assign a confidence score (simulating an NLP extraction confidence)
                    # Perfect match yields 0.95 to 0.99
                    confidence[field] = 0.95
                except ValueError:
                    logger.warning(f"Could not convert field '{field}' with value '{val}'")
                    confidence[field] = 0.0

        # Auto error correction via FieldMapper
        extracted = FieldMapper.auto_correct(extracted)

        # Detect missing fields
        missing_fields = []
        for req in NLPParser.REQUIRED_FIELDS:
            if req not in extracted or extracted[req] == "":
                missing_fields.append(req)
                confidence[req] = 0.0
                
        return extracted, confidence, missing_fields

    @staticmethod
    def parse(text: str) -> Tuple[Dict[str, Any], str, Dict[str, float], list]:
        """
        Main entry point for extraction.
        Returns: (final_data, application_id, confidence_scores, missing_fields)
        """
        extracted_data, confidence_scores, missing_fields = NLPParser.extract_with_confidence(text)
        
        app_id = extracted_data.pop("application_id", "UW-UNKNOWN")
        if "application_id" in missing_fields:
            missing_fields.remove("application_id")
            
        return extracted_data, app_id, confidence_scores, missing_fields
