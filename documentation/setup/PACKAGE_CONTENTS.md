# ESP32 Security System - Windows Package Contents

## 📦 Package Information
- **File:** `esp32-security-system-windows.zip`
- **Size:** 36 MB
- **Platform:** Windows 10/11
- **Python Version:** 3.8+

## 🎯 Quick Installation

### Step 1: Extract and Install
```cmd
# Extract the zip file to your Documents folder
# Right-click INSTALL_WINDOWS.bat → "Run as Administrator"
```

### Step 2: Start System
```cmd
# Double-click: start_system_windows.bat
# OR use the desktop shortcut created during installation
```

### Step 3: Install Android App
```cmd
# Install: SecuriCam-Fixed-Debug.apk on your Android device
```

## 📁 Package Contents

### 🚀 Main Executables
| File | Purpose |
|------|---------|
| **`INSTALL_WINDOWS.bat`** | One-click installer for Windows |
| **`start_system_windows.bat`** | Main system launcher |
| **`find_esp32_windows.bat`** | ESP32 network scanner |
| **`update_esp32_ip_windows.bat`** | IP configuration updater |

### 📖 Documentation
| File | Description |
|------|-------------|
| **`README_WINDOWS.md`** | Complete Windows setup guide |
| **`WINDOWS_COMMANDS.md`** | Terminal commands reference |
| **`WINDOWS_SETUP.md`** | Detailed setup instructions |
| **`PACKAGE_CONTENTS.md`** | This file |

### 📱 Applications
| File | Description |
|------|-------------|
| **`SecuriCam-Fixed-Debug.apk`** | Ready-to-install Android app (6.1 MB) |
| **`SecuriCam-FaceRecognition-v2.0.apk`** | Alternative Android app version |
| **`SecuriCam-release.apk`** | Production release version |

### ⚙️ System Files
| Directory | Contents |
|-----------|----------|
| **`integration/`** | Face recognition server & ESP32 bridge |
| **`android-app/`** | Android app source code |
| **`firmware/`** | ESP32-CAM firmware code |
| **`docs/`** | Additional documentation |

### 🔧 Configuration Files
| File | Purpose |
|------|---------|
| **`requirements_windows.txt`** | Python dependencies |
| **`integration/config.json`** | System configuration |
| **`integration/esp32_stream_bridge.py`** | ESP32 communication bridge |

## 🎮 Operation Commands

### Daily Use
```cmd
start_system_windows.bat           # Start the security system
find_esp32_windows.bat            # Find ESP32 on network
update_esp32_ip_windows.bat [IP]  # Update ESP32 IP address
```

### Testing
```cmd
ping 192.168.0.105                          # Test ESP32 connection
curl http://127.0.0.1:5003/health          # Test face recognition server
curl -o test.jpg http://192.168.0.105/capture  # Test camera capture
```

### Monitoring
```cmd
type integration\integrated_system.log      # View system logs
tasklist | findstr python                  # Check Python processes
netstat -ano | findstr :5003              # Check server port
```

## 🔄 System Architecture

```
Windows PC                    ESP32-CAM                 Android App
├── Face Recognition         ├── Camera                ├── Live View
├── ESP32 Bridge            ├── Motion Sensor         ├── Manual ID
├── Telegram Bot            ├── Flash LED             ├── Settings
└── Configuration           └── WiFi Module           └── Alerts
```

## ⚡ Features Included

### ✅ Core Features
- **Automatic face recognition** with 90%+ accuracy
- **Real-time motion detection** via PIR sensor
- **Telegram notifications** for security events
- **Android app integration** for remote control
- **Windows-optimized scripts** for easy operation

### ✅ Windows-Specific Features
- **One-click installer** with dependency checking
- **Desktop shortcuts** for quick access
- **Batch scripts** for all operations
- **PowerShell integration** for advanced features
- **Windows Firewall** compatibility

### ✅ Network Features
- **Auto-discovery** of ESP32 devices
- **IP configuration** management
- **Network diagnostics** tools
- **Multi-network support** with easy reconfiguration

## 🛡️ Security Features

### Face Recognition
- **Local processing** - no cloud dependencies
- **Encrypted communications** between components
- **API key authentication** for all endpoints
- **Configurable confidence thresholds**

### Access Control
- **Known person detection** → Silent monitoring + notification
- **Unknown person detection** → Immediate alert + optional alarm
- **Motion without faces** → Environmental motion ignored
- **System health monitoring** → Automatic error reporting

## 📊 System Requirements

### Minimum Requirements
- **OS:** Windows 10 (64-bit)
- **RAM:** 4 GB
- **Storage:** 2 GB free space
- **Network:** WiFi or Ethernet
- **Python:** 3.8+ (auto-installed by installer)

### Recommended Requirements
- **OS:** Windows 11 (64-bit)
- **RAM:** 8 GB
- **Storage:** 5 GB free space
- **CPU:** Intel i5 or equivalent
- **Network:** Wired connection for PC, WiFi for ESP32

## 🔧 Installation Process

### Automatic Installation (Recommended)
1. Extract `esp32-security-system-windows.zip`
2. Right-click `INSTALL_WINDOWS.bat` → "Run as Administrator"
3. Follow the prompts (installer handles everything)
4. Use desktop shortcuts or run `start_system_windows.bat`

### Manual Installation (Advanced Users)
```cmd
# Navigate to extracted folder
cd esp32-security-system

# Install Python dependencies
pip install -r requirements_windows.txt

# Find ESP32 device
find_esp32_windows.bat

# Start system
start_system_windows.bat
```

## 🚨 Troubleshooting Quick Fixes

### Python Issues
```cmd
# Check Python installation
python --version

# Reinstall dependencies
pip install --upgrade -r requirements_windows.txt
```

### ESP32 Issues
```cmd
# Find ESP32 on network
find_esp32_windows.bat

# Test ESP32 connection
ping [ESP32_IP]
```

### Server Issues
```cmd
# Check if port is in use
netstat -ano | findstr :5003

# Kill conflicting process
taskkill /F /PID [process_id]
```

## 📞 Support Resources

### Documentation
- **README_WINDOWS.md** - Complete setup guide
- **WINDOWS_COMMANDS.md** - All terminal commands
- **WINDOWS_SETUP.md** - Troubleshooting guide

### Log Files
- **`integration\integrated_system.log`** - Main system log
- **`integration\esp32_bridge.log`** - ESP32 communication log

### Online Resources
- Check system health: `http://127.0.0.1:5003/health`
- ESP32 web interface: `http://[ESP32_IP]/`

## 🎉 Success Indicators

### ✅ Installation Successful When:
- Python dependencies installed without errors
- ESP32 device found on network
- Desktop shortcuts created (if selected)
- No firewall blocking messages

### ✅ System Running Successfully When:
- Face recognition server responds to health checks
- ESP32 bridge connects to device
- Telegram test notification received
- Android app can connect to server

### ✅ Face Recognition Working When:
- Motion detected by ESP32
- Frame captured and processed
- Known/unknown person identified correctly
- Appropriate notifications sent

---

## 🏁 Ready to Start?

**🚀 Run:** `INSTALL_WINDOWS.bat` (as Administrator)  
**📱 Install:** `SecuriCam-Fixed-Debug.apk` on Android  
**🎮 Launch:** `start_system_windows.bat`  

**🎯 Your security system will be operational in under 5 minutes!**
