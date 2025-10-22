# gateway-service/app/main.py
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pythonjsonlogger import jsonlogger

from app.core.config import settings
from app.core.consul_client import consul_client

# Configure JSON logging
logHandler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter(
    '%(asctime)s %(name)s %(levelname)s %(message)s',
    timestamp=True
)
logHandler.setFormatter(formatter)
logger = logging.getLogger()
logger.addHandler(logHandler)
logger.setLevel(settings.log_level)

logger.info(f"Starting {settings.service_name}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Startup
    logger.info(f"🚀 {settings.service_name} starting up...")
    consul_client.register_service()
    yield
    # Shutdown
    logger.info(f"🛑 {settings.service_name} shutting down...")
    consul_client.deregister_service()


app = FastAPI(
    title=settings.service_name,
    description="API Gateway - Entry point for all microservices",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    """Root endpoint"""
    return {
        "service": settings.service_name,
        "status": "running",
        "message": "API Gateway is operational"
    }


@app.get("/health")
def health_check():
    """Health check endpoint"""
    logger.info(f"Health check called on {settings.service_name}")
    return {
        "status": "healthy",
        "service": settings.service_name,
        "instance_id": settings.instance_id,
        "environment": settings.environment
    }


@app.get("/ready")
def readiness_check():
    """Readiness check endpoint"""
    # Check if service can handle requests
    return {
        "status": "ready",
        "service": settings.service_name,
        "consul_connected": consul_client.consul is not None
    }


@app.get("/metrics")
def metrics():
    """Metrics endpoint for Prometheus"""
    return {
        "service": settings.service_name,
        "requests_total": 0,  # Placeholder
        "requests_failed": 0,
        "uptime_seconds": 0
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)