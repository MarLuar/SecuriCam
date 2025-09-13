# ESP32 Security System - Network Configuration Guide

This guide covers the automatic network configuration scripts that simplify WiFi setup and ESP32 device discovery.

## 🚀 Quick Start

### Linux/Ubuntu
```bash
sudo ./configure_network_linux.sh
```

### Windows
```cmd
configure_network_windows.bat
```

## 📋 What These Scripts Do

### 1. **WiFi Configuration**
- Prompts for WiFi SSID and password
- Automatically connects to the WiFi network
- Supports both NetworkManager (nmcli) and wpa_supplicant on Linux
- Uses Windows native WiFi profiles on Windows

### 2. **Network Discovery**
- Scans the current network for ESP32 devices
- Tests ESP32-CAM endpoints to confirm device type
- Automatically detects IP address changes
- Verifies camera and motion detection functionality

### 3. **Configuration Updates**
- Updates `integration/config.json` with new ESP32 IP address
- Updates `integration/esp32_stream_bridge.py` with new settings
- Creates automatic backups before making changes
- Updates WiFi SSID in configuration files

### 4. **System Verification**
- Tests ESP32 web interface accessibility
- Verifies camera capture functionality
- Checks motion detection endpoints
- Validates network connectivity

## 🔧 Detailed Usage

### Linux Script Features

#### **Prerequisites**
```bash
# Install required tools (if not already installed)
sudo apt update
sudo apt install curl jq iw wireless-tools net-tools

# For NetworkManager support
sudo apt install network-manager

# For wpa_supplicant support  
sudo apt install wpasupplicant dhcpcd5
```

#### **Running the Script**
```bash
# Make executable
chmod +x configure_network_linux.sh

# Run with WiFi configuration
sudo ./configure_network_linux.sh

# The script will:
# 1. Show current network information
# 2. Prompt for WiFi credentials (optional)
# 3. Connect to WiFi network
# 4. Scan network for ESP32 devices
# 5. Update configuration files
# 6. Verify connectivity
```

#### **WiFi Configuration Methods**
The Linux script tries multiple methods:

1. **NetworkManager (nmcli)** - Preferred method
   - Used on Ubuntu Desktop and most modern Linux distributions
   - Handles WPA2/WPA3 security automatically
   - Manages network profiles persistently

2. **wpa_supplicant + dhclient** - Fallback method
   - Used on minimal/server installations
   - Direct WiFi configuration without NetworkManager
   - Suitable for headless systems

#### **Network Scanning**
```bash
# The script scans IP range XXX.XXX.XXX.100-200
# Tests each IP for:
# - Web server on port 80
# - Stream server on port 81  
# - Camera capture endpoint
# - Motion detection endpoint
```

### Windows Script Features

#### **Prerequisites**
- **Windows 10/11** with PowerShell
- **Administrative privileges** for WiFi configuration
- **curl** (included in Windows 10 1803+)

#### **Running the Script**
```cmd
# Right-click -> "Run as Administrator" (recommended)
configure_network_windows.bat

# Or from Command Prompt as Administrator
cd C:\path\to\esp32-security-system
configure_network_windows.bat
```

#### **WiFi Configuration Method**
The Windows script uses:

1. **Windows WiFi Profiles**
   - Creates XML WiFi profile with WPA2-PSK security
   - Uses `netsh wlan` commands for configuration
   - Stores credentials securely in Windows

2. **Network Validation**
   - Tests internet connectivity after connection
   - Verifies network gateway accessibility
   - Confirms DHCP IP address assignment

## 📊 Script Flow Diagram

```
Start
  ↓
Display Current Network Info
  ↓
Prompt for WiFi Credentials ←─ (Optional)
  ↓                            ↓
Connect to WiFi → Test Connection
  ↓                            ↓
Scan Network for ESP32 Devices
  ↓
Present Found Devices → User Selection (if multiple)
  ↓
Test Selected ESP32 Device
  ↓
Update Configuration Files ← Create Backups
  ↓
Final Verification Tests
  ↓
Display Summary & Next Steps
```

