#!/bin/bash

echo "🔧 ESP32 Security System - Network Configuration Helper"
echo "======================================================"

# Get current network info
echo "📡 Current Network Information:"
echo "Your IP: $(hostname -I | awk '{print $1}')"
echo "Network: $(ip route | grep wlp1s0 | grep 'proto kernel' | awk '{print $1}')"
echo "Gateway: $(ip route | grep default | awk '{print $3}')"
echo ""

# Check WiFi connection
echo "📶 WiFi Connection:"
nmcli dev wifi show-password | grep SSID || echo "Not showing current SSID"
echo ""

echo "🔍 Quick network scan for active devices..."
# Quick scan of likely ESP32 IPs
for i in {1..20} {180..200}; do
    ip="10.249.66.$i"
    if ping -c 1 -W 1 "$ip" >/dev/null 2>&1; then
        echo "✅ Device found: $ip"
        # Quick check if it responds to HTTP on port 80
        if curl -s --connect-timeout 2 "http://$ip/" >/dev/null 2>&1; then
            echo "   📡 HTTP server detected on port 80"
        fi
    fi
done

echo ""
echo "🔧 Steps to fix ESP32 connection:"
echo "1. Check your ESP32 serial monitor for the actual IP address"
echo "2. Make sure ESP32 is connected to 'Redmi Note 13' network"
echo "3. If needed, power cycle the ESP32 to get a new IP"
echo "4. Update the configuration files with the correct IP"
echo ""
echo "💡 You can also check your router's admin panel for connected devices"
