#!/bin/bash

# API Health Monitor - Test Script

BASE_URL="http://localhost:8000"

echo "🧪 Testing API Health Monitor"
echo "=============================="
echo ""

# 1. Health check
echo "1️⃣  Testing health endpoint..."
curl -s "$BASE_URL/healthz" | jq .
echo ""

# 2. System stats
echo "2️⃣  Getting system stats..."
curl -s "$BASE_URL/system/stats" | jq .
echo ""

# 3. Create a monitor
echo "3️⃣  Creating a new monitor..."
MONITOR_ID=$(curl -s -X POST "$BASE_URL/monitors/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test API",
    "endpoint_url": "https://httpbin.org/status/200",
    "http_method": "GET",
    "check_interval": 60,
    "timeout": 10,
    "expected_status_code": 200,
    "user_email": "test@example.com"
  }' | jq -r '.id')

echo "Created monitor: $MONITOR_ID"
echo ""

# 4. List monitors
echo "4️⃣  Listing all monitors..."
curl -s "$BASE_URL/monitors/" | jq '.[] | {name, endpoint_url, current_status}'
echo ""

# 5. Get specific monitor
echo "5️⃣  Getting monitor details..."
curl -s "$BASE_URL/monitors/$MONITOR_ID" | jq .
echo ""

# 6. Update monitor
echo "6️⃣  Updating monitor..."
curl -s -X PUT "$BASE_URL/monitors/$MONITOR_ID" \
  -H "Content-Type: application/json" \
  -d '{
    "check_interval": 120
  }' | jq .
echo ""

echo "✅ API tests completed!"