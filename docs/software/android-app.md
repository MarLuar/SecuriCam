# Android App Guide

This guide covers everything you need to know about the SecuriCam Android app - from installation to daily use. The app provides live video streaming, motion alerts, and remote configuration of your ESP32 security system.

## What the App Does

The SecuriCam Android app serves as your mobile control center:

- **Live Video Stream:** Watch real-time camera feed from your ESP32-CAM
- **Motion Alerts:** Receive instant notifications when motion is detected  
- **Decision Interface:** Identify if detected persons are known or unknown
- **Remote Configuration:** Change WiFi settings and phone numbers wirelessly
- **System Status:** Monitor system health and connectivity

## Requirements

### Android Device Requirements:
- **Android Version:** 5.0 (API level 21) or higher
- **RAM:** 2GB minimum (3GB+ recommended for smooth video)
- **Storage:** 50MB free space for app installation
- **Network:** WiFi connection (same network as ESP32)
- **Permissions:** Camera, Storage, Notifications (granted during setup)

### Network Requirements:
- **WiFi Network:** Both phone and ESP32 must be on same network
- **Internet:** Not required for basic operation (needed only for SMS)
- **Ports:** ESP32 typically uses port 80 for web interface

## Installation Methods

### Method 1: Install APK File (Recommended)

If you have the pre-built APK file:

1. **Enable Unknown Sources:**
   - Go to Android Settings → Security
   - Enable "Unknown sources" or "Install unknown apps"
   - Allow installation from file manager or browser

2. **Install APK:**
   - Copy APK file to your phone (email, USB, cloud storage)
   - Open file manager and find the APK
   - Tap the APK file and select "Install"
   - Grant requested permissions

3. **Launch App:**
   - Find "SecuriCam" in your app drawer
   - Tap to launch

### Method 2: Build from Source Code

If you want to build the app yourself:

**Prerequisites:**
- Android Studio installed on computer
- Android SDK tools configured  
- USB cable to connect phone to computer

**Build Steps:**
1. **Open Project:**
   - Launch Android Studio
   - Open the `android-app` folder from the project
   - Wait for Gradle sync to complete

2. **Configure Build:**
   - Select your Android device or emulator
   - Choose "Build" → "Make Project"
   - Wait for build to complete (may take 5-10 minutes first time)

3. **Install on Device:**
   - Connect Android device via USB
   - Enable "Developer Options" and "USB Debugging"
   - Click "Run" button in Android Studio
   - App will install and launch automatically

## Initial Setup

### First Launch Configuration

When you first open the app, you'll see a setup screen:

1. **ESP32-CAM IP Address:**
   - Check your ESP32 Serial Monitor for IP address
   - Enter IP (example: 192.168.1.105)
   - **Don't include http://** - just the numbers

2. **Test Connection:**
   - Tap "Test Connection" button
   - Should show "Connected successfully"
   - If failed, check troubleshooting section

3. **Grant Permissions:**
   - Allow notifications for motion alerts
   - Allow storage access for saving settings
   - Allow network access for communication

### Finding Your ESP32 IP Address

The app needs to know where to find your ESP32. Here's how to get the IP address:

1. **Check Serial Monitor:**
   - Open Arduino IDE Serial Monitor
   - ESP32 shows IP when connecting to WiFi
   - Look for message like "WiFi connected! IP: 192.168.1.105"

2. **Check Router Admin Page:**
   - Login to your router (usually 192.168.1.1)
   - Look for "Connected Devices" or "DHCP Clients"
   - Find device named "ESP32" or with ESP32's MAC address

3. **Use Network Scanner App:**
   - Install "Fing" or similar network scanner
   - Scan your WiFi network
   - Look for device on port 80 with web service

## Using the App

### Main Interface Overview

```
┌─────────────────────────┐
│     SecuriCam App       │
├─────────────────────────┤
│                         │
│    [Live Video Feed]    │
│                         │
│                         │
│                         │
├─────────────────────────┤
│ ● Connected    📶 WiFi  │
│ 🎥 Streaming   📱 4G    │
├─────────────────────────┤
│ [Settings] [History]    │
└─────────────────────────┘
```

### Live Video Stream

