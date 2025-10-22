import consul
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

class ConsulClient:
    def __init__(self):
        try:
            self.consul = consul.Consul(
                host=settings.consul_host,
                port=settings.consul_port
            )
            self.service_id = f"{settings.service_name}-{settings.instance_id}"
            logger.info(f"Consul client initialized for {self.service_id}")
        except Exception as e:
            logger.error(f"Failed to initialize Consul client: {e}")
            self.consul = None
    
    def register_service(self):
        if not self.consul:
            logger.warning("Consul client not available, skipping registration")
            return
        
        try:
            self.consul.agent.service.register(
                name=settings.service_name,
                service_id=self.service_id,
                address=settings.instance_id,
                port=settings.service_port,
                tags=[settings.environment, "v1", "api"],
                check=consul.Check.http(
                    url=f"http://{settings.instance_id}:{settings.service_port}/health",
                    interval="10s",
                    timeout="5s",
                    deregister="30s"
                )
            )
            logger.info(f"✅ Service {self.service_id} registered with Consul")
        except Exception as e:
            logger.error(f"❌ Failed to register service: {e}")
    
    def deregister_service(self):
        if not self.consul:
            return
        
        try:
            self.consul.agent.service.deregister(self.service_id)
            logger.info(f"Service {self.service_id} deregistered from Consul")
        except Exception as e:
            logger.error(f"Failed to deregister service: {e}")

consul_client = ConsulClient()