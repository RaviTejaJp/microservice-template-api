# auth-service/app/main.py
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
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


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    logger.info(f"🚀 {settings.service_name} starting up...")
    consul_client.register_service()
    
    # Test database connection (optional)
    if settings.database_url:
        logger.info(f"Database URL configured: {settings.database_url[:30]}...")
    
    # Test Redis connection (optional)
    try:
        import redis
        r = redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            password=settings.redis_password if settings.redis_password else None,
            decode_responses=True
        )
        r.ping()
        logger.info("✅ Redis connection successful")
    except Exception as e:
        logger.warning(f"⚠️ Redis connection failed: {e}")
    
    yield
    
    logger.info(f"🛑 {settings.service_name} shutting down...")
    consul_client.deregister_service()


app = FastAPI(
    title=settings.service_name,
    description="Authentication & Authorization Service",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def root():
    return {
        "service": settings.service_name,
        "status": "running",
        "message": "Auth service is operational"
    }


@app.get("/health")
def health_check():
    logger.info(f"Health check called on {settings.service_name}")
    return {
        "status": "healthy",
        "service": settings.service_name,
        "instance_id": settings.instance_id,
        "environment": settings.environment,
        "database_configured": bool(settings.database_url),
        "redis_configured": bool(settings.redis_host)
    }


@app.get("/ready")
def readiness_check():
    checks = {
        "consul": consul_client.consul is not None,
        "database": bool(settings.database_url),
        "redis": bool(settings.redis_host)
    }
    
    all_ready = all(checks.values())
    
    return {
        "status": "ready" if all_ready else "not_ready",
        "service": settings.service_name,
        "checks": checks
    }


# Mock auth endpoints for testing
@app.post("/auth/login")
def login():
    logger.info("Login endpoint called")
    return {"token": "mock_token", "message": "Login successful"}


@app.post("/auth/register")
def register():
    logger.info("Register endpoint called")
    return {"message": "User registered successfully"}


@app.get("/auth/verify")
def verify():
    logger.info("Verify token endpoint called")
    return {"valid": True, "user_id": "123"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)