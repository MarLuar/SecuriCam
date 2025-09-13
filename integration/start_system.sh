#!/bin/bash

echo "🚀 ESP32 Security System - Complete Startup Script"
echo "=================================================="

# Function to check if a command succeeded
check_success() {
    if [ $? -eq 0 ]; then
        echo "✅ $1"
    else
        echo "❌ $1"
        return 1
    fi
}

# Function to kill processes on port 5003
kill_port_5003() {
    echo "🔫 Killing processes on port 5003..."
    
    # Method 1: Using lsof
    PIDS=$(sudo lsof -t -i:5003 2>/dev/null)
    if [ -n "$PIDS" ]; then
        echo "Found processes on port 5003: $PIDS"
        sudo kill -9 $PIDS
        check_success "Killed processes using lsof"
    else
        echo "ℹ️ No processes found on port 5003 (lsof)"
    fi
    
    # Method 2: Using fuser as backup
    sudo fuser -k 5003/tcp 2>/dev/null
    if [ $? -eq 0 ]; then
        echo "✅ Additional cleanup with fuser"
    fi
    
    # Wait a moment for processes to fully terminate
    sleep 2
    
    # Verify port is free
    if sudo lsof -i:5003 >/dev/null 2>&1; then
        echo "⚠️ Port 5003 may still be in use"
    else
        echo "✅ Port 5003 is now free"
    fi
}

# Function to test ESP32 connectivity
test_esp32() {
    echo "🔍 Testing ESP32 connectivity..."
    
    ESP32_IP="10.210.171.192"
    
    # Test ping
    if ping -c 1 -W 3 "$ESP32_IP" >/dev/null 2>&1; then
        echo "✅ ESP32 is reachable via ping"
    else
        echo "❌ ESP32 is not reachable via ping"
        return 1
    fi
    
    # Test HTTP on port 80
    if curl -s --connect-timeout 5 "http://$ESP32_IP/" >/dev/null; then
        echo "✅ ESP32 HTTP interface is accessible"
    else
        echo "❌ ESP32 HTTP interface is not accessible"
        return 1
    fi
    
    # Test stream port
    if curl -I --connect-timeout 5 "http://$ESP32_IP:81/stream" >/dev/null 2>&1; then
        echo "✅ ESP32 stream port is accessible"
    else
        echo "❌ ESP32 stream port is not accessible"
        return 1
    fi
    
    return 0
}

# Function to start the integrated system
start_system() {
    echo "🚀 Starting ESP32 Security System..."
    
    cd /home/koogs/Documents/esp32-security-system/integration
    
    # Run the system with automatic yes response
    echo "y" | python3 start_integrated_system.py
}

# Main execution
echo "📡 Current network: $(nmcli -t -f SSID dev wifi show-password 2>/dev/null | head -1 || echo 'Unknown')"
echo "🌐 Your IP: $(hostname -I | awk '{print $1}')"
echo "🎯 ESP32 IP: 10.210.171.192"
echo ""

# Step 1: Kill processes on port 5003
kill_port_5003
echo ""

# Step 2: Test ESP32 connectivity
if test_esp32; then
    echo ""
    echo "✅ ESP32 connectivity verified!"
    echo ""
    
    # Step 3: Start the system
    start_system
else
    echo ""
    echo "❌ ESP32 connectivity failed!"
    echo ""
    echo "🔧 Troubleshooting steps:"
    echo "1. Check that ESP32 is powered on"
    echo "2. Verify ESP32 is connected to 'Redmi Note 13' network"
    echo "3. Check ESP32 serial monitor for actual IP address"
    echo "4. Try power cycling the ESP32"
    echo ""
    echo "🔍 You can manually test connectivity with:"
    echo "   ping 10.210.171.192"
    echo "   curl http://10.210.171.192/"
    echo ""
    echo "❓ Would you like to start the system anyway? (y/N)"
    read -r response
    if [[ "$response" =~ ^[Yy]$ ]]; then
        start_system
    else
        echo "Startup cancelled."
    fi
fi
