# ESP32 Security System - Windows Setup Guide

## Prerequisites

### 1. Install Python 3.8+
- Download from: https://www.python.org/downloads/windows/
- **IMPORTANT**: Check "Add Python to PATH" during installation
- Verify installation: Open Command Prompt and run `python --version`

### 2. Install Required Python Packages
Open Command Prompt as Administrator and run:
```cmd
pip install opencv-python requests numpy flask face-recognition pillow
```

### 3. Install Git (Optional)
- Download from: https://git-scm.com/download/win
- Or download the project as ZIP from GitHub

## Windows-Specific Files

The following files are created for Windows compatibility:

### 1. `find_esp32_windows.bat`
- Finds ESP32 device on your Windows network
- Usage: Double-click or run from Command Prompt

### 2. `update_esp32_ip_windows.bat`
- Updates ESP32 IP address in configuration files
- Usage: `update_esp32_ip_windows.bat 192.168.1.150`

### 3. `start_system_windows.bat`
- Starts the complete integrated system on Windows
- Automatically checks dependencies
- Usage: Double-click to run

## File Paths on Windows

Windows uses different path separators. The system automatically handles:

**Linux paths:**
- `/home/koogs/Documents/esp32-security-system/`

**Windows paths:**
- `C:\Users\YourName\Documents\esp32-security-system\`

## Windows Firewall

You may need to allow Python through Windows Firewall:
1. Go to Windows Security > Firewall & network protection
2. Click "Allow an app through firewall"
3. Add Python.exe to the exceptions
4. Allow both Private and Public networks

## Port Configuration

The system uses these ports:
- **5003**: Face Recognition Server (Flask)
- **ESP32**: Usually ports 80 and 81

Make sure these ports aren't blocked by:
- Windows Firewall
- Antivirus software
- Router firewall

## Running the System on Windows

### Method 1: Use Batch Scripts (Recommended)
1. Double-click `start_system_windows.bat`
2. The system will automatically start all components

### Method 2: Manual Command Prompt
```cmd
cd esp32-security-system\integration
python start_integrated_system.py
```

## Android Studio on Windows

If you want to modify the Android app:
1. Install Android Studio from: https://developer.android.com/studio
2. Open the `android-app` folder in Android Studio
3. Build the APK using: Build > Build Bundle(s) / APK(s) > Build APK(s)

## Common Windows Issues

### Issue 1: "Python is not recognized"
**Solution**: Reinstall Python and check "Add to PATH"

### Issue 2: "pip is not recognized" 
**Solution**: 
```cmd
python -m pip install [package-name]
```

### Issue 3: OpenCV installation fails
**Solution**: Try installing with conda:
```cmd
conda install opencv
```

### Issue 4: Permission denied errors
**Solution**: Run Command Prompt as Administrator

### Issue 5: Windows Defender blocks the script
**Solution**: 
1. Go to Windows Security > Virus & threat protection
2. Add an exclusion for the esp32-security-system folder

## Network Discovery on Windows

To find your ESP32 device:
```cmd
# Method 1: Use our script
find_esp32_windows.bat

# Method 2: Manual network scan
for /L %i in (100,1,200) do ping -n 1 192.168.1.%i

# Method 3: Check ARP table
arp -a
```

## Differences from Linux Version

| Feature | Linux | Windows | Notes |
|---------|-------|---------|--------|
| Scripts | `.sh` files | `.bat` files | Functionality identical |
| Package Manager | `apt` | `pip` | Python packages work the same |
| Paths | `/` separator | `\` separator | Python handles automatically |
| Commands | `bash` | `cmd` | Scripts translated accordingly |
| File permissions | `chmod +x` | Not needed | Windows executes `.bat` files |

## Performance Notes

- Windows may be slightly slower than Linux due to OS overhead
- Face recognition performance is identical
- Network communication works the same
- ESP32 communication is unchanged

## Testing on Windows

After setup, test each component:

1. **ESP32 Connection**: `ping 192.168.0.105`
2. **Face Recognition Server**: Visit `http://127.0.0.1:5003/health`
3. **Telegram**: Check if you receive test notifications
4. **Android App**: Install the APK and test connectivity

## Support

If you encounter Windows-specific issues:
1. Check Windows Event Viewer for errors
2. Ensure all Python dependencies are installed
3. Verify network connectivity to ESP32
4. Check Windows Firewall settings
