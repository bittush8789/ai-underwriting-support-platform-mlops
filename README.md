# 🛡️ AI-Powered Underwriting Support Platform (P&C Insurance)

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.95+-009688.svg?logo=fastapi)](https://fastapi.tiangolo.com)
[![Scikit-Learn](https://img.shields.io/badge/scikit--learn-1.2+-F7931E.svg?logo=scikit-learn)](https://scikit-learn.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

An enterprise-ready, portfolio-grade Machine Learning platform for Property & Casualty (P&C) automobile insurance. This project showcases the complete end-to-end Machine Learning lifecycle—from raw synthetic data ingestion, validation, and advanced feature engineering to multi-task model training, evaluations, and registry configurations.

---

## 💡 Business Problems Solved

This platform directly tackles the most pressing challenges in the modern insurance industry:

1. **Automating Manual Underwriting:** Reduces the time, cost, and human error associated with manual application reviews by instantly processing and categorizing policies.
2. **Consistent Risk & Premium Pricing:** Replaces gut-feeling or rigid rule-based pricing with data-driven ML models, ensuring every applicant receives a fair, mathematically sound premium.
3. **Real-time Fraud Detection:** Identifies suspicious patterns in historical claims, credit behavior, and accidents to flag potential fraud *before* the policy is written.
4. **Improving Customer Experience:** Enables instant "Straight-Through Processing" (STP) approvals for low-risk customers, slashing waiting times from days to seconds.
5. **Operational Scalability:** Allows the business to process thousands of applications simultaneously without scaling up the human underwriting workforce proportionally.

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    subgraph Frontend [Web App Workspace]
        A[HTML5 Underwriter Dashboard] -->|Form Input Payload| B(app.js Controller)
        B -->|POST /predict| C(FastAPI Backend)
        C -->|JSON predictions| B
        B -->|Render gauges & Chart.js| A
    end
    
    subgraph Backend [FastAPI Service]
        C --> D[routes/predict.py]
        D -->|Query prediction pipeline| E[src/pipeline/prediction_pipeline.py]
        D -->|Evaluate rules| F[backend/services/decision_engine.py]
        D -->|Write logs| G[(data/processed/underwriting_transactions.json)]
        D -->|Expose telemetry| H[main.py Prometheus metrics]
    end

    subgraph "Production ML Registry"
        E --> I[preprocessor.pkl]
        E --> J[risk_model.pkl]
        E --> K[claim_model.pkl]
        E --> L[fraud_model.pkl]
        E --> M[premium_model.pkl]
    end
```

---

## 📂 Project Structure

```text
underwriting-support-platform/
├── data/
│   ├── raw/                      # raw synthetic dataset
│   └── processed/                # transaction database logs
├── artifacts/
│   ├── data_cleaning/            # cleaned_data.csv 
│   ├── data_ingestion/          # train.csv, test.csv
│   ├── data_validation/         # validation_report.json 
│   ├── data_transformation/     # preprocessor.pkl 
│   ├── feature_engineering/     # engineered_train.csv, engineered_test.csv
│   ├── model_trainer/           # candidate model checkpoints
│   ├── model_evaluation/        # evaluation_report.json 
│   └── model_registry/          # registered best production models
├── src/
│   ├── components/              # Ingestion, validation, transformation, training components
│   ├── pipeline/                # Training and Prediction pipelines
│   ├── utils/                   # Shared utilities
│   ├── exception.py             # Precise exception handling
│   ├── logger.py                # Dual output stream logger configuration
│   └── constants.py             # Schema configurations & path constants
├── backend/
│   ├── main.py                  # FastAPI server & Prometheus scrapers
│   ├── routes/                  # REST prediction endpoints
│   ├── services/                # Underwriting decision rules
│   └── schemas/                 # Pydantic validation models
├── frontend/
│   ├── index.html               # Underwriter UI dashboard
│   ├── style.css                # Glassmorphic stylesheet
│   └── app.js                   # UI controller
├── requirements.txt
├── setup.py                     # Project package packaging metadata
└── README.md
```

---

## 🔄 ML Lifecycle Phases

### Phase 0-4: Data Processing & Engineering
- **Ingestion:** Generates 15,000 underwriting applications spanning demographics, vehicle stats, and claims history.
- **Cleaning:** Automated duplicate removal, missing value imputation, and IQR-based outlier capping.
- **Validation:** Schema, duplicate, and null-value checks.
- **Transformation:** Scikit-Learn `ColumnTransformer` (StandardScaler & OneHotEncoder).
- **Feature Engineering:** Generates advanced indices like `customer_risk_index`, `driver_behavior_score`, and `fraud_risk_index`.

### Phase 5-7: Model Training & Registry
Trains candidate models for multiple tasks (Risk Scoring, Claim Probability, Fraud Detection, Premium Recommendation) using algorithms like Random Forest, XGBoost, and Isolation Forest. Evaluates candidates using precision metrics and promotes the best models to the Production ML Registry.

### Phase 8: Prediction Pipeline & Decision Engine
A unified inference entry point that processes live JSON payloads, invokes registered models, and evaluates automated underwriting rules:
- `IF Fraud Score > 70` $\rightarrow$ `REJECT`
- `IF Risk Score > 80` $\rightarrow$ `MANUAL_REVIEW`
- `IF Risk Score < 40 AND Fraud Score < 20` $\rightarrow$ `APPROVE`

---

## 🚀 Setup & Execution Guide

### 📋 Prerequisites
- **Python**: version 3.8 to 3.10+

### 🔧 Local Installation
1. Activate virtual environment and install packages:
   ```bash
   pip install -r requirements.txt
   ```
2. Run editable pip registration:
   ```bash
   pip install -e .
   ```
3. Execute the full training pipeline:
   ```bash
   python src/pipeline/training_pipeline.py
   ```
4. Launch FastAPI backend:
   ```bash
   python -m uvicorn backend.main:app --port 8000 --reload
   ```
   Open your browser to:
   - **Dashboard**: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
   - **Interactive API docs (Swagger)**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 📖 API Endpoints & Request Examples

### Complete Underwriting
- **Method/Path**: `POST /predict`
- **Request Payload**:
  ```json
  {
    "applicant_age": 32,
    "gender": "Male",
    "state": "TX",
    "vehicle_type": "SUV",
    "vehicle_age": 3,
    "annual_mileage": 12000,
    "driving_experience": 14,
    "previous_claims": 1,
    "claim_amount_history": 1250.0,
    "policy_type": "Standard",
    "credit_score": 710,
    "accidents_last_5_years": 0,
    "violations_last_5_years": 1
  }
  ```
- **Response Payload**:
  ```json
  {
    "risk_score": 60,
    "risk_level": "MEDIUM",
    "claim_probability": 82,
    "fraud_score": 2,
    "recommended_premium": 1283,
    "decision": "MANUAL_REVIEW"
  }
  ```