## 🛠️ Configuration Files Modified

### 1. **integration/config.json**
```json
{
  "esp32": {
    "ip_address": "NEW_ESP32_IP",
    "endpoints": {
      "stream": "http://NEW_ESP32_IP:81/stream",
      "capture": "http://NEW_ESP32_IP/capture",
      "motion_alert": "http://NEW_ESP32_IP/motion_alert",
      "motion_response": "http://NEW_ESP32_IP/motion_response"
    }
  },
  "network_settings": {
    "wifi_ssid": "YOUR_WIFI_SSID"
  }
}
```

### 2. **integration/esp32_stream_bridge.py**
```python
ESP32_CONFIG = {
    'ip': 'NEW_ESP32_IP',
    'stream_port': 81,
    'api_port': 80,
}
```

## 🔍 Network Discovery Details

### ESP32 Detection Logic
1. **Ping Test**: Quick connectivity check
2. **HTTP Port 80**: Test web server response
3. **HTTP Port 81**: Test stream server response  
4. **Camera Test**: Verify `/capture` endpoint returns image data
5. **Motion Test**: Check `/motion_alert` endpoint responds with JSON

### ESP32-CAM Identification
```
Device Found → Web Server Test → Camera Test → Confirmed ESP32-CAM
     ↓              ↓               ↓
   Ping OK     HTTP 200 OK    Capture Returns
                                Image Data
```

## 🚨 Troubleshooting

### Common Issues

#### **WiFi Connection Fails**
```bash
# Linux
sudo systemctl restart NetworkManager
sudo systemctl status NetworkManager

# Check WiFi interface
iwconfig
ip link show

# Manual connection test
sudo nmcli device wifi connect "SSID" password "PASSWORD"
```

```cmd
REM Windows
netsh wlan show profiles
netsh wlan show profile name="SSID" key=clear
netsh wlan disconnect
netsh wlan connect name="SSID"
```

#### **ESP32 Not Found**
1. **Verify ESP32 is powered on**
2. **Check ESP32 WiFi connection** (LED indicators)
3. **Confirm same network** (check router admin panel)
4. **Manual IP test**:
   ```bash
   # Test specific IP manually
   curl http://192.168.1.150/
   curl http://192.168.1.150/capture
   ```

#### **Permission Issues (Linux)**
```bash
# Add user to netdev group
sudo usermod -a -G netdev $USER

# Allow NetworkManager control
sudo chmod +x configure_network_linux.sh
sudo ./configure_network_linux.sh
```

#### **PowerShell Execution Policy (Windows)**
```powershell
# Check current policy
Get-ExecutionPolicy

# Set policy to allow scripts (as Administrator)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope LocalMachine
```

### Network Diagnostic Commands

#### **Linux**
```bash
# Check network interfaces
ip addr show
iwconfig

# Check network connectivity
ping 8.8.8.8
dig google.com

# Check WiFi networks
sudo iw dev wlan0 scan | grep SSID

# Check routing
ip route show
```

#### **Windows** 
```cmd
# Check network configuration
ipconfig /all
netsh wlan show profiles

# Check network connectivity  
ping 8.8.8.8
nslookup google.com

# Check WiFi networks
netsh wlan show profiles
netsh wlan show profile name="ProfileName" key=clear

# Check routing
route print
```

## 🔄 Manual Configuration (Advanced)

If the automatic scripts fail, you can manually configure:

### 1. **Connect to WiFi Manually**
#### Linux
```bash
sudo nmcli device wifi connect "SSID" password "PASSWORD"
```

#### Windows
```cmd
netsh wlan connect name="SSID"
```

### 2. **Find ESP32 Manually**
```bash
# Scan network range
nmap -sn 192.168.1.0/24

# Test specific ESP32 endpoints
curl http://192.168.1.XXX/
curl http://192.168.1.XXX/capture
```

