import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware

from app.api.scan_routes import router as scan_router
from app.api.resume_routes import router as resume_router
from app.api.chat import router as chat_router
from app.api.dashboard_routes import router as dashboard_router
from app.api.events_routes import router as events_router
from app.api.auth_routes import router as auth_router


# Load environment variables from .env
load_dotenv()


app = FastAPI(
    title="Multimodal Visual Prompt Injection Defense API",
    description="Backend API for detecting and preventing visual prompt injection attacks.",
    version="0.1.0",
)


# Session middleware required by Authlib OAuth
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("JWT_SECRET_KEY"),
)


# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_origin_regex=r"https?://(localhost|127\.0\.0\.1|10\.\d+\.\d+\.\d+|172\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register API routes
app.include_router(chat_router)
app.include_router(scan_router)
app.include_router(resume_router)
app.include_router(dashboard_router)
app.include_router(events_router)
app.include_router(auth_router)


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