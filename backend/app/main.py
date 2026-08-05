from fastapi import FastAPI
from app.api.scan_routes import router as scan_router
from app.api.resume_routes import router as resume_router
from app.api.chat import router as chat_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Multimodal Visual Prompt Injection Defense API",
    description="Backend API for detecting and preventing visual prompt injection attacks.",
    version="0.1.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify the exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routes
app.include_router(chat_router)
app.include_router(scan_router)
app.include_router(resume_router)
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