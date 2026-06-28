import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST, Counter, Histogram
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request

from backend.routes.predict import router as predict_router
from backend.logger import logger

# --- Define Prometheus Metrics ---
API_REQUEST_COUNTER = Counter(
    "underwriting_api_requests",
    "Total HTTP requests to prediction endpoints",
    ["method", "endpoint", "status"]
)
API_LATENCY_HISTOGRAM = Histogram(
    "underwriting_api_latency_seconds",
    "API endpoint response latency in seconds",
    ["endpoint"]
)

class PrometheusTelemetryMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        endpoint = request.url.path
        
        # Don't capture metrics for metrics, health, or static files
        if endpoint in ["/metrics", "/health", "/favicon.ico"] or endpoint.startswith("/static"):
            return await call_next(request)
            
        start_time = time.time()
        
        try:
            response = await call_next(request)
            duration = time.time() - start_time
            
            # Record metrics
            status_code = str(response.status_code)
            API_REQUEST_COUNTER.labels(method=request.method, endpoint=endpoint, status=status_code).inc()
            API_LATENCY_HISTOGRAM.labels(endpoint=endpoint).observe(duration)
            
            return response
        except Exception as e:
            duration = time.time() - start_time
            API_REQUEST_COUNTER.labels(method=request.method, endpoint=endpoint, status="500").inc()
            API_LATENCY_HISTOGRAM.labels(endpoint=endpoint).observe(duration)
            logger.error(f"HTTP Pipeline Exception at {endpoint}: {e}")
            raise e

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Warm up ML pipelines and pre-load all registered checkpoints
    logger.info("Starting up Underwriting Support Platform Backend API...")
    try:
        from backend.routes.predict import get_risk_service, get_fraud_service, get_premium_service
        get_risk_service()
        get_fraud_service()
        get_premium_service()
        logger.info("Production models successfully cached in memory.")
    except Exception as e:
        logger.critical(f"Failed to load production models on startup: {e}")
    yield
    # Shutdown
    logger.info("Shutting down Underwriting Support Platform Backend API...")

app = FastAPI(
    title="Aura Underwriting Support Platform",
    description="Enterprise-grade AI-powered Property & Casualty Insurance Underwriting platform.",
    version="2.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Wire metrics middleware
app.add_middleware(PrometheusTelemetryMiddleware)

# --- Standard Routes ---

@app.get("/health")
def health_check():
    """Service status indicator endpoint."""
    return {
        "status": "healthy",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "models_cached": True
    }

@app.get("/metrics")
def metrics():
    """Prometheus metrics endpoint."""
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)

# Include prediction endpoints
app.include_router(predict_router)

# --- Extraction Endpoints ---
from backend.extraction.nlp_parser import NLPParser
from backend.extraction.pdf_extractor import PDFExtractor
from backend.extraction.txt_extractor import TXTExtractor
from backend.extraction.validators import UnderwritingValidator

class ExtractTextRequest(BaseModel):
    text: str

def _process_extraction_result(extracted_data: dict, app_id: str):
    warnings = UnderwritingValidator.validate(extracted_data)
    return {
        "application_id": app_id,
        "extracted_data": extracted_data,
        "warnings": warnings
    }

@app.post("/extract-text")
def extract_text_endpoint(payload: ExtractTextRequest):
    try:
        extracted_data, app_id, _, _ = NLPParser.parse(payload.text)
        return _process_extraction_result(extracted_data, app_id)
    except Exception as e:
        logger.error(f"Error in /extract-text: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/auto-fill")
def auto_fill_endpoint(payload: ExtractTextRequest):
    try:
        extracted_data, app_id, _, _ = NLPParser.parse(payload.text)
        return _process_extraction_result(extracted_data, app_id)
    except Exception as e:
        logger.error(f"Error in /auto-fill: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload-pdf")
async def upload_pdf_endpoint(file: UploadFile = File(...)):
    try:
        filename = file.filename.lower()
        if not filename.endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Only PDF files are supported.")
            
        file_bytes = await file.read()
        text = PDFExtractor.extract_text_from_pdf(file_bytes)
        extracted_data, app_id, _, _ = NLPParser.parse(text)
        
        if app_id == "UW-UNKNOWN" and "." in file.filename:
            file_prefix = file.filename.split(".")[0]
            if file_prefix.replace("-", "").isalnum():
                app_id = file_prefix
                
        return _process_extraction_result(extracted_data, app_id)
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Error in /upload-pdf: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload-txt")
async def upload_txt_endpoint(file: UploadFile = File(...)):
    try:
        filename = file.filename.lower()
        if not filename.endswith(".txt"):
            raise HTTPException(status_code=400, detail="Only TXT files are supported.")
            
        file_bytes = await file.read()
        text = TXTExtractor.extract_text_from_txt(file_bytes)
        extracted_data, app_id, _, _ = NLPParser.parse(text)
        
        if app_id == "UW-UNKNOWN" and "." in file.filename:
            file_prefix = file.filename.split(".")[0]
            if file_prefix.replace("-", "").isalnum():
                app_id = file_prefix
                
        return _process_extraction_result(extracted_data, app_id)
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Error in /upload-txt: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Mount the static frontend files
app.mount("/", StaticFiles(directory="frontend", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
