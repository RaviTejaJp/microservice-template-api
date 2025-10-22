# app/main.py (Use for: group-service, role-service, notification-service, 
#                        rate-limiter-service, audit-service)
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
    
    # Log configuration
    if settings.database_url:
        logger.info(f"Database URL configured: {settings.database_url[:30]}...")
    if settings.kafka_broker:
        logger.info(f"Kafka broker configured: {settings.kafka_broker}")
    
    yield
    
    logger.info(f"🛑 {settings.service_name} shutting down...")
    consul_client.deregister_service()


app = FastAPI(
    title=settings.service_name,
    description=f"{settings.service_name.replace('-', ' ').title()}",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def root():
    return {
        "service": settings.service_name,
        "status": "running",
        "message": f"{settings.service_name} is operational"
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
    checks = {
        "consul": consul_client.consul is not None
    }
    
    if settings.database_url:
        checks["database"] = True
    if settings.kafka_broker:
        checks["kafka"] = True
    
    all_ready = all(checks.values())
    
    return {
        "status": "ready" if all_ready else "not_ready",
        "service": settings.service_name,
        "checks": checks
    }


@app.get("/metrics")
def metrics():
    return {
        "service": settings.service_name,
        "requests_total": 0,
        "requests_failed": 0
    }


# Add service-specific mock endpoints based on service name

# For group-service
if settings.service_name == "group-service":
    @app.get("/groups")
    def list_groups():
        logger.info("List groups endpoint called")
        return {"groups": [{"id": 1, "name": "Admins"}, {"id": 2, "name": "Users"}]}
    
    @app.get("/groups/{group_id}")
    def get_group(group_id: int):
        logger.info(f"Get group {group_id} endpoint called")
        return {"id": group_id, "name": "Admin Group"}

# For role-service
elif settings.service_name == "role-service":
    @app.get("/roles")
    def list_roles():
        logger.info("List roles endpoint called")
        return {"roles": [{"id": 1, "name": "admin"}, {"id": 2, "name": "user"}]}
    
    @app.get("/roles/{role_id}")
    def get_role(role_id: int):
        logger.info(f"Get role {role_id} endpoint called")
        return {"id": role_id, "name": "admin"}

# For notification-service
elif settings.service_name == "notification-service":
    @app.post("/notifications/send")
    def send_notification():
        logger.info("Send notification endpoint called")
        return {"message": "Notification sent successfully"}
    
    @app.get("/notifications/{notification_id}")
    def get_notification(notification_id: int):
        logger.info(f"Get notification {notification_id} endpoint called")
        return {"id": notification_id, "status": "sent"}

# For rate-limiter-service
elif settings.service_name == "rate-limiter-service":
    @app.post("/rate-limit/check")
    def check_rate_limit():
        logger.info("Rate limit check endpoint called")
        return {"allowed": True, "remaining": 100}

# For audit-service
elif settings.service_name == "audit-service":
    @app.post("/audit/log")
    def log_audit():
        logger.info("Audit log endpoint called")
        return {"message": "Audit logged successfully"}
    
    @app.get("/audit/logs")
    def get_audit_logs():
        logger.info("Get audit logs endpoint called")
        return {"logs": [{"id": 1, "action": "login", "timestamp": "2024-01-01"}]}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)