from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.config import settings
from backend.api.routes import router


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Independent Agentic AI Operating System Prototype"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(
    router,
    prefix="/api/v1/requests",
    tags=["Agentic AI OS Components"]
)


@app.get("/")
async def root():

    return {
        "message": "Welcome to Agentic AI OS",
        "version": settings.APP_VERSION,
        "status": "running",
        "active_components": [
            "Agent Orchestration",
            "Workflow Engine",
            "Memory & Context Layer",
            "Compliance & Audit Engine",
            "Integration Layer",
            "Autonomous Planning System",
            "Knowledge Intelligence Engine",
            "AI Performance Optimization Engine",
            "AI Observability Framework"
        ]
    }


@app.get("/health")
async def health():

    return {
        "status": "healthy"
    }