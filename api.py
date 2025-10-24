from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import APIKeyHeader
from pydantic import BaseModel
from pii_detection_service import detect_pii, initialize_model

app = FastAPI(title="PII Detection API", version="1.0.0")

@app.on_event("startup")
async def startup_event():
    """Initialize the Piranha model on startup"""
    print("🚀 Starting PII Detection API...")
    success = initialize_model()
    if success:
        print("✅ Piranha model loaded successfully")
    else:
        print("❌ Failed to load Piranha model")

# Define API Key security schema
api_key_header = APIKeyHeader(name="X-API-Key")

# Simple API key validation (in production, use environment variables or database)
VALID_API_KEYS = {"test-api-key-123", "demo-key-456"}

def authenticate_api_key(api_key: str = Depends(api_key_header)):
    """
    Authenticate API key from X-API-Key header
    """
    if api_key not in VALID_API_KEYS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API Key"
        )
    return api_key

class TextRequest(BaseModel):
    text: str

class PIIDetectionResponse(BaseModel):
    has_pii: bool
    detected_entities: list
    total_entities: int

@app.post("/detect-pii", response_model=PIIDetectionResponse)
async def detect_pii_endpoint(request: TextRequest, api_key: str = Depends(authenticate_api_key)):
    """
    Detect PII in the provided text using Piranha model
    """
    try:
        entities = detect_pii(request.text)
        return PIIDetectionResponse(
            has_pii=len(entities) > 0,
            detected_entities=entities,
            total_entities=len(entities)
        )
    except Exception as e:
        return {"error": str(e)}

@app.get("/")
async def root():
    return {"message": "PII Detection API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}