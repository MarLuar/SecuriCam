# ESP32-CAM Security System Setup Guide

## Materials Required

### Hardware Components
- **ESP32-CAM** (AI-Thinker with built-in SD card slot)
- **PIR Motion Sensor** (HC-SR501)
- **SIM800L GSM Module** for SMS alerts
- **Active Buzzer** (5V or 3.3V compatible)
- **MicroSD Card** (FAT32 formatted, ≥8GB)
- **Power Supplies:**
  - ESP32-CAM: 5V 2A power supply
  - SIM800L: 4V 2A power supply (important: needs stable power)
- **Breadboard and jumper wires**
- **SIM card** with SMS plan for GSM module

### Software Requirements
- **Arduino IDE** (v1.8.19 or newer)
- **Android Studio** (for building the app)
- **Android device** (API level 21+)

---

## Hardware Wiring Diagram

```
ESP32-CAM Connections:
┌─────────────────┐
│     ESP32-CAM   │
│                 │
│ GPIO 13 ────────┼──── PIR Sensor OUT
│ GPIO 14 ────────┼──── Buzzer (+)
│ GPIO 16 ────────┼──── SIM800L RX
│ GPIO 17 ────────┼──── SIM800L TX
│                 │
│ 5V ─────────────┼──── PIR VCC, Buzzer (-)
│ GND ────────────┼──── PIR GND, Buzzer (-), SIM800L GND
│                 │
│ SD Card Slot    │ (Built-in)
└─────────────────┘

PIR Sensor (HC-SR501):
┌─────────────────┐
│   PIR Sensor    │
│                 │
│ VCC ────────────┼──── ESP32 5V
│ OUT ────────────┼──── ESP32 GPIO 13
│ GND ────────────┼──── ESP32 GND
└─────────────────┘

SIM800L GSM Module:
┌─────────────────┐
│    SIM800L      │
│                 │
│ VCC ────────────┼──── 4V Power Supply (+)
│ GND ────────────┼──── Common GND
│ TX ─────────────┼──── ESP32 GPIO 16
│ RX ─────────────┼──── ESP32 GPIO 17
│                 │
│ SIM Card Slot   │ (Insert SIM card)
└─────────────────┘

Power Distribution:
┌─────────────────┐
│ 5V Power Supply │──── ESP32-CAM VCC, PIR VCC
└─────────────────┘

┌─────────────────┐
│ 4V Power Supply │──── SIM800L VCC (IMPORTANT: Use separate supply)
└─────────────────┘

Common Ground Bus: ESP32 GND, PIR GND, SIM800L GND, both power supplies GND
```

### Critical Wiring Notes:
1. **SIM800L Power**: Must use separate 4V power supply (NOT from ESP32)
2. **Common Ground**: All components must share common ground
3. **PIR Sensitivity**: Adjust sensitivity pot on PIR sensor as needed
4. **SD Card**: Format as FAT32 before inserting

---

## Software Setup

### Part 1: ESP32-CAM Firmware

#### Step 1: Install Arduino IDE Libraries

1. **ESP32 Board Package:**
   - File → Preferences → Additional Board Manager URLs
   - Add: `https://dl.espressif.com/dl/package_esp32_index.json`
   - Tools → Board → Board Manager → Search "esp32" → Install

2. **Required Libraries:**
   ```
   Library Manager → Install:
   - WebSockets by Markus Sattler
   - ArduinoJson by Benoit Blanchon
   - EspSoftwareSerial by Dirk Kaar, Peter Lerup
   ```

#### Step 2: Configure Arduino IDE

**Board Settings:**
- Board: "AI Thinker ESP32-CAM"
- CPU Frequency: "240MHz (WiFi/BT)"
- Flash Frequency: "80MHz"
- Flash Mode: "QIO"
- Partition Scheme: "Huge APP (3MB No OTA/1MB SPIFFS)"
- PSRAM: "Enabled"

#### Step 3: Upload Firmware

1. Connect ESP32-CAM to computer using USB-to-Serial adapter
2. Hold BOOT button while connecting power to enter programming mode
3. Open `esp32_security_system.ino` in Arduino IDE
4. Verify and upload the code
5. Reset ESP32-CAM after successful upload

#### Step 4: Initial Configuration

1. Open Serial Monitor (115200 baud)
2. Note the IP address displayed
3. The system will initially use default WiFi credentials (needs updating)

### Part 2: Android App

#### Option A: Build from Source (Android Studio)

1. **Import Project:**
   - Open Android Studio
   - Import the `android-app` folder
   - Let Gradle sync complete

2. **Build and Install:**
   - Connect Android device with USB debugging enabled
   - Click "Run" or use `Build → Generate Signed Bundle/APK`

#### Option B: Install Pre-built APK

1. Enable "Install from Unknown Sources" on Android device
2. Transfer and install the APK file
3. Grant necessary permissions when prompted

---

## System Configuration

### Step 1: First Time Setup

1. **Power on ESP32-CAM** and wait for it to connect to WiFi
2. **Install Android app** on your phone
3. **Open the app** and go to Settings
4. **Enter ESP32 IP address** (check serial monitor or router admin panel)
5. **Test connection** to verify communication

### Step 2: Configure WiFi and Phone Numbers

1. **In Android app → Settings:**
   - Enter your WiFi SSID and password
   - Enter owner phone number (with country code: +1234567890)
   - Enter police/emergency number (with country code)
   - Enable "Reboot ESP32" if changing WiFi
   - Click "Update ESP32 Settings"

2. **Wait for ESP32 to reboot** (if WiFi changed)
3. **Update IP address** in app if needed
4. **Test connection** again to verify

---

