#!/bin/bash
# ESP32 Security System - Linux Network Configuration Script
# Automatically configures WiFi and updates system with ESP32 IP addresses

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
PROJECT_DIR="/home/koogs/Documents/esp32-security-system"
CONFIG_FILE="$PROJECT_DIR/integration/config.json"
BRIDGE_FILE="$PROJECT_DIR/integration/esp32_stream_bridge.py"

echo -e "${BLUE}================================${NC}"
echo -e "${BLUE}ESP32 Security System${NC}"
echo -e "${BLUE}Network Configuration Tool${NC}"
echo -e "${BLUE}================================${NC}"
echo ""

# Function to print colored output
print_status() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

# Check if running as root for WiFi operations
check_permissions() {
    if [[ $EUID -eq 0 ]]; then
        print_warning "Running as root. This is needed for WiFi configuration."
    else
        print_info "For WiFi configuration, you may need to run with sudo."
    fi
}

# Get current network information
get_network_info() {
    echo -e "${BLUE}📡 Current Network Information:${NC}"
    
    # Get current IP and network
    CURRENT_IP=$(ip route get 8.8.8.8 | grep -oP 'src \K\S+' 2>/dev/null || echo "Not connected")
    GATEWAY=$(ip route | grep default | awk '{print $3}' | head -n1)
    
    if [[ "$CURRENT_IP" != "Not connected" && -n "$GATEWAY" ]]; then
        NETWORK_PREFIX=$(echo $GATEWAY | cut -d'.' -f1-3)
        echo "   Current IP: $CURRENT_IP"
        echo "   Gateway: $GATEWAY" 
        echo "   Network: ${NETWORK_PREFIX}.0/24"
        
        # Get WiFi information if available
        WIFI_INTERFACE=$(iw dev | awk '$1=="Interface"{print $2}' | head -n1)
        if [[ -n "$WIFI_INTERFACE" ]]; then
            CURRENT_SSID=$(iwgetid -r 2>/dev/null || echo "Unknown")
            if [[ "$CURRENT_SSID" != "Unknown" ]]; then
                echo "   WiFi SSID: $CURRENT_SSID"
                echo "   WiFi Interface: $WIFI_INTERFACE"
            fi
        fi
    else
        print_error "Not connected to any network"
        CURRENT_IP="Not connected"
    fi
    echo ""
}

# Configure WiFi with new credentials
configure_wifi() {
    local ssid="$1"
    local password="$2"
    
    print_info "Configuring WiFi connection..."
    
    # Find WiFi interface
    WIFI_INTERFACE=$(iw dev | awk '$1=="Interface"{print $2}' | head -n1)
    
    if [[ -z "$WIFI_INTERFACE" ]]; then
        print_error "No WiFi interface found"
        return 1
    fi
    
    print_info "Using WiFi interface: $WIFI_INTERFACE"
    
    # Method 1: Try nmcli (NetworkManager) if available
    if command -v nmcli &> /dev/null; then
        print_info "Using NetworkManager (nmcli)..."
        
        # Delete existing connection if it exists
        nmcli connection delete "$ssid" 2>/dev/null || true
        
        # Create new WiFi connection
        if nmcli device wifi connect "$ssid" password "$password" 2>/dev/null; then
            print_status "Connected to $ssid using NetworkManager"
            sleep 5  # Wait for connection to establish
            return 0
        else
            print_warning "NetworkManager connection failed, trying wpa_supplicant..."
        fi
    fi
    
    # Method 2: Use wpa_supplicant
    if command -v wpa_supplicant &> /dev/null; then
        print_info "Using wpa_supplicant..."
        
        # Create wpa_supplicant configuration
        local WPA_CONFIG="/tmp/wpa_supplicant_esp32.conf"
        cat > "$WPA_CONFIG" << EOF
network={
    ssid="$ssid"
    psk="$password"
    key_mgmt=WPA-PSK
}
EOF
        
        # Stop existing wpa_supplicant processes
        sudo pkill wpa_supplicant 2>/dev/null || true
        sleep 2
        
        # Start wpa_supplicant
        sudo wpa_supplicant -B -i "$WIFI_INTERFACE" -c "$WPA_CONFIG" &
        sleep 5
        
        # Get DHCP lease
        if sudo dhclient "$WIFI_INTERFACE" 2>/dev/null; then
            print_status "Connected to $ssid using wpa_supplicant"
            rm -f "$WPA_CONFIG"
            return 0
        else
            print_error "Failed to get IP address via DHCP"
            rm -f "$WPA_CONFIG"
            return 1
        fi
    fi
    
    print_error "No suitable WiFi configuration method found"
    print_info "Please manually connect to WiFi network: $ssid"
    return 1
}

