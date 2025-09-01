# Arduino IDE Setup Guide for ESP32

This guide will walk you through setting up Arduino IDE to program your ESP32-CAM for the SecuriCam project. Don't worry if you're new to Arduino - we'll cover everything step by step!

## What You'll Accomplish

By the end of this guide, you'll have:
- Arduino IDE installed and configured
- ESP32 board support added to Arduino
- All necessary libraries installed
- Your computer ready to program ESP32-CAM
- Test code working on your ESP32

**Time needed:** 30-45 minutes  
**Skill level:** Beginner (no prior experience needed)

## Before You Start

### What You Need:
- **Computer** running Windows, macOS, or Linux
- **Internet connection** for downloading software
- **ESP32-CAM module** (you'll connect this later)
- **USB-to-Serial adapter** (often called FTDI adapter or CP2102)
- **Jumper wires** for connections

### Important Note About ESP32-CAM
The ESP32-CAM doesn't have a built-in USB port like Arduino boards. You need a separate USB-to-Serial adapter to program it. Don't worry - we'll show you exactly how to connect it!

## Step 1: Download and Install Arduino IDE

### For Windows:

1. **Go to Arduino website:**
   - Open your web browser
   - Visit: https://www.arduino.cc/en/software
   
2. **Download Arduino IDE:**
   - Click "Windows Win 10 and newer" (for Windows 10/11)
   - Or "Windows Win 8.1 or older" if you have older Windows
   - Choose the installer (.exe) version for easiest installation

3. **Install Arduino IDE:**
   - Run the downloaded .exe file
   - Click "I Agree" to accept the license
   - Choose "Install for all users" (recommended)
   - Keep all default options checked
   - Click "Install" and wait for completion
   - Click "Close" when finished

### For macOS:

1. **Download:**
   - Visit: https://www.arduino.cc/en/software
   - Click "macOS"
   - Download the .dmg file

2. **Install:**
   - Open the downloaded .dmg file
   - Drag Arduino IDE to Applications folder
   - Launch from Applications

### For Linux:

1. **Download:**
   - Visit: https://www.arduino.cc/en/software
   - Click "Linux 64 bits" (most common)
   - Download the .tar.xz file

2. **Install:**
   ```bash
   # Extract the downloaded file
   tar -xf arduino-ide_*.tar.xz
   
   # Move to /opt (optional but recommended)
   sudo mv arduino-ide_* /opt/arduino-ide
   
   # Create desktop shortcut
   /opt/arduino-ide/arduino-ide
   ```

## Step 2: Add ESP32 Board Support

Now we need to tell Arduino IDE how to work with ESP32 microcontrollers.

### 1. Open Arduino IDE
Launch Arduino IDE from your desktop or applications folder.

### 2. Open Preferences
- **Windows/Linux:** Go to File → Preferences
- **macOS:** Go to Arduino IDE → Preferences

### 3. Add ESP32 Board URL
In the "Additional Boards Manager URLs" field, add this URL:
```
https://dl.espressif.com/dl/package_esp32_index.json
```

**Important:** If there's already text in this field, add a comma and then the new URL.

Click "OK" to save.

### 4. Install ESP32 Boards
1. Go to Tools → Board → Boards Manager
2. In the search box, type "esp32"
3. Find "esp32 by Espressif Systems"
4. Click "Install" (this will take a few minutes)
5. Wait for installation to complete
6. Close the Boards Manager

### 5. Select ESP32-CAM Board
1. Go to Tools → Board
2. Look for "ESP32 Arduino" section
3. Select "AI Thinker ESP32-CAM"

## Step 3: Install Required Libraries

Our SecuriCam project needs several libraries to work properly. Let's install them:

### 1. Open Library Manager
Go to Tools → Manage Libraries (or Sketch → Include Library → Manage Libraries)

### 2. Install These Libraries One by One

Search for each library name and click "Install" for each:

#### Core Libraries:
- **ESP32Servo** - Controls servo motors (may be useful for pan/tilt)
- **ArduinoJson** - Handles JSON data for web communication
- **WebSocketsServer** - Enables real-time communication with Android app

#### Optional but Recommended:
- **ESP32-Camera** - Enhanced camera functions (usually built-in)
- **AsyncTCP** - Improved network performance

### How to Install Each Library:
1. Type the library name in the search box
2. Look for the exact match (check the author name matches)
3. Click "Install" button
4. Wait for installation to complete
5. Repeat for next library

**Note:** Some libraries may prompt to install dependencies. Always click "Install All" when prompted.

## Step 4: Set Up USB-to-Serial Connection

This is crucial for programming your ESP32-CAM!

### Understanding the Connection

The ESP32-CAM needs these connections to be programmed:
```
USB-to-Serial Adapter    →    ESP32-CAM
GND                      →    GND
5V (or 3.3V)            →    5V
TX                      →    RX (GPIO 3)
RX                      →    TX (GPIO 1)
```

### Programming Mode Connections (Important!)
For programming only, you need these additional connections:
```
GPIO 0    →    GND    (pulls GPIO 0 LOW for programming mode)
RST       →    (connect to GND briefly to reset)
```

### Detailed Wiring Instructions:

1. **Power Connections:**
   - Connect USB adapter GND to ESP32-CAM GND
   - Connect USB adapter 5V to ESP32-CAM 5V pin
   
2. **Data Connections:**
   - Connect USB adapter TX to ESP32-CAM RX (GPIO 3/U0RXD)
   - Connect USB adapter RX to ESP32-CAM TX (GPIO 1/U0TXD)
   
3. **Programming Mode (Critical!):**
   - Connect ESP32-CAM GPIO 0 to GND (this puts ESP32 in programming mode)
   - **Remove this connection after programming to run normally**

### Visual Connection Guide:
```
USB-to-Serial Adapter      ESP32-CAM
┌─────────────────┐       ┌─────────────┐
│ GND             │────── │ GND         │
│ 5V              │────── │ 5V          │
│ TX              │────── │ RX (GPIO3)  │
│ RX              │────── │ TX (GPIO1)  │
└─────────────────┘       │ GPIO0       │──── GND (for programming)
                          │ RST         │
                          └─────────────┘
```

## Step 5: Test Your Setup

Let's make sure everything works with a simple test program.

### 1. Create a Test Sketch

1. In Arduino IDE, go to File → New
2. Replace all code with this test code:

```cpp
/*
 * ESP32-CAM Test Program
 * This will test if your ESP32-CAM is properly connected and working
 */

void setup() {
  // Initialize serial communication
  Serial.begin(115200);
  
  // Wait for serial to initialize
  delay(2000);
  
  // Print test messages
  Serial.println("=================================");
  Serial.println("ESP32-CAM Test Program Starting");
  Serial.println("=================================");
  Serial.println();
  
  // Print ESP32 chip information
  Serial.print("ESP32 Chip ID: ");
  Serial.println(ESP.getChipRevision());
  
  Serial.print("Flash Size: ");
  Serial.print(ESP.getFlashChipSize() / (1024 * 1024));
  Serial.println(" MB");
  
  Serial.print("Free Heap Memory: ");
  Serial.print(ESP.getFreeHeap());
  Serial.println(" bytes");
  
  Serial.println();
  Serial.println("If you can see this message, your ESP32-CAM is working!");
  Serial.println("=================================");
}

void loop() {
  // Print a message every 5 seconds
  Serial.println("ESP32-CAM is alive! Time: " + String(millis() / 1000) + " seconds");
  delay(5000);
}
```

### 2. Configure Upload Settings

Make sure these settings are correct in Arduino IDE:

- **Board:** "AI Thinker ESP32-CAM" (Tools → Board)
- **Port:** Select your USB-to-Serial adapter port (Tools → Port)
  - Windows: Usually COM3, COM4, etc.
  - macOS: Usually /dev/cu.usbserial-* or /dev/cu.SLAB_USBtoUART
  - Linux: Usually /dev/ttyUSB0 or /dev/ttyACM0

**Upload Speed:** 115200 (Tools → Upload Speed)  
**Flash Frequency:** 40MHz (Tools → Flash Frequency)  
**Flash Mode:** DIO (Tools → Flash Mode)  
**Partition Scheme:** Huge APP (3MB No OTA) (Tools → Partition Scheme)

### 3. Upload the Test Code

**Critical Steps:**

1. **Make sure GPIO 0 is connected to GND** (programming mode)
2. **Connect your USB adapter to computer**
3. **Press and hold the RST button on ESP32-CAM** (if it has one)
4. **Click Upload in Arduino IDE**
5. **Release RST button when upload starts** (you'll see "Connecting..." message)

**Upload Process:**
- Arduino will say "Connecting..." for a few seconds
- Then show upload progress with dots and percentages
- Finally say "Hard resetting via RTS pin..."

### 4. Test the Program

1. **Disconnect GPIO 0 from GND** (important for normal operation!)
2. **Press RST button** (or power cycle) to restart ESP32
3. **Open Serial Monitor** (Tools → Serial Monitor)
4. **Set baud rate to 115200** in Serial Monitor
5. **You should see test messages appearing**

**Expected Output:**
```
=================================
ESP32-CAM Test Program Starting
=================================

ESP32 Chip ID: 1
Flash Size: 4 MB
Free Heap Memory: 298234 bytes

If you can see this message, your ESP32-CAM is working!
=================================
ESP32-CAM is alive! Time: 1 seconds
ESP32-CAM is alive! Time: 6 seconds
ESP32-CAM is alive! Time: 11 seconds
```

## Success! What's Next?

If you see the test messages, congratulations! Your Arduino IDE is properly set up for ESP32 development.

### Next Steps:
1. **Read the Hardware Wiring Guide** (`docs/hardware/wiring-guide.md`)
2. **Get familiar with component connections** 
3. **Follow the Firmware Upload Guide** (`docs/setup/firmware-upload.md`)
4. **Build your complete SecuriCam system**

## Common Issues and Solutions

### Issue: "Board not found" or No Port Available

**Problem:** Computer can't see your USB-to-Serial adapter

**Solutions:**
1. **Check cable connection** - try different USB cable
2. **Install USB drivers:**
   - **CP2102/CP2104:** Download from Silicon Labs website
   - **FTDI:** Download from FTDI website  
   - **CH340:** Download from manufacturer website
3. **Try different USB port** on your computer
4. **Check Device Manager (Windows)** or System Report (Mac) to see if device appears

### Issue: "Failed to connect to ESP32"

**Problem:** ESP32 not entering programming mode

**Solutions:**
1. **Double-check GPIO 0 connection** - must be connected to GND during upload
2. **Try holding RST button** while clicking upload
3. **Check wiring** - ensure TX/RX are not swapped
4. **Power supply issues** - ESP32-CAM needs stable 5V power
5. **Try lower upload speed** - change to 921600 or 460800

### Issue: Upload works but no serial output

**Problem:** ESP32 running but not communicating

**Solutions:**
1. **Remove GPIO 0 to GND connection** after programming
2. **Press RST button** to restart ESP32
3. **Check Serial Monitor baud rate** - must be 115200
4. **Verify TX/RX connections** for serial communication

### Issue: "Brownout detector was triggered"

**Problem:** Insufficient power supply

**Solutions:**
1. **Use external 5V power supply** instead of USB power
2. **Check power supply capacity** - ESP32-CAM needs 500mA minimum
3. **Shorten connecting wires** to reduce voltage drop
4. **Add capacitors** near ESP32-CAM power pins (100μF + 10μF)

## Advanced Configuration (Optional)

### Custom Board Settings for Better Performance:

For optimal SecuriCam performance, use these settings:
- **CPU Frequency:** 240MHz (Tools → CPU Frequency)
- **Flash Size:** 4MB (Tools → Flash Size)  
- **Partition Scheme:** "Huge APP (3MB No OTA)"
- **PSRAM:** Enabled (Tools → PSRAM)

### Adding More ESP32 Features:

If you want to explore more ESP32 capabilities:
1. Install ESP32-specific examples (File → Examples → ESP32)
2. Try WiFi examples to test network connectivity
3. Explore camera examples for ESP32-CAM

## Additional Resources

### Official Documentation:
- Arduino ESP32 Guide: https://docs.espressif.com/projects/arduino-esp32/
- ESP32-CAM Datasheet: Look up AI-Thinker ESP32-CAM specifications

### Helpful Communities:
- Arduino Forum ESP32 section
- Reddit r/esp32 community  
- ESP32 Discord servers

### Video Tutorials:
Search for "ESP32-CAM Arduino setup" on YouTube for visual guides.

## Recap

You've successfully:
- Installed Arduino IDE
- Added ESP32 board support
- Installed necessary libraries
- Learned how to connect ESP32-CAM for programming
- Tested your setup with working code

**Your Arduino development environment is ready for the SecuriCam project!**

The most challenging part (getting the toolchain set up) is complete. Now you can focus on the fun part - building your security system!

---
*Guide Version: 1.0*  
*Part of SecuriCam ESP32 Security System Documentation*  
*Next: Hardware Wiring Guide → Component Assembly → Firmware Upload*
