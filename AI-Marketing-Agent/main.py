from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import get_settings
from app.api.routes import agent
from loguru import logger
import os

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("Starting Fortyva AI Marketing Agent...")
    
    # Create necessary directories
    os.makedirs("logs", exist_ok=True)
    
    logger.info("Fortyva AI Marketing Agent started successfully")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Fortyva AI Marketing Agent...")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Fortyva - Autonomous AI Marketing & CRM Agent",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for standalone chatbot
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(agent.router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Fortyva AI Marketing Agent API",
        "version": settings.app_version,
        "status": "running",
        "capabilities": [
            "Conversational Marketing Assistant",
            "Autonomous Campaign Creation",
            "AI Content Generation",
            "Lead Management & Scoring",
            "Performance Analytics",
            "Multi-channel Communication"
        ]
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": settings.app_name,
        "version": settings.app_version,
        "ai_model": settings.openai_model,
        "autonomous_mode": settings.enable_autonomous_mode
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
