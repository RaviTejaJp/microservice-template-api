#!/bin/bash

# test-apis.sh - Comprehensive API testing script

set -e

GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo "🧪 Testing Microservices APIs"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Base URLs
GATEWAY="http://localhost:8000"
AUTH="http://localhost:8001"
USER="http://localhost:8002"
GROUP="http://localhost:8003"
ROLE="http://localhost:8004"
NOTIFICATION="http://localhost:8005"

# Test function
test_endpoint() {
    local NAME=$1
    local METHOD=$2
    local URL=$3
    local DATA=$4
    
    echo -n "Testing: $NAME ... "
    
    if [ "$METHOD" == "GET" ]; then
        RESPONSE=$(curl -s -w "\n%{http_code}" "$URL")
    else
        RESPONSE=$(curl -s -w "\n%{http_code}" -X "$METHOD" -H "Content-Type: application/json" -d "$DATA" "$URL")
    fi
    
    HTTP_CODE=$(echo "$RESPONSE" | tail -n1)
    BODY=$(echo "$RESPONSE" | head -n-1)
    
    if [ "$HTTP_CODE" -ge 200 ] && [ "$HTTP_CODE" -lt 300 ]; then
        echo -e "${GREEN}✓ Pass${NC} (HTTP $HTTP_CODE)"
        echo "  Response: $(echo $BODY | jq -c '.' 2>/dev/null || echo $BODY)"
    else
        echo -e "${RED}✗ Fail${NC} (HTTP $HTTP_CODE)"
        echo "  Response: $BODY"
    fi
    echo ""
}

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  HEALTH CHECKS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

test_endpoint "Gateway Health" "GET" "$GATEWAY/health"
test_endpoint "Auth Health" "GET" "$AUTH/health"
test_endpoint "User Health" "GET" "$USER/health"
test_endpoint "Group Health" "GET" "$GROUP/health"
test_endpoint "Role Health" "GET" "$ROLE/health"
test_endpoint "Notification Health" "GET" "$NOTIFICATION/health"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  AUTH SERVICE"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

test_endpoint "Register User" "POST" "$AUTH/auth/register" '{"email":"test@example.com","password":"test123"}'
test_endpoint "Login User" "POST" "$AUTH/auth/login" '{"email":"test@example.com","password":"test123"}'
test_endpoint "Verify Token" "GET" "$AUTH/auth/verify"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  USER SERVICE"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

test_endpoint "List Users" "GET" "$USER/users"
test_endpoint "Get User by ID" "GET" "$USER/users/1"
test_endpoint "Create User" "POST" "$USER/users" '{"name":"John Doe","email":"john@example.com"}'

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  GROUP SERVICE"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

test_endpoint "List Groups" "GET" "$GROUP/groups"
test_endpoint "Get Group by ID" "GET" "$GROUP/groups/1"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  ROLE SERVICE"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

test_endpoint "List Roles" "GET" "$ROLE/roles"
test_endpoint "Get Role by ID" "GET" "$ROLE/roles/1"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  NOTIFICATION SERVICE"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

test_endpoint "Send Notification" "POST" "$NOTIFICATION/notifications/send" '{"type":"email","message":"Test notification"}'
test_endpoint "Get Notification" "GET" "$NOTIFICATION/notifications/1"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  READINESS CHECKS"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

test_endpoint "Gateway Ready" "GET" "$GATEWAY/ready"
test_endpoint "Auth Ready" "GET" "$AUTH/ready"
test_endpoint "User Ready" "GET" "$USER/ready"

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ API Testing Complete!"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"