import os
import json
import time
from threading import Lock
from fastapi import APIRouter, HTTPException

from backend.schemas.underwriting import (
    UnderwritingRequest, UnderwritingResponse,
    RiskResponse, ClaimResponse, FraudResponse, PremiumResponse
)
from backend.services.risk_service import RiskService
from backend.services.fraud_service import FraudService
from backend.services.premium_service import PremiumService
from backend.services.decision_engine import DecisionEngine
from backend.logger import logger

router = APIRouter()
db_lock = Lock()
LOGS_FILE_PATH = "data/processed/underwriting_transactions.json"

# Initialize services lazily
_risk_service = None
_fraud_service = None
_premium_service = None

def get_risk_service():
    global _risk_service
    if _risk_service is None:
        _risk_service = RiskService()
    return _risk_service

def get_fraud_service():
    global _fraud_service
    if _fraud_service is None:
        _fraud_service = FraudService()
    return _fraud_service

def get_premium_service():
    global _premium_service
    if _premium_service is None:
        _premium_service = PremiumService()
    return _premium_service

@router.post("/predict-risk", response_model=RiskResponse)
def predict_risk_endpoint(payload: UnderwritingRequest):
    try:
        service = get_risk_service()
        score, level, drivers = service.predict_risk(payload.dict())
        return RiskResponse(risk_score=score, risk_level=level, risk_drivers=drivers)
    except Exception as e:
        logger.error(f"Error in /predict-risk: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/predict-claim", response_model=ClaimResponse)
def predict_claim_endpoint(payload: UnderwritingRequest):
    try:
        # To maintain the requested 3-model architecture (risk, fraud, premium)
        # without requiring a fourth pkl, claim probability is derived dynamically
        # from risk score and prior claims history.
        service = get_risk_service()
        risk_score, _, _ = service.predict_risk(payload.dict())
        
        claim_prob = int((risk_score * 0.75) + (payload.previous_claims * 5))
        claim_prob = max(0, min(95, claim_prob))
        return ClaimResponse(claim_probability=claim_prob)
    except Exception as e:
        logger.error(f"Error in /predict-claim: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/predict-fraud", response_model=FraudResponse)
def predict_fraud_endpoint(payload: UnderwritingRequest):
    try:
        service = get_fraud_service()
        score = service.predict_fraud(payload.dict())
        return FraudResponse(fraud_score=score)
    except Exception as e:
        logger.error(f"Error in /predict-fraud: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/predict-premium", response_model=PremiumResponse)
def predict_premium_endpoint(payload: UnderwritingRequest):
    try:
        service = get_premium_service()
        premium = service.predict_premium(payload.dict())
        return PremiumResponse(recommended_premium=premium)
    except Exception as e:
        logger.error(f"Error in /predict-premium: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/predict", response_model=UnderwritingResponse)
def predict_underwriting_endpoint(payload: UnderwritingRequest):
    try:
        payload_dict = payload.dict()
        
        # Load singletons
        risk_s = get_risk_service()
        fraud_s = get_fraud_service()
        premium_s = get_premium_service()
        
        # Execute models
        risk_score, risk_level, risk_drivers = risk_s.predict_risk(payload_dict)
        fraud_score = fraud_s.predict_fraud(payload_dict)
        recommended_premium = premium_s.predict_premium(payload_dict)
        
        # Derive claim probability
        claim_prob = int((risk_score * 0.75) + (payload.previous_claims * 5))
        claim_prob = max(0, min(95, claim_prob))
        
        # Rules decision engine
        decision = DecisionEngine.evaluate_decision(risk_score, fraud_score)
        
        response_data = UnderwritingResponse(
            risk_score=risk_score,
            risk_level=risk_level,
            claim_probability=claim_prob,
            fraud_score=fraud_score,
            recommended_premium=recommended_premium,
            decision=decision,
            risk_drivers=risk_drivers
        )
        
        # Thread-safe log append to JSON
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_record = {
            "timestamp": timestamp,
            "inputs": payload_dict,
            "predictions": response_data.dict()
        }
        
        os.makedirs(os.path.dirname(LOGS_FILE_PATH), exist_ok=True)
        with db_lock:
            records = []
            if os.path.exists(LOGS_FILE_PATH):
                try:
                    with open(LOGS_FILE_PATH, "r") as f:
                        records = json.load(f)
                except Exception:
                    records = []
                    
            records.append(log_record)
            with open(LOGS_FILE_PATH, "w") as f:
                json.dump(records, f, indent=2)
                
        return response_data
        
    except Exception as e:
        logger.error(f"Error in unified /predict: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/applications")
def get_applications_logs():
    with db_lock:
        if not os.path.exists(LOGS_FILE_PATH):
            return []
        try:
            with open(LOGS_FILE_PATH, "r") as f:
                return json.load(f)
        except Exception:
            return []
