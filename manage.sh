#!/bin/bash

# ESP32 Security System - Project Management Script
# This script helps manage the ESP32 security system project

PROJECT_DIR="/home/koogs/Documents/esp32-security-system"
ESP32_FIRMWARE_DIR="$PROJECT_DIR/esp32-firmware"
ANDROID_APP_DIR="$PROJECT_DIR/android-app"

echo "=== ESP32 Security System Management ==="
echo ""

show_usage() {
    echo "Usage: $0 [command]"
    echo ""
    echo "Commands:"
    echo "  status      - Show project status and ESP32 IP"
    echo "  build-app   - Build Android APK"
    echo "  install-app - Install APK to connected Android device"
    echo "  libraries   - Check ESP32 library installation status"
    echo "  ip-scan     - Scan network for ESP32 device"
    echo "  test-esp32  - Test ESP32 connectivity"
    echo "  logs        - Show recent build logs"
    echo "  clean       - Clean build artifacts"
    echo ""
}

check_esp32_ip() {
    echo "🔍 Scanning network for ESP32 device..."
    
    # Get current network range
    NETWORK=$(ip route | grep "192.168" | head -1 | awk '{print $1}' | sed 's/\.[0-9]*\/.*/.0\/24/')
    if [ -z "$NETWORK" ]; then
        NETWORK="192.168.1.0/24"
    fi
    
    echo "Scanning network: $NETWORK"
    
    # Scan for devices with port 81 open (ESP32 stream server)
    for ip in $(nmap -n -sn $NETWORK 2>/dev/null | grep "Nmap scan report" | awk '{print $5}'); do
        if nc -z -w3 $ip 81 2>/dev/null; then
            echo "✅ Found ESP32 at: $ip:81"
            
            # Try to get device info
            response=$(curl -s --connect-timeout 3 "http://$ip:81/capture" -I | head -1)
            if [[ $response == *"200"* ]]; then
                echo "   📷 Camera stream working"
            fi
        fi
    done
}

build_android_app() {
    echo "🔨 Building Android APK..."
    cd "$PROJECT_DIR"
    
    if ./gradlew :android-app:assembleDebug; then
        echo "✅ Android APK built successfully!"
        echo "📱 APK location: $ANDROID_APP_DIR/build/outputs/apk/debug/android-app-debug.apk"
        
        # Show APK info
        APK_SIZE=$(du -h "$ANDROID_APP_DIR/build/outputs/apk/debug/android-app-debug.apk" 2>/dev/null | cut -f1)
        if [ ! -z "$APK_SIZE" ]; then
            echo "📦 APK size: $APK_SIZE"
        fi
    else
        echo "❌ Android APK build failed!"
        return 1
    fi
}

install_android_app() {
    echo "📱 Installing APK to Android device..."
    
    APK_PATH="$ANDROID_APP_DIR/build/outputs/apk/debug/android-app-debug.apk"
    
    if [ ! -f "$APK_PATH" ]; then
        echo "❌ APK not found. Building first..."
        build_android_app || return 1
    fi
    
    # Check if ADB is available
    if ! command -v adb &> /dev/null; then
        echo "❌ ADB not found. Install Android SDK platform-tools."
        return 1
    fi
    
    # Check for connected devices
    DEVICES=$(adb devices | grep -v "List of devices" | grep "device$" | wc -l)
    
    if [ "$DEVICES" -eq 0 ]; then
        echo "❌ No Android devices connected via USB debugging."
        echo "Enable USB debugging and connect your device."
        return 1
    fi
    
    echo "📲 Installing APK..."
    if adb install -r "$APK_PATH"; then
        echo "✅ SecuriCam app installed successfully!"
        echo "🚀 Launch the app and configure your ESP32 IP address."
    else
        echo "❌ APK installation failed!"
        return 1
    fi
}

check_libraries() {
    echo "📚 Checking ESP32 library installation..."
    cd "$ESP32_FIRMWARE_DIR"
    
    if [ -f "check_libraries.sh" ]; then
        chmod +x check_libraries.sh
        ./check_libraries.sh
    else
        echo "❌ Library check script not found!"
    fi
}

