# SecuriCam APK Installation Guide

## APK Files Available

Two APK versions have been created for your SecuriCam Android app:

### 1. Debug Version (Recommended for Testing)
- **File:** `SecuriCam-debug.apk`
- **Size:** ~5.9 MB
- **Features:** 
  - Includes debugging information
  - Easier to troubleshoot issues
  - Automatically signed for development

### 2. Release Version
- **File:** `SecuriCam-release.apk` 
- **Size:** ~5.8 MB
- **Features:**
  - Optimized for performance
  - Smaller size
  - **Note:** Unsigned - may require manual signing for some devices

## Installation Instructions

### Method 1: Direct Installation (Easiest)

1. **Transfer APK to Android Device:**
   - Copy `SecuriCam-debug.apk` to your Android phone
   - Use USB cable, email, cloud storage, or file sharing app

2. **Enable Unknown Sources:**
   - Go to Android Settings → Security & Privacy
   - Enable "Install unknown apps" or "Unknown sources"
   - If prompted, allow installation from the specific app (File Manager, Chrome, etc.)

3. **Install the APK:**
   - Open File Manager on your Android device
   - Navigate to where you saved the APK file
   - Tap on `SecuriCam-debug.apk`
   - Follow the installation prompts
   - Tap "Install" when prompted

4. **Grant Permissions:**
   - After installation, open the SecuriCam app
   - Grant requested permissions:
     - Internet access (required)
     - Network state access (required)
     - Camera access (optional, for future features)
     - Storage access (optional, for saving settings)

### Method 2: ADB Installation (Advanced Users)

If you have ADB (Android Debug Bridge) set up:

```bash
adb install SecuriCam-debug.apk
```

## First Time Setup

1. **Launch the App:**
   - Find "SecuriCam" in your app drawer
   - Tap to open

2. **Configure ESP32-CAM Connection:**
   - Enter your ESP32-CAM's IP address
   - Example: `192.168.1.105` (without http://)
   - Tap "Test Connection" to verify

3. **Configure Settings:**
   - Set up SMS phone numbers for alerts
   - Adjust motion detection sensitivity
   - Configure notification preferences

## App Features

- **Live Video Stream:** View real-time camera feed from ESP32-CAM
- **Motion Alerts:** Receive notifications when motion is detected
- **Decision Interface:** Identify known vs unknown persons
- **Remote Configuration:** Change ESP32 settings from the app
- **Alert History:** View previous motion detection events

## System Requirements

- **Android Version:** 5.0 (API level 21) or higher
- **RAM:** 2GB minimum (3GB+ recommended)
- **Storage:** 50MB free space
- **Network:** WiFi connection (same network as ESP32-CAM)

## Troubleshooting

### Installation Issues

**"App not installed" error:**
- Ensure "Unknown sources" is enabled
- Check available storage space (need 50MB+)
- Try the debug version instead of release version

**"Parse error" during installation:**
- APK file may be corrupted - re-download
- Android version may be too old (need Android 5.0+)

### Connection Issues

**Can't connect to ESP32-CAM:**
- Verify both phone and ESP32 on same WiFi network
- Check ESP32 IP address in serial monitor
- Try accessing ESP32 IP in phone browser first
- Ensure ESP32 is powered on and running

**Video stream not loading:**
- Check network signal strength
- Restart both ESP32 and phone WiFi
- Try reducing video quality in ESP32 settings

### Notification Issues

**Not receiving motion alerts:**
- Check notification permissions for SecuriCam app
- Disable battery optimization for SecuriCam
- Keep app running in background

## Security Notes

- **Local Network Only:** App communicates only on local WiFi
- **No Cloud Connection:** All data stays on your local network
- **SMS Alerts:** Only SMS messages are sent externally
- **Open Source:** Source code available for security review

## App Version Information

- **Version:** 1.0
- **Package:** com.security.esp32cam
- **Target SDK:** Android 13 (API 33)
- **Minimum SDK:** Android 5.0 (API 21)

## Getting Help

If you encounter issues:

1. **Check ESP32-CAM first:** Ensure hardware is working
2. **Test network connection:** Use browser to access ESP32 IP
3. **Check app permissions:** Verify all required permissions granted
4. **Restart devices:** Power cycle both ESP32 and Android phone

## Technical Details

**Dependencies Included:**
- Android Support Libraries (AppCompat, Material Design)
- OkHttp for REST API calls
- Java WebSocket client for real-time communication
- Built-in Android JSON parsing

**Supported Features:**
- HTTP communication with ESP32
- WebSocket real-time alerts
- Background notification service
- Settings persistence
- Network connectivity detection

## Updates

To update the app:
1. Download the new APK version
2. Install over the existing version (settings will be preserved)
3. Grant any new permissions if prompted

---

**Enjoy your SecuriCam security system!**

For hardware setup and ESP32 configuration, see the complete documentation in the `docs/` directory.