# Scan for ESP32 devices on network
scan_for_esp32() {
    print_info "Scanning network for ESP32 devices..."
    
    # Get current network info
    GATEWAY=$(ip route | grep default | awk '{print $3}' | head -n1)
    if [[ -z "$GATEWAY" ]]; then
        print_error "No network gateway found. Please connect to network first."
        return 1
    fi
    
    NETWORK_PREFIX=$(echo $GATEWAY | cut -d'.' -f1-3)
    echo "   Scanning network: ${NETWORK_PREFIX}.0/24"
    echo ""
    
    # Scan for devices with open ports 80 and 81 (ESP32 typical ports)
    ESP32_CANDIDATES=()
    
    print_info "Scanning IP range ${NETWORK_PREFIX}.100-200 for ESP32 devices..."
    
    for i in {100..200}; do
        IP="${NETWORK_PREFIX}.$i"
        
        # Quick ping test
        if ping -c 1 -W 1 "$IP" &>/dev/null; then
            echo -n "   Testing $IP... "
            
            # Test for ESP32 web server characteristics
            HTTP_RESPONSE=$(curl -s -m 3 "http://$IP/" 2>/dev/null || echo "")
            HTTP_80_STATUS=$(curl -s -o /dev/null -w "%{http_code}" -m 3 "http://$IP/" 2>/dev/null || echo "000")
            HTTP_81_STATUS=$(curl -s -o /dev/null -w "%{http_code}" -m 3 "http://$IP:81/stream" 2>/dev/null || echo "000")
            
            # Check if it looks like ESP32-CAM
            if [[ "$HTTP_80_STATUS" == "200" ]] || [[ "$HTTP_81_STATUS" == "200" ]]; then
                # Try to get a capture to confirm it's ESP32-CAM
                CAPTURE_STATUS=$(curl -s -o /dev/null -w "%{http_code}" -m 5 "http://$IP/capture" 2>/dev/null || echo "000")
                
                if [[ "$CAPTURE_STATUS" == "200" ]]; then
                    echo -e "${GREEN}ESP32-CAM found!${NC}"
                    ESP32_CANDIDATES+=("$IP")
                elif [[ "$HTTP_80_STATUS" == "200" ]]; then
                    echo -e "${YELLOW}Web server (possibly ESP32)${NC}"
                    ESP32_CANDIDATES+=("$IP")
                else
                    echo "Web server (not ESP32)"
                fi
            else
                echo "No web server"
            fi
        fi
    done
    
    echo ""
    
    # Present results
    if [[ ${#ESP32_CANDIDATES[@]} -eq 0 ]]; then
        print_error "No ESP32 devices found on network ${NETWORK_PREFIX}.0/24"
        print_info "Make sure your ESP32 is:"
        echo "   1. Powered on and connected to WiFi"
        echo "   2. On the same network as this computer"
        echo "   3. Running the ESP32-CAM firmware"
        return 1
    fi
    
    print_status "Found ${#ESP32_CANDIDATES[@]} potential ESP32 device(s):"
    for i in "${!ESP32_CANDIDATES[@]}"; do
        echo "   $((i+1)). ${ESP32_CANDIDATES[i]}"
    done
    echo ""
    
    # Let user select if multiple devices found
    if [[ ${#ESP32_CANDIDATES[@]} -eq 1 ]]; then
        SELECTED_ESP32="${ESP32_CANDIDATES[0]}"
        print_info "Automatically selected: $SELECTED_ESP32"
    else
        while true; do
            read -p "Select ESP32 device (1-${#ESP32_CANDIDATES[@]}): " selection
            if [[ "$selection" =~ ^[0-9]+$ ]] && [[ "$selection" -ge 1 ]] && [[ "$selection" -le ${#ESP32_CANDIDATES[@]} ]]; then
                SELECTED_ESP32="${ESP32_CANDIDATES[$((selection-1))]}"
                break
            else
                print_error "Invalid selection. Please enter a number between 1 and ${#ESP32_CANDIDATES[@]}"
            fi
        done
    fi
    
    # Test the selected ESP32
    print_info "Testing ESP32 at $SELECTED_ESP32..."
    
    # Test capture endpoint
    if curl -s -o /tmp/test_capture.jpg -m 10 "http://$SELECTED_ESP32/capture" 2>/dev/null; then
        CAPTURE_SIZE=$(stat -c%s /tmp/test_capture.jpg 2>/dev/null || echo "0")
        if [[ "$CAPTURE_SIZE" -gt 1000 ]]; then
            print_status "ESP32 camera capture test successful (${CAPTURE_SIZE} bytes)"
        else
            print_warning "ESP32 responded but capture may have failed"
        fi
        rm -f /tmp/test_capture.jpg
    else
        print_warning "Could not test camera capture"
    fi
    
    # Test motion alert endpoint
    MOTION_RESPONSE=$(curl -s -m 5 "http://$SELECTED_ESP32/motion_alert" 2>/dev/null || echo "")
    if [[ -n "$MOTION_RESPONSE" ]]; then
        print_status "ESP32 motion detection endpoint responding"
        echo "   Response: $MOTION_RESPONSE"
    else
        print_warning "ESP32 motion detection endpoint not responding"
    fi
    
    echo ""
    return 0
}

# Update configuration files with new ESP32 IP
update_configuration() {
    local old_ip="$1"
    local new_ip="$2"
    
    print_info "Updating configuration files..."
    
    # Backup existing configuration
    if [[ -f "$CONFIG_FILE" ]]; then
        cp "$CONFIG_FILE" "${CONFIG_FILE}.backup.$(date +%Y%m%d_%H%M%S)"
        print_info "Created backup of config.json"
    fi
    
    if [[ -f "$BRIDGE_FILE" ]]; then
        cp "$BRIDGE_FILE" "${BRIDGE_FILE}.backup.$(date +%Y%m%d_%H%M%S)"
        print_info "Created backup of esp32_stream_bridge.py"
    fi
    
    # Update config.json
    if [[ -f "$CONFIG_FILE" ]]; then
        # Use jq if available for JSON manipulation
        if command -v jq &> /dev/null; then
            # Update using jq
            jq --arg new_ip "$new_ip" '
                .esp32.ip_address = $new_ip |
                .esp32.endpoints.stream = "http://\($new_ip):81/stream" |
                .esp32.endpoints.capture = "http://\($new_ip)/capture" |
                .esp32.endpoints.motion_alert = "http://\($new_ip)/motion_alert" |
                .esp32.endpoints.motion_response = "http://\($new_ip)/motion_response"
            ' "$CONFIG_FILE" > "${CONFIG_FILE}.tmp" && mv "${CONFIG_FILE}.tmp" "$CONFIG_FILE"
            
            print_status "Updated config.json with ESP32 IP: $new_ip"
        else
            # Fallback to sed
            sed -i "s/$old_ip/$new_ip/g" "$CONFIG_FILE" 2>/dev/null || true
            print_status "Updated config.json using sed"
        fi
    fi
    
    # Update ESP32 bridge file
    if [[ -f "$BRIDGE_FILE" ]]; then
        sed -i "s/'ip': '$old_ip'/'ip': '$new_ip'/g" "$BRIDGE_FILE" 2>/dev/null || true
        sed -i "s/\"ip\": \"$old_ip\"/\"ip\": \"$new_ip\"/g" "$BRIDGE_FILE" 2>/dev/null || true
        print_status "Updated esp32_stream_bridge.py"
    fi
    
    # Update network settings in config if WiFi SSID was provided
    if [[ -n "$NEW_SSID" && -f "$CONFIG_FILE" && command -v jq &> /dev/null ]]; then
        jq --arg ssid "$NEW_SSID" '.network_settings.wifi_ssid = $ssid' "$CONFIG_FILE" > "${CONFIG_FILE}.tmp" && mv "${CONFIG_FILE}.tmp" "$CONFIG_FILE"
        print_status "Updated WiFi SSID in configuration: $NEW_SSID"
    fi
}

# Main execution
main() {
    check_permissions
    get_network_info
    
    # Ask for WiFi credentials
    echo -e "${BLUE}📶 WiFi Configuration${NC}"
    read -p "Enter WiFi SSID (or press Enter to skip WiFi config): " NEW_SSID
    
    if [[ -n "$NEW_SSID" ]]; then
        read -s -p "Enter WiFi Password: " NEW_PASSWORD
        echo ""
        echo ""
        
        print_info "Connecting to WiFi network: $NEW_SSID"
        
        if configure_wifi "$NEW_SSID" "$NEW_PASSWORD"; then
            print_status "Successfully connected to $NEW_SSID"
            sleep 3  # Wait for network to fully establish
            
            # Get new network information
            echo ""
            print_info "Updated network information:"
            get_network_info
        else
            print_error "Failed to connect to WiFi network"
            read -p "Continue with current network connection? (y/N): " continue_anyway
            if [[ ! "$continue_anyway" =~ ^[Yy]$ ]]; then
                print_error "Network configuration cancelled"
                exit 1
            fi
        fi
    else
        print_info "Skipping WiFi configuration"
    fi
    
    echo ""
    
    # Check if we have network connectivity
    if [[ "$CURRENT_IP" == "Not connected" ]]; then
        get_network_info  # Refresh network info
        if [[ "$CURRENT_IP" == "Not connected" ]]; then
            print_error "No network connectivity. Please connect to a network first."
            exit 1
        fi
    fi
    
    # Scan for ESP32
    print_info "Scanning for ESP32 devices..."
    if scan_for_esp32; then
        # Get current ESP32 IP from config
        OLD_ESP32_IP="192.168.0.105"  # Default fallback
        if [[ -f "$CONFIG_FILE" && command -v jq &> /dev/null ]]; then
            OLD_ESP32_IP=$(jq -r '.esp32.ip_address // "192.168.0.105"' "$CONFIG_FILE" 2>/dev/null)
        fi
        
        # Update configuration if IP changed
        if [[ "$SELECTED_ESP32" != "$OLD_ESP32_IP" ]]; then
            print_info "ESP32 IP changed from $OLD_ESP32_IP to $SELECTED_ESP32"
            update_configuration "$OLD_ESP32_IP" "$SELECTED_ESP32"
            print_status "Configuration updated successfully!"
        else
            print_info "ESP32 IP unchanged ($SELECTED_ESP32), no configuration update needed"
        fi
        
        # Final verification
        echo ""
        print_info "Final verification:"
        echo "   ESP32 IP: $SELECTED_ESP32"
        echo "   Testing connection..."
        
        if curl -s -m 5 "http://$SELECTED_ESP32/" >/dev/null; then
            print_status "ESP32 web interface accessible"
        else
            print_warning "ESP32 web interface test failed"
        fi
        
        if curl -s -m 5 "http://$SELECTED_ESP32/capture" >/dev/null; then
            print_status "ESP32 camera capture accessible"
        else
            print_warning "ESP32 camera capture test failed"
        fi
        
    else
        print_error "ESP32 scanning failed"
        exit 1
    fi
    
    echo ""
    print_status "Network configuration completed!"
    echo ""
    print_info "Summary:"
    if [[ -n "$NEW_SSID" ]]; then
        echo "   WiFi SSID: $NEW_SSID"
    fi
    echo "   ESP32 IP: $SELECTED_ESP32"
    echo "   Configuration files updated"
    echo ""
    print_info "You can now start the ESP32 Security System:"
    echo "   cd $PROJECT_DIR/integration"
    echo "   python3 start_integrated_system.py"
}

# Run main function
main "$@"
