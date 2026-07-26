from fastapi import FastAPI
from app.api.scan_routes import router as scan_router


app = FastAPI(
    title="Multimodal Visual Prompt Injection Defense API",
    description="Backend API for detecting and preventing visual prompt injection attacks.",
    version="0.1.0"
)

app.include_router(scan_router) 

@app.get("/")
def root():
    return {
        "message": "Welcome to the Multimodal Visual Prompt Injection Defense API"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }