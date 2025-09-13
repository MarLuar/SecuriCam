# ESP32 Security System - Windows Terminal Commands

## Quick Start Commands

### 1. Initial Setup (Run Once)
```cmd
# Navigate to the project directory
cd C:\Users\YourName\Documents\esp32-security-system

# Install Python dependencies
pip install -r requirements_windows.txt

# Find your ESP32 device on the network
find_esp32_windows.bat
```

### 2. Daily Operation Commands

#### Start the System
```cmd
# Method 1: Use the batch script (Recommended)
start_system_windows.bat

# Method 2: Manual start
cd integration
echo y | python start_integrated_system.py
```

#### Stop the System
```cmd
# Press Ctrl+C in the terminal window where the system is running
# Or close the Command Prompt window
```

## Network Configuration Commands

### Find ESP32 on New Network
```cmd
# Run the network scanner
find_esp32_windows.bat

# Manual network scan (replace 192.168.1 with your network)
for /L %i in (100,1,200) do @ping -n 1 -w 1000 192.168.1.%i | findstr "Reply"

# Check ARP table for active devices
arp -a | findstr "192.168"
```

### Update ESP32 IP Address
```cmd
# Update configuration files with new IP
update_esp32_ip_windows.bat 192.168.1.150

# Verify the update worked
findstr "ip_address" integration\config.json
```

## Testing Commands

### Test ESP32 Connection
```cmd
# Ping the ESP32
ping 192.168.0.105

# Test web server response
curl http://192.168.0.105/

# Test capture endpoint
curl -o test_image.jpg http://192.168.0.105/capture
```

### Test Face Recognition Server
```cmd
# Test server health (run this after starting the system)
curl http://127.0.0.1:5003/health

# Test with API key
curl -H "X-API-Key: test-laptop-key-123" http://127.0.0.1:5003/health
```

### Test Image Upload
```cmd
# Upload an image for recognition (after system is running)
curl -X POST -H "X-API-Key: test-laptop-key-123" -F "image=@test_image.jpg" http://127.0.0.1:5003/upload
```

## System Monitoring Commands

### Check Running Processes
```cmd
# Find Python processes
tasklist | findstr python

# Find processes using port 5003
netstat -ano | findstr :5003

# Check if face recognition server is running
curl -s http://127.0.0.1:5003/health
```

### View Log Files
```cmd
# View integration logs
type integration\integrated_system.log

# View ESP32 bridge logs  
type integration\esp32_bridge.log

# View recent log entries (last 20 lines)
powershell "Get-Content integration\integrated_system.log -Tail 20"
```

## Troubleshooting Commands

### Python Environment
```cmd
# Check Python version
python --version

# Check installed packages
pip list

# Install missing packages
pip install opencv-python requests numpy flask

# Check Python path
where python
```

### Network Diagnostics
```cmd
# Check your IP address
ipconfig

# Check network connectivity
ping 8.8.8.8

# Check if ESP32 ports are accessible
telnet 192.168.0.105 80
telnet 192.168.0.105 81
```

### Port Diagnostics
```cmd
# Check what's using port 5003
netstat -ano | findstr :5003

# Kill process using specific port (replace PID with actual number)
taskkill /PID 1234 /F

# Check firewall status
netsh advfirewall show allprofiles
```

### System Cleanup
```cmd
# Stop all Python processes
taskkill /F /IM python.exe

# Clean temporary files
del /Q integration\*.log
del /Q *.jpg
```

## Android App Commands

### Install APK (if ADB is installed)
```cmd
# Install debug APK
adb install -r SecuriCam-Fixed-Debug.apk

# Check connected devices
adb devices

# View app logs
adb logcat | findstr "ESP32\|SecuriCam"
```

## Development Commands

### Modify Configuration
```cmd
# Edit main config file
notepad integration\config.json

# Edit ESP32 bridge settings
notepad integration\esp32_stream_bridge.py

# Backup configuration
copy integration\config.json integration\config.json.backup
```

### Build Android App (if Android SDK installed)
```cmd
cd android-app
gradlew assembleDebug
copy build\outputs\apk\debug\*.apk ..\
```

### Git Operations (if using version control)
```cmd
# Clone repository
git clone https://github.com/your-repo/esp32-security-system.git

# Check status
git status

# Commit changes
git add .
git commit -m "Updated configuration"
```

## Scheduled Operations (Task Scheduler)

### Create Startup Task
```cmd
# Open Task Scheduler
taskschd.msc

# Or create via command line
schtasks /create /tn "ESP32Security" /tr "C:\path\to\start_system_windows.bat" /sc onstart
```

## Performance Monitoring

### Check System Resources
```cmd
# Check CPU and memory usage
taskmgr

# Check disk usage
dir /-c

# Monitor network usage
netstat -e
```

### Profile Python Performance
```cmd
# Run with profiling (if needed)
python -m cProfile integration\start_integrated_system.py
```

## Emergency Commands

### Force Stop Everything
```cmd
# Kill all Python processes
taskkill /F /IM python.exe

# Kill by specific port
for /f "tokens=5" %a in ('netstat -aon ^| findstr :5003') do taskkill /f /pid %a

# Restart network adapter (as administrator)
netsh wlan disconnect
netsh wlan connect name="your-wifi-name"
```

### Reset Configuration
```cmd
# Restore backup config
copy integration\config.json.backup integration\config.json

# Reset to default IP
update_esp32_ip_windows.bat 192.168.0.105
```

## Useful PowerShell Commands

### Advanced Network Scanning
```powershell
# Scan network range
1..254 | ForEach-Object {
    $ip = "192.168.1.$_"
    if (Test-Connection -ComputerName $ip -Count 1 -Quiet) {
        Write-Host "$ip is alive"
    }
}

# Check web servers in network
1..254 | ForEach-Object {
    $ip = "192.168.1.$_"
    try {
        $response = Invoke-WebRequest -Uri "http://$ip" -TimeoutSec 2 -ErrorAction Stop
        Write-Host "$ip has web server"
    } catch {}
}
```

### JSON Configuration Editing
```powershell
# Read and modify JSON config
$config = Get-Content "integration\config.json" | ConvertFrom-Json
$config.esp32.ip_address = "192.168.1.150"
$config | ConvertTo-Json -Depth 10 | Set-Content "integration\config.json"
```

## Batch Script Variables

### Common Environment Variables
```cmd
# Set custom variables for your environment
set ESP32_IP=192.168.1.150
set FACE_SERVER_URL=http://127.0.0.1:5003
set PROJECT_DIR=C:\Users\%USERNAME%\Documents\esp32-security-system

# Use variables in commands
ping %ESP32_IP%
curl %FACE_SERVER_URL%/health
cd %PROJECT_DIR%
```

---

## 🚀 Quick Reference Card

**Start System:**
```cmd
start_system_windows.bat
```

**Find ESP32:**
```cmd
find_esp32_windows.bat
```

**Update IP:**
```cmd
update_esp32_ip_windows.bat [NEW_IP]
```

**Test Connection:**
```cmd
ping [ESP32_IP]
curl http://[ESP32_IP]/
curl http://127.0.0.1:5003/health
```

**Stop System:**
```cmd
Ctrl+C (in the running terminal)
```

---
*For support, check WINDOWS_SETUP.md or the log files in the integration folder.*