**Accessing the Stream:**
1. Ensure ESP32 and phone on same WiFi network
2. Open SecuriCam app
3. Video should start automatically
4. Tap screen to refresh if needed

**Video Controls:**
- **Tap to refresh:** Update video feed
- **Pinch to zoom:** Zoom in/out on video
- **Double-tap:** Toggle fullscreen mode

**Stream Quality:**
- Quality depends on ESP32 settings and network speed
- Higher resolution = more bandwidth needed
- Adjust ESP32 camera settings if stream is slow

### Motion Detection Alerts

When motion is detected, you'll receive a notification and see a decision dialog:

```
┌─────────────────────────┐
│    Motion Detected!     │
├─────────────────────────┤
│ Do you recognize this   │
│ person?                 │
│                         │
│  [YES, I KNOW THEM]     │
│                         │
│  [NO, STRANGER!]        │
│                         │
│  [View Live Stream]     │
└─────────────────────────┘
```

**Response Options:**

**"YES, I KNOW THEM":**
- Stops alarm/buzzer
- Logs as "known person" event
- No SMS alert sent
- System returns to normal monitoring

**"NO, STRANGER!":**
- Activates buzzer/alarm on ESP32
- Sends SMS to configured numbers
- Logs as "intruder" event
- May send additional alerts based on settings

**"View Live Stream":**
- Opens live video to see current situation
- Allows you to make informed decision
- Decision dialog remains available

### System Status Indicators

The app shows various status indicators:

**Connection Status:**
- **🟢 Connected:** App successfully connected to ESP32
- **🟡 Connecting:** Attempting to establish connection  
- **🔴 Disconnected:** No connection to ESP32

**System Status:**
- **📹 Streaming:** Video feed active
- **🚶 Motion Active:** PIR sensor triggered
- **📱 SMS Ready:** SIM800L connected to network
- **💾 Recording:** Saving photos to SD card

## App Settings

Access settings by tapping the settings icon (gear symbol):

### Connection Settings