## Testing Checklist

### ✅ Basic Functionality Tests

1. **Power-On Test:**
   - ESP32-CAM boots successfully
   - Connects to WiFi (check serial monitor)
   - Camera stream accessible at `http://[ESP32_IP]/stream`

2. **Android App Connection:**
   - App connects to ESP32
   - Live camera stream displays
   - Status shows "ESP32 Online"

3. **Motion Detection Test:**
   - Wave hand in front of PIR sensor
   - Android app shows motion detection dialog
   - Choose "YES" → Alarm should stop
   - Choose "NO" → Buzzer should sound + SMS sent

4. **Settings Update Test:**
   - Change WiFi credentials in app
   - Enable reboot option
   - ESP32 should reboot and connect to new network
   - Update app with new IP address

5. **SMS Alert Test:**
   - Trigger motion detection
   - Choose "NO" in app prompt
   - Verify SMS received on owner and police numbers

6. **SD Card Recording Test:**
   - Trigger motion detection
   - Check SD card for snapshots in `/evidence/` folder
   - Should have 30 images (1 per second for 30 seconds)

### ✅ Advanced Tests

1. **WiFi Reconnection:**
   - Restart router
   - ESP32 should reconnect automatically
   - App should reconnect via WebSocket

2. **Power Recovery:**
   - Power cycle ESP32-CAM
   - Should boot with saved settings
   - Should reconnect to saved WiFi

3. **Multiple Motion Events:**
   - Trigger motion multiple times
   - Each should create separate alert
   - Evidence folders should have timestamps

---

## Troubleshooting

### ESP32-CAM Issues

**Problem: ESP32 won't connect to WiFi**
- Check SSID and password are correct
- Ensure WiFi is 2.4GHz (ESP32 doesn't support 5GHz)
- Check signal strength at ESP32 location
- Verify router allows new device connections

**Problem: Camera stream not working**
- Check if PSRAM is enabled in Arduino IDE
- Try different camera settings (FRAMESIZE_SVGA instead of UXGA)
- Verify ESP32-CAM is getting adequate 5V power supply

**Problem: SD card not working**
- Format SD card as FAT32
- Try different SD card (some cards are incompatible)
- Check SD card connections are clean

### SIM800L Issues

**Problem: SMS not sending**
- Verify SIM card has active SMS plan
- Check SIM800L has separate 4V power supply (critical)
- Ensure GSM antenna is connected
- Check for GSM network coverage
- Verify phone numbers include country code (+)

**Problem: SIM800L not responding**
- Check power supply is stable 4V 2A
- Verify TX/RX connections (ESP32 GPIO 16→SIM800L RX, ESP32 GPIO 17→SIM800L TX)
- Wait longer for module initialization (can take 30+ seconds)

### Android App Issues

**Problem: Can't connect to ESP32**
- Verify ESP32 IP address is correct
- Check both devices are on same WiFi network
- Disable mobile data to force WiFi usage
- Check router firewall settings

**Problem: Motion alerts not showing**
- Check WebSocket connection status in app
- Verify ESP32 and app are both connected to WiFi
- Restart app and check connection

**Problem: Settings not updating**
- Test connection first before updating settings
- Check ESP32 serial monitor for error messages
- Ensure all required fields are filled

---

## System Operation

### Normal Operation Flow

1. **System Armed:** ESP32-CAM continuously monitors PIR sensor
2. **Motion Detected:** PIR triggers → ESP32 starts recording snapshots
3. **Alert Sent:** WebSocket message sent to Android app
4. **User Decision:** App shows dialog asking if person is known
5. **Response Handling:**
   - **YES (Known):** Recording continues but no alarm triggered
   - **NO (Unknown):** Buzzer activates + SMS sent to both numbers
6. **Evidence Storage:** All snapshots saved to SD card with timestamps

### Power Consumption

- **Normal Operation:** ~200mA @ 5V
- **During Alarm:** ~300mA @ 5V (buzzer active)
- **WiFi Transmission:** ~400mA peak during video streaming

### Storage Capacity

- **SD Card Usage:** Each motion event = ~30 JPEG files (~3MB total)
- **8GB SD Card:** Can store ~2,600 motion events
- **Cleanup:** Manually delete old evidence files as needed

---

## Security Considerations

1. **Network Security:**
   - Use WPA2/WPA3 WiFi encryption
   - Consider setting up isolated IoT network
   - Regular password updates recommended

2. **Physical Security:**
   - Mount ESP32-CAM in weather-resistant enclosure if outdoor use
   - Secure power cables to prevent tampering
   - Position PIR sensor to avoid false triggers (pets, plants, etc.)

3. **Data Privacy:**
   - Evidence files stored locally on SD card
   - No cloud storage (enhances privacy)
   - Regular cleanup of old recordings recommended

---

## Maintenance

### Regular Checks (Monthly)
- Verify all connections are secure
- Check SD card for adequate free space
- Test SMS functionality
- Update WiFi passwords if needed

### Battery Backup (Optional Enhancement)
- Add UPS/battery backup for continuous operation during power outages
- Calculate power requirements based on desired backup duration

### Expansion Options
- Add multiple PIR sensors for larger coverage areas
- Implement email alerts in addition to SMS
- Add outdoor-rated cameras for perimeter monitoring
- Integrate with home automation systems

---

## Support and Updates

For technical support or feature requests:
1. Check troubleshooting section first
2. Review Arduino Serial Monitor output for error messages
3. Test individual components separately to isolate issues
4. Consider posting detailed questions in ESP32 community forums

**System Version:** 1.0
**Last Updated:** January 2024
**Compatibility:** ESP32-CAM, Android 5.0+
