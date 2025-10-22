#!/bin/bash

# verify-services.sh - Test all service health endpoints

set -e

echo "🔍 Verifying all microservices..."
echo ""

# Color codes
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Services to check
declare -A SERVICES=(
    ["Gateway"]="http://localhost:8000/health"
    ["Auth"]="http://localhost:8001/health"
    ["User"]="http://localhost:8002/health"
    ["Group"]="http://localhost:8003/health"
    ["Role"]="http://localhost:8004/health"
    ["Notification"]="http://localhost:8005/health"
    ["Rate Limiter"]="http://localhost:8006/health"
    ["Audit"]="http://localhost:8007/health"
)

# Infrastructure services
declare -A INFRA=(
    ["Consul UI"]="http://localhost:8500/v1/status/leader"
    ["Unleash"]="http://localhost:4242/health"
    ["Kafka UI"]="http://localhost:9090"
    ["Prometheus"]="http://localhost:9091/-/healthy"
    ["Grafana"]="http://localhost:3000/api/health"
    ["Kibana"]="http://localhost:5601/api/status"
    ["MinIO"]="http://localhost:9000/minio/health/live"
)

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  APPLICATION SERVICES"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check application services
for SERVICE in "${!SERVICES[@]}"; do
    URL="${SERVICES[$SERVICE]}"
    printf "%-20s " "$SERVICE Service:"
    
    if curl -s -f -m 5 "$URL" > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Healthy${NC}"
        
        # Get and display service info
        RESPONSE=$(curl -s "$URL")
        echo "  └─ $(echo $RESPONSE | jq -r '.instance_id // .service // "N/A"')"
    else
        echo -e "${RED}✗ Unhealthy${NC}"
    fi
done

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  INFRASTRUCTURE SERVICES"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check infrastructure services
for SERVICE in "${!INFRA[@]}"; do
    URL="${INFRA[$SERVICE]}"
    printf "%-20s " "$SERVICE:"
    
    if curl -s -f -m 5 "$URL" > /dev/null 2>&1; then
        echo -e "${GREEN}✓ Running${NC}"
    else
        echo -e "${YELLOW}⚠ Not responding${NC}"
    fi
done

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  CONSUL SERVICE DISCOVERY"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check Consul service registrations
CONSUL_SERVICES=$(curl -s http://localhost:8500/v1/catalog/services | jq -r 'keys[]' 2>/dev/null || echo "")

if [ -n "$CONSUL_SERVICES" ]; then
    echo "Registered services in Consul:"
    for SVC in $CONSUL_SERVICES; do
        if [ "$SVC" != "consul" ]; then
            COUNT=$(curl -s "http://localhost:8500/v1/health/service/$SVC?passing=true" | jq '. | length')
            echo -e "  ${GREEN}•${NC} $SVC (${COUNT} instance(s))"
        fi
    done
else
    echo -e "${RED}✗ Could not retrieve Consul services${NC}"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  DOCKER CONTAINERS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Show docker container status
docker-compose ps --format "table {{.Name}}\t{{.Status}}\t{{.Ports}}"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  QUICK ACCESS URLS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "  API Gateway:         http://localhost:8000"
echo "  Consul UI:           http://localhost:8500"
echo "  Unleash UI:          http://localhost:4242 (admin/unleash4all)"
echo "  Kafka UI:            http://localhost:9090"
echo "  Prometheus:          http://localhost:9091"
echo "  Grafana:             http://localhost:3000 (admin/admin)"
echo "  Kibana:              http://localhost:5601"
echo "  MinIO Console:       http://localhost:9001 (minioadmin/minioadmin123)"
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Test sample API calls
echo "🧪 Testing sample API calls..."
echo ""

echo "1. Gateway root:"
curl -s http://localhost:8000/ | jq '.'
echo ""

echo "2. Auth service - Login:"
curl -s -X POST http://localhost:8001/auth/login | jq '.'
echo ""

echo "3. User service - List users:"
curl -s http://localhost:8002/users | jq '.'
echo ""

echo "4. Group service - List groups:"
curl -s http://localhost:8003/groups | jq '.'
echo ""

echo "✅ Verification complete!"