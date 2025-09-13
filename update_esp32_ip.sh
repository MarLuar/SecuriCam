#!/bin/bash
# Script to update ESP32 IP address in all configuration files

if [ "$#" -ne 1 ]; then
    echo "Usage: $0 <new_esp32_ip>"
    echo "Example: $0 192.168.1.150"
    exit 1
fi

NEW_IP=$1
OLD_IP="10.181.139.192"

echo "🔄 Updating ESP32 IP from $OLD_IP to $NEW_IP..."
echo ""

# Update integration config.json
CONFIG_FILE="/home/koogs/Documents/esp32-security-system/integration/config.json"
if [ -f "$CONFIG_FILE" ]; then
    echo "📝 Updating $CONFIG_FILE"
    sed -i "s/$OLD_IP/$NEW_IP/g" "$CONFIG_FILE"
    echo "✅ Updated integration config.json"
else
    echo "❌ Config file not found: $CONFIG_FILE"
fi

# Update ESP32 bridge configuration
BRIDGE_FILE="/home/koogs/Documents/esp32-security-system/integration/esp32_stream_bridge.py"
if [ -f "$BRIDGE_FILE" ]; then
    echo "📝 Updating $BRIDGE_FILE"
    sed -i "s/'ip': '$OLD_IP'/'ip': '$NEW_IP'/g" "$BRIDGE_FILE"
    echo "✅ Updated ESP32 stream bridge"
else
    echo "❌ Bridge file not found: $BRIDGE_FILE"
fi

echo ""
echo "🔍 Verification - Current IP settings:"
echo ""
echo "Integration config.json:"
grep -A5 '"esp32"' "$CONFIG_FILE" | grep "ip_address\|endpoints" || echo "❌ Not found"

echo ""
echo "ESP32 bridge script:"
grep -A3 "ESP32_CONFIG" "$BRIDGE_FILE" | grep "ip" || echo "❌ Not found"

echo ""
echo "🧪 Testing connection to new IP..."
if ping -c 1 -W 2 "$NEW_IP" >/dev/null 2>&1; then
    echo "✅ $NEW_IP is reachable"
    
    if curl -m 3 "http://$NEW_IP/" >/dev/null 2>&1; then
        echo "✅ ESP32 web server is responding"
    else
        echo "⚠️ ESP32 web server not responding (may need time to start)"
    fi
else
    echo "❌ $NEW_IP is not reachable - check the IP address"
fi

echo ""
echo "📱 Remember to update your Android app settings too!"
echo "   Server URL: http://127.0.0.1:5003 (should not change)"
echo "   ESP32 IP in app: $NEW_IP"
