# Arduino IDE and Serial Monitor Setup Guide

This guide will walk you through setting up Arduino IDE and using the Serial Monitor to view ESP32-CAM activity, debug issues, and monitor your SecuriCam system in real-time.

## Table of Contents

1. [Arduino IDE Installation](#arduino-ide-installation)
2. [ESP32 Board Configuration](#esp32-board-configuration)
3. [Serial Monitor Basics](#serial-monitor-basics)
4. [Connecting ESP32-CAM](#connecting-esp32-cam)
5. [Reading System Activity](#reading-system-activity)
6. [Troubleshooting Common Issues](#troubleshooting-common-issues)
7. [Advanced Serial Monitor Features](#advanced-serial-monitor-features)
8. [Code Examples for Debugging](#code-examples-for-debugging)

---

## Arduino IDE Installation

### Windows Installation

1. **Download Arduino IDE:**
   - Visit: https://www.arduino.cc/en/software
   - Click "Windows Win 10 and newer"
   - Download the installer (.exe file)

2. **Install Arduino IDE:**
   - Run the downloaded `.exe` file
   - Click "I Agree" to accept the license
   - Choose "Install for all users" (recommended)
   - Keep all default components selected
   - Click "Install" and wait for completion
   - Click "Close" when finished

3. **Launch Arduino IDE:**
   - Find Arduino IDE on your desktop or Start menu
   - Launch the application

### macOS Installation

1. **Download and Install:**
   - Visit: https://www.arduino.cc/en/software
   - Click "macOS"
   - Download the `.dmg` file
   - Open the downloaded file
   - Drag Arduino IDE to your Applications folder
   - Launch from Applications

### Linux Installation (Ubuntu/Debian)

1. **Download:**
   - Visit: https://www.arduino.cc/en/software
   - Click "Linux 64 bits"
   - Download the `.tar.xz` file

2. **Install:**
   ```bash
   # Navigate to Downloads folder
   cd ~/Downloads
   
   # Extract the archive
   tar -xf arduino-ide_*.tar.xz
   
   # Move to /opt directory (optional but recommended)
   sudo mv arduino-ide_* /opt/arduino-ide
   
   # Make executable
   sudo chmod +x /opt/arduino-ide/arduino-ide
   
   # Create symbolic link for easy access
   sudo ln -sf /opt/arduino-ide/arduino-ide /usr/local/bin/arduino-ide
   
   # Launch Arduino IDE
   arduino-ide
   ```

---

## ESP32 Board Configuration

### Step 1: Add ESP32 Board Support

1. **Open Preferences:**
   - Windows/Linux: File → Preferences
   - macOS: Arduino IDE → Preferences

2. **Add ESP32 Board URL:**
   - In "Additional Boards Manager URLs" field, paste:
   ```
   https://dl.espressif.com/dl/package_esp32_index.json
   ```
   - If there's already text, add a comma then the new URL
   - Click "OK"

3. **Install ESP32 Boards:**
   - Go to Tools → Board → Boards Manager
   - Search for "esp32"
   - Find "esp32 by Espressif Systems"
   - Click "Install" (this may take several minutes)
   - Close Boards Manager when complete

### Step 2: Select ESP32-CAM Board

1. **Choose Board:**
   - Go to Tools → Board
   - Navigate to "ESP32 Arduino" section
   - Select "AI Thinker ESP32-CAM"

2. **Configure Board Settings:**
   - **CPU Frequency:** 240MHz
   - **Flash Frequency:** 40MHz
   - **Flash Mode:** DIO
   - **Partition Scheme:** Huge APP (3MB No OTA/1MB SPIFFS)
   - **Upload Speed:** 115200
   - **PSRAM:** Enabled (CRITICAL for camera functionality)

---

## Serial Monitor Basics

### What is the Serial Monitor?

The Serial Monitor is a built-in tool that displays real-time text output from your ESP32-CAM. It's essential for:
- Viewing system startup messages
- Monitoring WiFi connection status
- Debugging motion detection
- Checking SMS sending status
- Displaying error messages
- Monitoring system health

### Opening the Serial Monitor

1. **Menu Method:**
   - Tools → Serial Monitor

2. **Keyboard Shortcut:**
   - Windows/Linux: `Ctrl + Shift + M`
   - macOS: `Cmd + Shift + M`

3. **Icon Method:**
   - Click the magnifying glass icon in the top-right toolbar

### Serial Monitor Interface

```
┌─────────────────────────────────────────────────────┐
│ Serial Monitor                              [X] [_] │
├─────────────────────────────────────────────────────┤
│                                                     │
│ ESP32-CAM Test Program Starting                     │
│ WiFi connecting to: YourNetwork                     │
│ ....                                                │
│ WiFi connected! IP address: 192.168.1.105          │
│ Camera initialization... OK                         │
│ PIR sensor ready                                    │
│ SIM800L initializing...                            │
│ System ready for operation                          │
│                                                     │
├─────────────────────────────────────────────────────┤
│ Send: [________________] [Send] [115200 baud] [Both NL & CR] │
└─────────────────────────────────────────────────────┘
```

### Important Settings

**Baud Rate:** Must match your code (usually 115200)
**Line Endings:** 
- "Both NL & CR" (recommended)
- "Newline" 
- "Carriage return"
- "No line ending"

---

## Connecting ESP32-CAM

### Hardware Connection for Serial Monitoring

You need a USB-to-Serial adapter (FTDI, CP2102, etc.):

```
USB-to-Serial Adapter    ESP32-CAM
┌─────────────────┐     ┌─────────────┐
│ 5V              │────→│ 5V          │
│ GND             │────→│ GND         │
│ TX              │────→│ RX (GPIO3)  │
│ RX              │────→│ TX (GPIO1)  │
└─────────────────┘     └─────────────┘

For Programming Mode (when uploading code):
GPIO 0 ────→ GND (temporarily)
```

### Connection Steps

1. **Power Off Everything:**
   - Disconnect all power sources
   - Ensure ESP32-CAM is not powered

2. **Make Connections:**
   - Connect according to diagram above
   - Double-check all connections
   - Ensure solid connections (no loose wires)

3. **Select COM Port:**
   - In Arduino IDE: Tools → Port
   - Select the port for your USB-to-Serial adapter
   - Windows: COM3, COM4, etc.
   - macOS: /dev/cu.usbserial-* or /dev/cu.SLAB_USBtoUART
   - Linux: /dev/ttyUSB0 or /dev/ttyACM0

4. **Open Serial Monitor:**
   - Set baud rate to 115200
   - Power on ESP32-CAM
   - You should see startup messages

---

## Reading System Activity

### Normal Startup Sequence

When your SecuriCam system starts properly, you should see:

```
================================
ESP32-CAM SecuriCam Starting
================================

[SYSTEM] Initializing...
[SYSTEM] ESP32 Chip ID: 1
[SYSTEM] Flash Size: 4 MB
[SYSTEM] Free Heap Memory: 298234 bytes

[CAMERA] Initializing camera...
[CAMERA] Camera model: AI Thinker ESP32-CAM
[CAMERA] Camera initialization: OK
[CAMERA] Frame size: UXGA (1600x1200)
[CAMERA] PSRAM Status: OK

[WIFI] Connecting to: YourNetworkName
[WIFI] ....
[WIFI] Connected! IP address: 192.168.1.105
[WIFI] Signal strength: -45 dBm

[PIR] Motion sensor initializing...
[PIR] Calibration period: 60 seconds
[PIR] PIR sensor ready

[SMS] SIM800L initializing...
[SMS] Searching for network...
[SMS] Network found: Your Carrier
[SMS] Signal quality: 18,99
[SMS] SMS service ready

[WEB] Starting web server on port 80
[WEB] WebSocket server started on port 81

[SYSTEM] SecuriCam system ready!
[SYSTEM] Access camera at: http://192.168.1.105
================================
```

### Motion Detection Activity

When motion is detected:

```
[PIR] Motion detected at pin 13
[CAMERA] Capturing photos...
[CAMERA] Photo 1/30 saved: motion_20240816_143022_001.jpg
[CAMERA] Photo 2/30 saved: motion_20240816_143022_002.jpg
...
[CAMERA] Photo sequence complete: 30 photos
[WEBSOCKET] Sending motion alert to connected clients
[SMS] Sending alert SMS to +1234567890
[SMS] SMS sent successfully
[SYSTEM] Motion event logged: ID motion_20240816_143022
```

### WiFi Connection Messages

Successful connection:
```
[WIFI] Scanning for networks...
[WIFI] Found network: YourNetworkName
[WIFI] Attempting connection...
[WIFI] Connected successfully
[WIFI] IP address: 192.168.1.105
[WIFI] Subnet mask: 255.255.255.0
[WIFI] Gateway: 192.168.1.1
[WIFI] DNS: 8.8.8.8
```

Connection issues:
```
[WIFI] Connection failed: Wrong password
[WIFI] Retrying in 5 seconds...
[WIFI] Attempt 2/5
```

### SIM800L SMS Activity

Normal SMS operation:
```
[SMS] AT command: AT
[SMS] Response: OK
[SMS] AT command: AT+CREG?
[SMS] Response: +CREG: 0,1
[SMS] Network registered on home network
[SMS] AT command: AT+CSQ
[SMS] Response: +CSQ: 18,99
[SMS] Signal quality: Good (-73 dBm)
[SMS] Sending SMS to: +1234567890
[SMS] Message: SecuriCam Alert: Motion detected
[SMS] SMS sent successfully
```

SIM800L problems:
```
[SMS] AT command: AT
[SMS] No response from SIM800L
[SMS] Check power supply (needs 4.0V)
[SMS] Check wiring connections
```

---

## Troubleshooting Common Issues

### No Serial Output

**Problem:** Serial Monitor shows nothing

**Solutions:**
1. **Check Baud Rate:**
   - Ensure Serial Monitor is set to 115200 baud
   - Match the baud rate in your code: `Serial.begin(115200);`

2. **Check Connections:**
   - TX from adapter → RX on ESP32 (GPIO 3)
   - RX from adapter → TX on ESP32 (GPIO 1)
   - Don't cross TX-TX or RX-RX

3. **Check Port Selection:**
   - Verify correct COM port selected in Tools → Port
   - Try different USB ports
   - Restart Arduino IDE if needed

4. **Power Issues:**
   - Ensure ESP32 is getting proper 5V power
   - Check if ESP32 LED is on

### Garbled Text in Serial Monitor

**Problem:** Random characters or unreadable text

**Solutions:**
1. **Baud Rate Mismatch:**
   - Change Serial Monitor to match code (usually 115200)
   - Common baud rates: 9600, 57600, 115200

2. **Connection Issues:**
   - Check for loose wire connections
   - Verify ground connection is solid
   - Try different USB cable

3. **Power Supply Problems:**
   - Use stable 5V power supply
   - Add capacitor near ESP32 for power filtering

### ESP32 Keeps Restarting

**Problem:** Continuous reset messages in Serial Monitor

```
rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)
configsip: 0, SPIFFS_BASE_ADDR: 0x291000
```

**Solutions:**
1. **Power Supply Issues:**
   - Use 5V 2A power supply minimum
   - Check for voltage drops under load
   - Add large capacitor (1000μF) near power input

2. **Code Issues:**
   - Check for infinite loops
   - Verify watchdog timer isn't triggering
   - Remove or comment out problematic code sections

### Camera Initialization Failed

**Problem:** Camera init error messages

```
[ERROR] Camera initialization failed
[ERROR] Camera probe failed with error 0x20001
```

**Solutions:**
1. **PSRAM Not Enabled:**
   - Arduino IDE: Tools → PSRAM → "Enabled"
   - Re-upload code after enabling

2. **Camera Connection:**
   - Check camera ribbon cable connection
   - Ensure cable is inserted correctly (contacts down)
   - Try different ESP32-CAM board

### SIM800L Not Responding

**Problem:** AT commands getting no response

```
[SMS] AT command: AT
[SMS] Timeout - no response
[SMS] SIM800L not responding
```

**Solutions:**
1. **Power Supply Critical:**
   - SIM800L needs exactly 4.0V (not 3.3V or 5V!)
   - Use buck converter to step down 5V to 4V
   - Ensure current capacity of 1A minimum

2. **Connection Check:**
   - TX from ESP32 (GPIO 16) → RX on SIM800L
   - RX from ESP32 (GPIO 17) → TX on SIM800L
   - Common ground connection

3. **SIM Card Issues:**
   - Insert SIM card properly
   - Test SIM in regular phone first
   - Ensure SIM has credit/active plan

---

## Advanced Serial Monitor Features

### Sending Commands to ESP32

You can send commands to ESP32 via Serial Monitor:

**Add this to your ESP32 code:**
```cpp
void setup() {
  Serial.begin(115200);
  Serial.println("ESP32 ready for commands");
}

void loop() {
  if (Serial.available()) {
    String command = Serial.readString();
    command.trim();
    
    if (command == "status") {
      printSystemStatus();
    } else if (command == "wifi") {
      printWiFiInfo();
    } else if (command == "test_sms") {
      testSMSSending();
    } else if (command == "reset") {
      ESP.restart();
    } else {
      Serial.println("Unknown command: " + command);
      Serial.println("Available: status, wifi, test_sms, reset");
    }
  }
}
```

**Available commands to type in Serial Monitor:**
- `status` - Display system status
- `wifi` - Show WiFi information
- `test_sms` - Send test SMS
- `reset` - Restart ESP32

### Logging System Activity

**Add timestamps and categorized logging:**

```cpp
void logMessage(String category, String message) {
  unsigned long timestamp = millis();
  Serial.print("[");
  Serial.print(timestamp);
  Serial.print("][");
  Serial.print(category);
  Serial.print("] ");
  Serial.println(message);
}

// Usage examples:
logMessage("SYSTEM", "Starting up...");
logMessage("WIFI", "Connected to network");
logMessage("CAMERA", "Photo captured");
logMessage("SMS", "Alert sent");
logMessage("ERROR", "Camera initialization failed");
```

### Saving Serial Output to File

**Windows:**
1. Right-click in Serial Monitor window
2. Select "Copy All"
3. Paste into text file and save

**Alternative - Use screen recording or logging software**

**Linux/Mac Terminal Method:**
```bash
# If using Arduino CLI or screen command
screen /dev/ttyUSB0 115200 | tee arduino_log.txt
```

---

## Code Examples for Debugging

### Basic Debug Template

```cpp
#define DEBUG_SERIAL true

void debugPrint(String message) {
  if (DEBUG_SERIAL) {
    Serial.println("[DEBUG] " + message);
  }
}

void setup() {
  Serial.begin(115200);
  delay(1000);
  
  debugPrint("System starting...");
  
  // Your setup code here
  initCamera();
  connectWiFi();
  initSensors();
  
  debugPrint("Setup complete");
}

void loop() {
  // Your main code with debug prints
  if (digitalRead(PIR_PIN) == HIGH) {
    debugPrint("PIR sensor triggered");
    handleMotionDetection();
  }
  
  delay(100);
}
```

### WiFi Connection Debug

```cpp
void connectWiFi() {
  Serial.println("[WIFI] Starting WiFi connection...");
  Serial.print("[WIFI] Connecting to: ");
  Serial.println(ssid);
  
  WiFi.begin(ssid, password);
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
    
    if (attempts == 10) {
      Serial.println();
      Serial.print("[WIFI] Status code: ");
      Serial.println(WiFi.status());
      // 0=IDLE, 1=NO_SSID, 3=CONNECTED, 4=FAILED, 6=DISCONNECTED
    }
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println();
    Serial.println("[WIFI] Connected successfully!");
    Serial.print("[WIFI] IP address: ");
    Serial.println(WiFi.localIP());
    Serial.print("[WIFI] Signal strength: ");
    Serial.print(WiFi.RSSI());
    Serial.println(" dBm");
  } else {
    Serial.println();
    Serial.println("[WIFI] Connection failed!");
    Serial.print("[WIFI] Final status: ");
    Serial.println(WiFi.status());
  }
}
```

### Camera Debug Code

```cpp
void initCamera() {
  Serial.println("[CAMERA] Initializing camera...");
  
  camera_config_t config;
  // ... camera configuration ...
  
  esp_err_t err = esp_camera_init(&config);
  
  if (err != ESP_OK) {
    Serial.printf("[CAMERA] Init failed with error 0x%x\n", err);
    
    // Specific error messages
    switch (err) {
      case ESP_ERR_INVALID_ARG:
        Serial.println("[CAMERA] Invalid argument");
        break;
      case ESP_ERR_INVALID_STATE:
        Serial.println("[CAMERA] Invalid state");
        break;
      case ESP_ERR_NOT_FOUND:
        Serial.println("[CAMERA] Camera not found");
        break;
      default:
        Serial.println("[CAMERA] Unknown error");
    }
    return;
  }
  
  Serial.println("[CAMERA] Camera initialized successfully");
  
  // Test camera by taking a photo
  camera_fb_t * fb = esp_camera_fb_get();
  if (!fb) {
    Serial.println("[CAMERA] Failed to capture test image");
  } else {
    Serial.printf("[CAMERA] Test image captured: %d bytes\n", fb->len);
    esp_camera_fb_return(fb);
  }
}
```

### SIM800L Debug Code

```cpp
void debugSIM800L() {
  Serial.println("[SMS] Testing SIM800L communication...");
  
  // Test basic communication
  Serial2.println("AT");
  delay(1000);
  if (Serial2.available()) {
    String response = Serial2.readString();
    Serial.println("[SMS] AT Response: " + response);
  } else {
    Serial.println("[SMS] No response to AT command");
    Serial.println("[SMS] Check power supply (4.0V required)");
    Serial.println("[SMS] Check wiring connections");
    return;
  }
  
  // Check network registration
  Serial2.println("AT+CREG?");
  delay(1000);
  if (Serial2.available()) {
    String response = Serial2.readString();
    Serial.println("[SMS] Network status: " + response);
  }
  
  // Check signal quality
  Serial2.println("AT+CSQ");
  delay(1000);
  if (Serial2.available()) {
    String response = Serial2.readString();
    Serial.println("[SMS] Signal quality: " + response);
  }
}
```

---

## Serial Monitor Best Practices

### 1. Always Include Debug Prints

Add Serial.print statements throughout your code to track program flow:

```cpp
void setup() {
  Serial.begin(115200);
  Serial.println("=== SecuriCam Starting ===");
  
  Serial.println("Step 1: Initialize camera");
  initCamera();
  
  Serial.println("Step 2: Connect WiFi");
  connectWiFi();
  
  Serial.println("Step 3: Initialize sensors");
  initSensors();
  
  Serial.println("=== Setup Complete ===");
}
```

### 2. Use Consistent Formatting

Create a standard format for log messages:

```cpp
// Format: [TIMESTAMP][CATEGORY] MESSAGE
void log(String category, String message) {
  Serial.print("[");
  Serial.print(millis());
  Serial.print("][");
  Serial.print(category);
  Serial.print("] ");
  Serial.println(message);
}
```

### 3. Include Error Handling

Always print error conditions:

```cpp
if (WiFi.status() != WL_CONNECTED) {
  Serial.println("[ERROR] WiFi connection failed");
  Serial.print("[ERROR] Status code: ");
  Serial.println(WiFi.status());
  // Don't continue without WiFi
  return;
}
```

### 4. Monitor Memory Usage

Track memory to prevent crashes:

```cpp
void printMemoryInfo() {
  Serial.print("[MEMORY] Free heap: ");
  Serial.print(ESP.getFreeHeap());
  Serial.println(" bytes");
  
  Serial.print("[MEMORY] Largest free block: ");
  Serial.print(ESP.getMaxAllocHeap());
  Serial.println(" bytes");
}
```

### 5. Use Conditional Debug Output

Create debug levels you can turn on/off:

```cpp
#define DEBUG_LEVEL 2
// 0 = No debug, 1 = Basic, 2 = Verbose

void debugPrint(String message, int level = 1) {
  if (DEBUG_LEVEL >= level) {
    Serial.println(message);
  }
}
```

---

## Conclusion

The Serial Monitor is your window into the ESP32-CAM's operation. Use it to:

- **Verify system startup** and initialization
- **Monitor WiFi connections** and IP addresses
- **Debug motion detection** and camera operation
- **Check SMS functionality** and network status
- **Identify and fix problems** quickly
- **Monitor system health** in real-time

Remember to:
- Set correct baud rate (115200)
- Check all wiring connections
- Include debug prints in your code
- Save important output for troubleshooting

With proper Serial Monitor usage, you can quickly diagnose and resolve issues with your SecuriCam security system!

---

**Happy debugging!** 🛠️

For more detailed hardware setup information, see the complete documentation in the `docs/` directory.
