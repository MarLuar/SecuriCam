# ESP32 Security System - Network Quick Start

## 🚀 One-Command Network Setup

### Linux/Ubuntu
```bash
sudo ./configure_network_linux.sh
```

### Windows  
```cmd
configure_network_windows.bat
```

## 📝 What You Need

1. **WiFi Network Name (SSID)** - e.g., "MyHomeWiFi"
2. **WiFi Password** - Your network password
3. **ESP32-CAM Device** - Powered on and ready to connect

## 🎯 What the Script Does

1. **Connects to your WiFi network** using the credentials you provide
2. **Scans the network** automatically to find your ESP32 device
3. **Updates all configuration files** with the new network settings  
4. **Tests everything** to make sure it works
5. **Starts the security system** (if you want)

## ⚡ Example Session

```
WiFi SSID: MyHomeWiFi
WiFi Password: [your password]

✅ Connected to MyHomeWiFi
✅ Found ESP32 at 192.168.1.150  
✅ Updated configuration files
✅ System ready to start!
```

## 🔧 If Something Goes Wrong

### ESP32 Not Found?
- Make sure ESP32 is powered on
- Check that ESP32 connected to your WiFi (LED should be stable)
- Verify you're on the same network

### WiFi Won't Connect?
- Double-check the password
- Make sure the network name is exactly right
- Try running as Administrator (Windows) or with sudo (Linux)

### Still Having Issues?
- See `NETWORK_CONFIGURATION.md` for detailed troubleshooting
- Check `WINDOWS_COMMANDS.md` for manual commands

## 🎉 That's It!

After running the script, your ESP32 Security System will be configured for your network. Just run `start_system_windows.bat` (Windows) or the startup script (Linux) to begin monitoring!

---

**💡 Pro Tip:** Save this script - you can run it anytime you change networks!
