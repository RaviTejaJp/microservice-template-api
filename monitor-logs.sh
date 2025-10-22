#!/bin/bash

# monitor-logs.sh - Monitor logs from all services

echo "📊 Monitoring microservices logs..."
echo "Press Ctrl+C to stop"
echo ""

# Function to colorize service names
colorize_logs() {
    sed -e 's/gateway-service/\x1b[36m&\x1b[0m/g' \
        -e 's/auth-service/\x1b[32m&\x1b[0m/g' \
        -e 's/user-service/\x1b[33m&\x1b[0m/g' \
        -e 's/group-service/\x1b[35m&\x1b[0m/g' \
        -e 's/role-service/\x1b[34m&\x1b[0m/g' \
        -e 's/notification-service/\x1b[31m&\x1b[0m/g' \
        -e 's/ERROR/\x1b[1;31m&\x1b[0m/g' \
        -e 's/WARNING/\x1b[1;33m&\x1b[0m/g' \
        -e 's/INFO/\x1b[1;32m&\x1b[0m/g' \
        -e 's/✅/\x1b[1;32m&\x1b[0m/g' \
        -e 's/❌/\x1b[1;31m&\x1b[0m/g' \
        -e 's/🚀/\x1b[1;36m&\x1b[0m/g' \
        -e 's/🛑/\x1b[1;35m&\x1b[0m/g'
}

# Monitor specific services or all
if [ "$1" == "app" ]; then
    echo "Monitoring application services only..."
    docker-compose logs -f --tail=50 \
        gateway-service \
        auth-service \
        user-service \
        group-service \
        role-service \
        notification-service \
        rate-limiter-service \
        audit-service | colorize_logs
elif [ "$1" == "infra" ]; then
    echo "Monitoring infrastructure services only..."
    docker-compose logs -f --tail=50 \
        postgres \
        redis \
        kafka \
        consul \
        unleash | colorize_logs
elif [ -n "$1" ]; then
    echo "Monitoring $1..."
    docker-compose logs -f --tail=100 "$1" | colorize_logs
else
    echo "Monitoring all services..."
    echo "Usage: ./monitor-logs.sh [service-name|app|infra]"
    echo ""
    docker-compose logs -f --tail=50 | colorize_logs
fi