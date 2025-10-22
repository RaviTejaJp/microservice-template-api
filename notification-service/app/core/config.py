from pydantic_settings import BaseSettings
import socket
import os

class Settings(BaseSettings):
    service_name: str = os.getenv("SERVICE_NAME", "notification-service")
    service_host: str = "0.0.0.0"
    service_port: int = 8000
    environment: str = "development"
    instance_id: str = socket.gethostname()
    
    consul_host: str = "consul"
    consul_port: int = 8500
    
    database_url: str = os.getenv("DATABASE_URL", "")
    redis_host: str = os.getenv("REDIS_HOST", "redis")
    redis_port: int = 6379
    redis_password: str = os.getenv("REDIS_PASSWORD", "")
    kafka_broker: str = os.getenv("KAFKA_BROKER", "kafka:9092")
    unleash_url: str = os.getenv("UNLEASH_URL", "http://unleash:4242/api")
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    
    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()