**ESP32 IP Address:**
- Current IP address of your ESP32-CAM
- Change if ESP32 gets new IP from router
- Format: XXX.XXX.XXX.XXX (no http://)

**Port Number:**
- Usually 80 (default web server port)
- Change only if modified in ESP32 code
- Range: 1-65535

**Connection Timeout:**
- How long to wait for ESP32 response
- Default: 10 seconds
- Increase if network is slow

### Notification Settings

**Motion Alerts:**
- Enable/disable push notifications
- Sound and vibration options
- Priority level (normal/high/urgent)

**Alert Sound:**
- Choose notification sound
- Custom sound options
- Volume control

**Do Not Disturb:**
- Set quiet hours (no notifications)
- Weekend/weekday schedules
- Emergency override options

### Video Settings

**Auto-Start Stream:**
- Start video when app opens
- Save battery if disabled
- Useful for slow networks

**Video Quality:**
- Low/Medium/High options
- Affects bandwidth usage
- Higher quality needs more data

**Fullscreen Mode:**
- Default video display size
- Auto-rotate options
- Control visibility settings

## Remote Configuration

The app can change ESP32 settings without reprogramming:

### WiFi Configuration

**Changing WiFi Network:**
1. Go to Settings → WiFi Config
2. Enter new network name (SSID)
3. Enter new password
4. Tap "Update ESP32"
5. ESP32 will restart and connect to new network
6. Update app with new IP address

### Phone Number Settings

**SMS Alert Numbers:**
1. Go to Settings → SMS Config  
2. **Owner Number:** Your phone number
3. **Emergency Number:** Police, security, family
4. Include country code (e.g., +1234567890)
5. Test numbers before relying on them

### Motion Sensor Settings

**PIR Sensitivity:**
- Adjust motion detection sensitivity
- Higher = detects smaller movements
- Lower = only larger movements trigger

**Detection Cooldown:**
- Time between motion triggers
- Prevents spam notifications
- Range: 10 seconds to 10 minutes

## History and Logs

### Motion Event History

The app keeps track of recent motion events:

**Event Information:**
- Date and time of detection
- User decision (known/unknown)
- System response (alarm, SMS)
- Photos saved count

**Viewing History:**
1. Tap "History" button
2. Scroll through recent events
3. Tap event for details
4. View associated photos (if accessible)

### System Logs

**Connection Log:**
- WiFi connection events
- App connection attempts
- Error messages and resolutions

**Performance Data:**
- Video stream quality metrics
- Response times
- Battery usage statistics

## Notifications Management

### Notification Types

**Motion Alerts:**
- High priority notifications
- Show even in Do Not Disturb mode
- Require user response

**System Status:**
- Low priority notifications
- Connection lost/restored
- System errors or warnings

**Configuration Changes:**
- Confirmation of settings updates
- WiFi network changes
- Phone number modifications

### Managing Notifications

**Android Notification Settings:**
1. Long-press on SecuriCam notification
2. Tap "Settings" or info icon
3. Configure importance, sound, vibration
4. Set override Do Not Disturb if needed

**In-App Settings:**
- Control which events trigger notifications
- Set quiet hours and schedules
- Configure emergency overrides

## Battery Optimization

### Reducing Battery Usage

**Video Streaming:**
- Disable auto-start if not needed
- Use lower video quality
- Close app when not monitoring

**Background Activity:**
- Allow app to run in background for alerts
- Exempt from battery optimization
- Keep WebSocket connection alive

**Android Battery Settings:**
1. Settings → Battery → App Battery Usage
2. Find SecuriCam app
3. Select "Don't optimize" or "Unrestricted"

## Network Troubleshooting

### Common Network Issues

**App Can't Find ESP32:**
1. Verify both on same WiFi network
2. Check ESP32 IP address hasn't changed
3. Disable VPN on phone if active
4. Try restarting WiFi on both devices

**Slow Video Stream:**
1. Move closer to WiFi router
2. Reduce video quality in settings
3. Close other apps using bandwidth
4. Check router bandwidth and traffic

**Intermittent Connection:**
1. Check WiFi signal strength
2. Look for interference from other devices
3. Consider upgrading router if old
4. Use 5GHz WiFi if available (phone only)

## Privacy and Security

### Data Protection

**Local Operation:**
- All communication stays on local WiFi
- No cloud services required
- Video stream not sent to internet

**Stored Information:**
- Settings stored locally on phone
- Event history kept locally
- No personal data uploaded

### Security Best Practices

**Network Security:**
- Use WPA2/WPA3 WiFi encryption
- Don't use guest networks for ESP32
- Keep router firmware updated
- Change default router passwords

**App Security:**
- Keep app updated
- Grant only necessary permissions
- Use secure WiFi networks only
- Don't share ESP32 IP publicly

## Updates and Maintenance

### Updating the App

**Manual Updates:**
- Install new APK when available
- Check project releases for updates
- Backup settings before updating

**Automatic Updates:**
- Not available (sideloaded app)
- Enable notifications for new versions
- Follow project documentation

### Compatibility

**Android Version Support:**
- Minimum: Android 5.0 (API 21)
- Recommended: Android 8.0+
- Testing on newer versions ongoing

**Device Compatibility:**
- Most Android phones and tablets
- Some Android TV devices
- Performance varies with hardware

## Troubleshooting

### Common App Issues

**App Crashes on Start:**
1. Clear app data and cache
2. Restart phone
3. Reinstall app
4. Check available storage space

**Video Won't Load:**
1. Verify ESP32 IP address
2. Test with phone browser first
3. Check WiFi connection
4. Restart app

**No Motion Alerts:**
1. Check notification permissions
2. Ensure app running in background
3. Verify ESP32 motion detection working
4. Test WebSocket connection

**Can't Change ESP32 Settings:**
1. Ensure ESP32 firmware supports remote config
2. Check network connection
3. Verify correct IP address
4. Try restarting ESP32

### Getting Help

**Before Asking for Help:**
1. Check troubleshooting guides
2. Test basic connectivity with browser
3. Document error messages
4. Note your Android version and device model

**Information to Provide:**
- Android device model and version
- App version (if known)
- ESP32 firmware version
- Exact error messages
- Network configuration details

The Android app is the primary interface for your SecuriCam system. Take time to familiarize yourself with its features and settings to get the most out of your security system!

---
*Android App Guide Version: 1.0*  
*Part of SecuriCam ESP32 Security System Documentation*  
*For technical issues, see Common Issues Guide and Network Debug Guide*
