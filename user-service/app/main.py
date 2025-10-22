# user-service/app/main.py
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
    logger.info(f"🚀 {settings.service_name} starting up...")
    consul_client.register_service()
    
    if settings.database_url:
        logger.info(f"Database URL configured: {settings.database_url[:30]}...")
    
    yield
    
    logger.info(f"🛑 {settings.service_name} shutting down...")
    consul_client.deregister_service()


app = FastAPI(
    title=settings.service_name,
    description="User Management Service",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def root():
    return {
        "service": settings.service_name,
        "status": "running"
    }


@app.get("/health")
def health_check():
    logger.info(f"Health check called on {settings.service_name}")
    return {
        "status": "healthy",
        "service": settings.service_name,
        "instance_id": settings.instance_id,
        "environment": settings.environment
    }


@app.get("/ready")
def readiness_check():
    return {
        "status": "ready",
        "service": settings.service_name,
        "consul_connected": consul_client.consul is not None
    }


# Mock user endpoints
@app.get("/users")
def list_users():
    logger.info("List users endpoint called")
    return {
        "users": [
            {"id": 1, "name": "John Doe", "email": "john@example.com"},
            {"id": 2, "name": "Jane Smith", "email": "jane@example.com"}
        ]
    }


@app.get("/users/{user_id}")
def get_user(user_id: int):
    logger.info(f"Get user {user_id} endpoint called")
    return {
        "id": user_id,
        "name": "John Doe",
        "email": "john@example.com"
    }


@app.post("/users")
def create_user():
    logger.info("Create user endpoint called")
    return {"id": 3, "message": "User created successfully"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)