test_esp32_connection() {
    echo "🧪 Testing ESP32 connectivity..."
    
    read -p "Enter ESP32 IP address (or press Enter to scan): " ESP32_IP
    
    if [ -z "$ESP32_IP" ]; then
        check_esp32_ip
        return
    fi
    
    echo "Testing ESP32 at: $ESP32_IP"
    
    # Test different endpoints
    endpoints=("81/stream:Stream Server" "81/capture:Capture" "82:WebSocket" "80:Main Server")
    
    for endpoint in "${endpoints[@]}"; do
        port_path=${endpoint%%:*}
        description=${endpoint##*:}
        
        if [[ $port_path == *"/"* ]]; then
            port=${port_path%%/*}
            path="/${port_path#*/}"
        else
            port=$port_path
            path=""
        fi
        
        echo -n "  Testing $description ($port$path)... "
        
        if nc -z -w3 $ESP32_IP $port 2>/dev/null; then
            if [ ! -z "$path" ]; then
                response=$(curl -s --connect-timeout 3 "http://$ESP32_IP:$port$path" -I | head -1)
                if [[ $response == *"200"* ]]; then
                    echo "✅ Working"
                else
                    echo "⚠️  Port open but HTTP failed"
                fi
            else
                echo "✅ Port open"
            fi
        else
            echo "❌ Failed"
        fi
    done
}

show_project_status() {
    echo "📊 Project Status:"
    echo ""
    
    # ESP32 Firmware
    echo "🔧 ESP32 Firmware:"
    if [ -f "$ESP32_FIRMWARE_DIR/esp32_security_system/esp32_security_system.ino" ]; then
        echo "  ✅ Firmware code: Ready"
        lines=$(wc -l < "$ESP32_FIRMWARE_DIR/esp32_security_system/esp32_security_system.ino")
        echo "     Lines of code: $lines"
    else
        echo "  ❌ Firmware code: Missing"
    fi
    
    # Android App
    echo ""
    echo "📱 Android App:"
    if [ -f "$ANDROID_APP_DIR/src/main/java/com/security/esp32cam/MainActivity.java" ]; then
        echo "  ✅ Android code: Ready"
        
        if [ -f "$ANDROID_APP_DIR/build/outputs/apk/debug/android-app-debug.apk" ]; then
            echo "  ✅ APK: Built"
            apk_date=$(stat -c %y "$ANDROID_APP_DIR/build/outputs/apk/debug/android-app-debug.apk" | cut -d' ' -f1)
            echo "     Built: $apk_date"
        else
            echo "  ⚠️  APK: Not built (run: $0 build-app)"
        fi
    else
        echo "  ❌ Android code: Missing"
    fi
    
    # Libraries
    echo ""
    echo "📚 Libraries:"
    if [ -f "$ESP32_FIRMWARE_DIR/LIBRARY_STATUS.md" ]; then
        echo "  ✅ Installation guide: Available"
    fi
    
    # Network scan
    echo ""
    check_esp32_ip
}

clean_project() {
    echo "🧹 Cleaning build artifacts..."
    
    cd "$PROJECT_DIR"
    
    # Clean Android build
    if [ -d "$ANDROID_APP_DIR/build" ]; then
        echo "  Cleaning Android build..."
        ./gradlew :android-app:clean
    fi
    
    # Clean Gradle cache
    if [ -d ".gradle" ]; then
        echo "  Cleaning Gradle cache..."
        rm -rf .gradle/configuration-cache/
    fi
    
    echo "✅ Clean complete!"
}

# Main command handling
case "$1" in
    "status")
        show_project_status
        ;;
    "build-app")
        build_android_app
        ;;
    "install-app")
        install_android_app
        ;;
    "libraries")
        check_libraries
        ;;
    "ip-scan")
        check_esp32_ip
        ;;
    "test-esp32")
        test_esp32_connection
        ;;
    "clean")
        clean_project
        ;;
    "logs")
        echo "📋 Recent build logs:"
        find "$PROJECT_DIR" -name "*.log" -type f -mtime -1 2>/dev/null | head -5
        ;;
    *)
        show_usage
        ;;
esac
