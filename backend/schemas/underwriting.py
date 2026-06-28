from pydantic import BaseModel, Field
from typing import Optional

class UnderwritingRequestSchema(BaseModel):
    applicant_age: int = Field(..., ge=18, le=100, description="Age of the applicant", json_schema_extra={"example": 32})
    gender: str = Field(..., description="Gender (MALE, FEMALE, NON-BINARY)", json_schema_extra={"example": "MALE"})
    state: str = Field(..., description="US State (CA, NY, TX, FL, IL)", json_schema_extra={"example": "TX"})
    vehicle_type: str = Field(..., description="Vehicle type (SUV, SEDAN, TRUCK, SPORTS, COUPE)", json_schema_extra={"example": "SUV"})
    vehicle_age: int = Field(..., ge=0, le=50, description="Age of the vehicle in years", json_schema_extra={"example": 3})
    annual_mileage: int = Field(..., ge=0, le=150000, description="Annual miles driven", json_schema_extra={"example": 12000})
    driving_experience: int = Field(..., ge=0, le=80, description="Years of driving experience", json_schema_extra={"example": 14})
    previous_claims: int = Field(..., ge=0, le=20, description="Number of past insurance claims", json_schema_extra={"example": 1})
    claim_amount_history: float = Field(..., ge=0.0, le=500000.0, description="Total amount claimed in the past", json_schema_extra={"example": 1250.0})
    policy_type: str = Field(..., description="Insurance policy tier (BASIC, STANDARD, PREMIUM)", json_schema_extra={"example": "STANDARD"})
    credit_score: int = Field(..., ge=300, le=850, description="Credit rating of the applicant", json_schema_extra={"example": 710})
    accidents_last_5_years: int = Field(..., ge=0, le=10, description="Accident count in past 5 years", json_schema_extra={"example": 0})
    violations_last_5_years: int = Field(..., ge=0, le=10, description="Traffic violations in past 5 years", json_schema_extra={"example": 1})

class PredictionResponseSchema(BaseModel):
    risk_score: int = Field(..., description="Calculated continuous risk indicator (0 - 100)")
    risk_level: str = Field(..., description="Predicted Risk Level Category (LOW, MEDIUM, HIGH)")
    claim_probability: int = Field(..., description="Probability score of claim incidents (0% - 100%)")
    fraud_score: int = Field(..., description="Calculated fraud suspicion score (0% - 100%)")
    recommended_premium: int = Field(..., description="Final premium recommended by regression engine ($)")
    decision: str = Field(..., description="Underwriting decision outcome (APPROVE, REJECT, MANUAL_REVIEW)")
    risk_drivers: Optional[dict] = Field(None, description="Key drivers contributing to the risk score")

# Aliases and specific schemas expected by predict.py router
UnderwritingRequest = UnderwritingRequestSchema
UnderwritingResponse = PredictionResponseSchema

class RiskResponse(BaseModel):
    risk_score: int
    risk_level: str
    risk_drivers: Optional[dict] = None

class ClaimResponse(BaseModel):
    claim_probability: int

class FraudResponse(BaseModel):
    fraud_score: int

class PremiumResponse(BaseModel):
    recommended_premium: int
