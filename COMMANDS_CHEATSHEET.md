# Start all services
docker-compose up -d

# Start specific service
docker-compose up -d gateway-service

# Stop all services
docker-compose down

# Stop and remove volumes (fresh start)
docker-compose down -v

# Restart a service
docker-compose restart user-service

# Rebuild and restart
docker-compose up -d --build gateway-service

# View logs
docker-compose logs -f
docker-compose logs -f gateway-service
docker-compose logs --tail=100 auth-service

# Check service status
docker-compose ps

# Execute command in container
docker-compose exec postgres psql -U appuser -d appdb
docker-compose exec redis redis-cli

# Scale a service
docker-compose up -d --scale user-service=3

# Remove stopped containers
docker-compose rm