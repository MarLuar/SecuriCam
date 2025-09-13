#!/bin/bash

# Test ESP32 Communication Script
# This script helps debug communication issues with the ESP32

ESP32_IP="10.210.171.192"  # Change this to your ESP32's IP address

echo "🔧 ESP32 Communication Test"
echo "=========================="

# Check if ESP32 IP is provided as argument
if [ ! -z "$1" ]; then
    ESP32_IP="$1"
fi

echo "📍 Testing ESP32 at IP: $ESP32_IP"
echo ""

# Test 1: Basic ping
echo "1️⃣ Testing network connectivity (ping)..."
if ping -c 3 "$ESP32_IP" > /dev/null 2>&1; then
    echo "   ✅ ESP32 is reachable via ping"
else
    echo "   ❌ ESP32 is NOT reachable via ping"
    echo "   💡 Check if ESP32 is powered on and connected to network"
fi
echo ""

# Test 2: Test /status endpoint
echo "2️⃣ Testing /status endpoint..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "http://$ESP32_IP/status" --connect-timeout 5)
if [ "$HTTP_CODE" = "200" ]; then
    echo "   ✅ /status endpoint is working (HTTP $HTTP_CODE)"
    echo "   📄 Status response:"
    curl -s "http://$ESP32_IP/status" --connect-timeout 5 | jq . 2>/dev/null || curl -s "http://$ESP32_IP/status" --connect-timeout 5
else
    echo "   ❌ /status endpoint failed (HTTP $HTTP_CODE)"
fi
echo ""

# Test 3: Test GET /settings endpoint
echo "3️⃣ Testing GET /settings endpoint..."
HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "http://$ESP32_IP/settings" --connect-timeout 5)
if [ "$HTTP_CODE" = "200" ]; then
    echo "   ✅ GET /settings endpoint is working (HTTP $HTTP_CODE)"
    echo "   📄 Current settings:"
    curl -s "http://$ESP32_IP/settings" --connect-timeout 5 | jq . 2>/dev/null || curl -s "http://$ESP32_IP/settings" --connect-timeout 5
else
    echo "   ❌ GET /settings endpoint failed (HTTP $HTTP_CODE)"
fi
echo ""

# Test 4: Test POST /settings endpoint
echo "4️⃣ Testing POST /settings endpoint..."
TEST_JSON='{
    "wifi_ssid": "test_ssid",
    "wifi_password": "test_password",
    "owner_number": "+1234567890",
    "police_number": "+0987654321",
    "owner_telegram_chat_id": "123456789",
    "police_telegram_chat_id": "987654321",
    "telegram_enabled": true,
    "auto_stop_timer_seconds": 120
}'

echo "   📤 Sending test JSON:"
echo "$TEST_JSON" | jq . 2>/dev/null || echo "$TEST_JSON"

RESPONSE=$(curl -s -w "HTTPSTATUS:%{http_code}" -X POST \
    -H "Content-Type: application/json" \
    -d "$TEST_JSON" \
    "http://$ESP32_IP/settings" --connect-timeout 10)

HTTP_CODE=$(echo $RESPONSE | tr -d '\n' | sed -e 's/.*HTTPSTATUS://')
BODY=$(echo $RESPONSE | sed -e 's/HTTPSTATUS:.*//g')

if [ "$HTTP_CODE" = "200" ]; then
    echo "   ✅ POST /settings endpoint is working (HTTP $HTTP_CODE)"
    echo "   📄 Response:"
    echo "$BODY" | jq . 2>/dev/null || echo "$BODY"
else
    echo "   ❌ POST /settings endpoint failed (HTTP $HTTP_CODE)"
    echo "   📄 Response:"
    echo "$BODY"
fi
echo ""

echo "🏁 Test completed!"
echo ""
echo "💡 Usage tips:"
echo "   - If ping fails, check network connectivity"
echo "   - If /status fails, ESP32 web server may not be running"
echo "   - If /settings GET works but POST fails, check ESP32 logs for JSON parsing errors"
echo "   - Monitor ESP32 serial output while running this test"