### 3. **Update Configuration Manually**
```bash
# Edit config files
nano integration/config.json
nano integration/esp32_stream_bridge.py

# Replace old IP with new IP
sed -i 's/OLD_IP/NEW_IP/g' integration/config.json
sed -i 's/OLD_IP/NEW_IP/g' integration/esp32_stream_bridge.py
```

## 📝 Example Usage Session

```
================================
ESP32 Security System
Network Configuration Tool
================================

📡 Current Network Information:
   Current IP: 192.168.1.100
   Gateway: 192.168.1.1
   Network: 192.168.1.0/24

📶 WiFi Configuration
Enter WiFi SSID (or press Enter to skip WiFi config): MyHomeWiFi
Enter WiFi Password: [hidden]

ℹ️  Connecting to WiFi network: MyHomeWiFi
✅ Successfully connected to MyHomeWiFi

ℹ️  Scanning network for ESP32 devices...
   Scanning network: 192.168.1.0/24

ℹ️  Scanning IP range 192.168.1.100-200 for ESP32 devices...
   Testing 192.168.1.150... ✅ ESP32-CAM found!

✅ Found 1 potential ESP32 device(s):
   1. 192.168.1.150

ℹ️  Automatically selected: 192.168.1.150

ℹ️  Testing ESP32 at 192.168.1.150...
✅ ESP32 camera capture test successful (15234 bytes)
✅ ESP32 motion detection endpoint responding
   Response: {"motion_alert":false,"timeout_expired":false,"timestamp":42156}

ℹ️  ESP32 IP changed from 192.168.0.105 to 192.168.1.150
ℹ️  Updating configuration files...
ℹ️  Created backup of config.json
ℹ️  Created backup of esp32_stream_bridge.py
✅ Updated config.json with ESP32 IP: 192.168.1.150
✅ Updated esp32_stream_bridge.py
✅ Updated WiFi SSID in configuration: MyHomeWiFi
✅ Configuration updated successfully!

ℹ️  Final verification:
   ESP32 IP: 192.168.1.150
   Testing connection...
✅ ESP32 web interface accessible
✅ ESP32 camera capture accessible

✅ Network configuration completed!

ℹ️  Summary:
   WiFi SSID: MyHomeWiFi
   ESP32 IP: 192.168.1.150
   Configuration files updated

ℹ️  You can now start the ESP32 Security System:
   cd /path/to/esp32-security-system/integration
   python3 start_integrated_system.py

Start the ESP32 Security System now? (y/N): y

🚀 Starting ESP32 Security System...
```

## 🎯 Benefits of Automated Configuration

### ✅ **Time Saving**
- No manual IP hunting or configuration file editing
- Automatic network discovery and testing
- One-command network setup

### ✅ **Error Prevention**
- Automatic backup creation before changes
- Validation of ESP32 connectivity before updating config
- Comprehensive endpoint testing

### ✅ **User Friendly**
- Clear progress indicators and status messages
- Automatic selection when only one ESP32 found
- Helpful error messages with troubleshooting tips

### ✅ **Cross-Platform**
- Native scripts for both Linux and Windows
- Platform-appropriate network management tools
- Consistent functionality across operating systems

---

## 🏁 Quick Command Reference

| Platform | Command | Purpose |
|----------|---------|---------|
| **Linux** | `sudo ./configure_network_linux.sh` | Full network configuration |
| **Windows** | `configure_network_windows.bat` | Full network configuration |
| **Manual ESP32 Find** | `nmap -sn 192.168.1.0/24` | Find devices on network |
| **Test ESP32** | `curl http://IP/capture` | Test camera functionality |
| **WiFi Connect Linux** | `sudo nmcli device wifi connect "SSID" password "PASS"` | Connect to WiFi |
| **WiFi Connect Windows** | `netsh wlan connect name="SSID"` | Connect to WiFi |

**🎉 Now you can easily reconfigure your ESP32 Security System for any network!**
