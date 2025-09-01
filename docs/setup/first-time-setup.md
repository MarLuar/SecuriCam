# First-Time Setup Guide

This guide will walk you through the complete process of setting up your SecuriCam system for the first time, from hardware assembly to software configuration.

## Setup Process Overview

This is a step-by-step guide to transform your components into a working security system:

1. **Hardware Assembly** - Connect components according to wiring diagram
2. **Initial Testing** - Verify each component works individually
3. **Firmware Upload** - Program the ESP32-CAM
4. **System Configuration** - Set up WiFi, SMS numbers, and operational parameters
5. **Android App Setup** - Install and configure the mobile application
6. **Complete System Test** - Verify all functions work together
7. **Final Installation** - Mount and secure the system

## Prerequisites

Before starting, ensure you have:
- All components from the parts list in `docs/hardware/components.md`
- Tools from the assembly guide in `docs/hardware/assembly.md`
- Arduino IDE installed per `docs/setup/arduino-setup.md`
- Development PC with USB port
- Android phone for the mobile app
- WiFi network for ESP32 connection
- Active SIM card for SMS alerts

## Step 1: Hardware Assembly

Follow the wiring guide in detail, but here's a quick reference:

### Basic Connection Summary

```
ESP32-CAM Connections:
- VCC: Connect to 5V power supply
- GND: Connect to common ground
- GPIO 13: Connect to PIR sensor output
- GPIO 14: Connect to buzzer positive terminal
- GPIO 16: Connect to SIM800L RX
- GPIO 17: Connect to SIM800L TX

SIM800L Module:
- VCC: Connect to 4.0V power supply (CRITICAL!)
- GND: Connect to common ground
- RX: Connect to ESP32 GPIO 16
- TX: Connect to ESP32 GPIO 17
- RST: Leave unconnected or connect to GPIO (optional)

PIR Sensor:
- VCC: Connect to 5V
- GND: Connect to common ground
- OUT: Connect to ESP32 GPIO 13

Buzzer:
- Positive (+): Connect to ESP32 GPIO 14
- Negative (-): Connect to common ground
```

### Testing Power Before Connecting

**Critical Step:** Before connecting components:
1. **Measure 5V supply** - Should read 4.9V-5.1V
2. **Measure 4V supply** - Should read 3.9V-4.1V
3. **Verify ground connections** - All grounds must be common
4. **Check for shorts** - No accidental connections

## Step 2: Initial Component Testing

Test each component individually before integrating the complete system:

### PIR Sensor Test

1. **Power ESP32 and PIR** sensor only
2. **Upload PIR test code:**

```cpp
void setup() {
  Serial.begin(115200);
  pinMode(13, INPUT);
  Serial.println("PIR test starting");
  delay(60000); // Wait for PIR to calibrate
  Serial.println("PIR ready");
}

void loop() {
  if (digitalRead(13) == HIGH) {
    Serial.println("Motion detected!");
    delay(1000);
  }
}
```

3. **Verify motion detection** in Serial Monitor
4. **Adjust PIR sensitivity** if needed

### SIM800L Test

1. **Connect ESP32 and SIM800L** only
2. **Verify 4.0V power** at SIM800L
3. **Upload SIM800L test code:**

```cpp
void setup() {
  Serial.begin(115200); // For monitoring
  Serial2.begin(9600, SERIAL_8N1, 17, 16); // SIM800L on pins 16,17
  
  delay(3000);
  Serial.println("SIM800L test starting");
  
  // Basic AT command test
  Serial2.println("AT");
  delay(1000);
  if (Serial2.available()) {
    String response = Serial2.readString();
    Serial.println("Response: " + response);
  }
  
  // Check network registration
  Serial2.println("AT+CREG?");
  delay(1000);
  if (Serial2.available()) {
    String response = Serial2.readString();
    Serial.println("Network status: " + response);
  }
}

void loop() {
  // Forward any SIM800L data to Serial Monitor
  if (Serial2.available()) {
    Serial.write(Serial2.read());
  }
  
  // Forward any Serial Monitor data to SIM800L
  if (Serial.available()) {
    Serial2.write(Serial.read());
  }
}
```

4. **Check for "OK" response** in Serial Monitor
5. **Verify SIM card** is recognized
6. **Test network registration** (LED should blink slowly)

### Buzzer Test

1. **Connect ESP32 and buzzer** only
2. **Upload buzzer test code:**

```cpp
void setup() {
  Serial.begin(115200);
  pinMode(14, OUTPUT);
  Serial.println("Buzzer test starting");
}

void loop() {
  // Turn buzzer on
  Serial.println("Buzzer ON");
  digitalWrite(14, HIGH);
  delay(1000);
  
  // Turn buzzer off
  Serial.println("Buzzer OFF");
  digitalWrite(14, LOW);
  delay(1000);
}
```

3. **Verify buzzer sound** cycles on and off
4. **Adjust buzzer volume** if needed (hardware modification)

### Camera Test

1. **Connect ESP32-CAM** only
2. **Use ESP32 example code:**
   - Open Arduino IDE
   - File → Examples → ESP32 → Camera → CameraWebServer
   - Select appropriate camera model (AI Thinker)
   - Enable PSRAM in Tools menu
3. **Upload and open serial monitor**
4. **Copy IP address** displayed in serial output
5. **Access camera** via web browser at that IP address

## Step 3: Complete System Integration

Once individual components are tested, connect the complete system:

### Full Assembly Verification

1. **Connect all components** according to wiring diagram
2. **Double-check power supplies:**
   - 5V to ESP32-CAM, PIR sensor, buzzer
   - 4.0V to SIM800L
3. **Verify ground connections**
4. **Check signal connections:**
   - PIR → GPIO 13
   - Buzzer → GPIO 14
   - SIM800L TX/RX → GPIO 17/16

### SD Card Preparation

1. **Format SD card** as FAT32
2. **Create directory structure:**
```
/photos
/config
```
3. **Insert card** into ESP32-CAM slot

## Step 4: Main Firmware Upload

Now you'll upload the full SecuriCam firmware:

### Prepare for Upload

1. **Disconnect all power**
2. **Connect ESP32-CAM to USB programmer**
3. **Connect GPIO 0 to GND** (programming mode)
4. **Connect USB to computer**

### Configure Firmware Settings

1. **Open SecuriCam firmware** in Arduino IDE
2. **Modify WiFi settings:**
```cpp
// Network Configuration
const char* ssid = "YOUR_WIFI_NAME";
const char* password = "YOUR_WIFI_PASSWORD";
```

3. **Configure phone numbers:**
```cpp
// Phone Numbers for SMS alerts
const char* ownerPhone = "+1234567890";  // Your number with country code
const char* emergencyPhone = "+0987654321";  // Emergency contact
```

4. **Set system parameters:**
```cpp
// System Configuration
const char* systemName = "SecuriCam_Home";  // System identifier
const int motionCooldown = 30000;  // 30 seconds between alerts
const int photosPerEvent = 30;     // Number of photos on motion
```

### Upload Firmware

1. **Verify board settings:**
   - Board: "AI Thinker ESP32-CAM"
   - Flash Mode: "DIO"
   - Flash Frequency: "40MHz"
   - Flash Size: "4MB"
   - Partition Scheme: "Huge APP"
   - PSRAM: "Enabled" (critical!)

2. **Click Upload button**
3. **Watch for successful upload** completion message
4. **Disconnect GPIO 0 from GND** (exit programming mode)
5. **Press reset button** or power cycle the ESP32

### Verify Initial Boot

1. **Open Serial Monitor** (115200 baud)
2. **Check for successful boot sequence:**
```
SecuriCam System Starting
Camera init: OK
SD Card mounted: OK
WiFi connecting to: YOUR_WIFI_NAME
WiFi connected! IP: 192.168.x.x
Web server started on port 80
WebSocket server started on port 81
SMS module initialized
System ready for operation
```

3. **Note the IP address** for later use
4. **Verify no error messages**

## Step 5: Web Interface Configuration

The ESP32-CAM hosts a web interface for basic configuration:

### Access Web Interface

1. **Open web browser** on computer or phone
2. **Enter ESP32 IP address** (from Serial Monitor)
3. **Login credentials:**
   - Default username: admin
   - Default password: admin

### Configure System Settings

1. **System Information:**
   - Verify camera is working
   - Check SD card status
   - View system uptime

2. **WiFi Settings:**
   - Verify connection status
   - Change WiFi credentials if needed
   - Set static IP (optional)

3. **Alert Settings:**
   - Configure motion sensitivity
   - Set cooldown period
   - Test SMS functionality

4. **Camera Settings:**
   - Adjust resolution
   - Set image quality
   - Configure night mode settings

## Step 6: Android App Setup

The Android app provides the main user interface for your system:

### Install Android App

1. **Copy APK file** to your Android device
2. **Allow installation** from unknown sources in settings
3. **Install the app**
4. **Grant required permissions:**
   - Camera access
   - Network access
   - Storage access
   - Notification permissions

### Configure App Settings

1. **Add ESP32-CAM connection:**
   - Enter IP address from Step 4
   - Port: 80 (default)
   - Label: "Home Camera" (or your choice)

2. **Set notification preferences:**
   - Motion alerts
   - System status notifications
   - Sound and vibration settings

3. **Configure alert behavior:**
   - Response timeout
   - Default actions
   - Emergency procedures

### Test App Connection

1. **View live stream** in app
2. **Verify stream quality** and frame rate
3. **Check connection stability**
4. **Test remote camera controls** if available

## Step 7: Complete System Test

Now you'll verify that all components work together as intended:

### Motion Detection Test

1. **Ensure system is powered** and operational
2. **Wait for PIR calibration** (2 minutes)
3. **Create motion** in front of PIR sensor
4. **Verify the sequence:**
   - PIR detects motion
   - ESP32 starts recording photos
   - Android app receives notification
   - Decision dialog appears in app

### Alert Response Test

1. **Respond to motion alert:**
   - Tap "YES, I KNOW THEM" for authorized person
   - Verify buzzer remains off
   - Check that no SMS is sent

2. **Repeat with "NO, STRANGER!":**
   - Verify buzzer activates
   - Check SMS is sent to configured numbers
   - Confirm alert is logged in app

### Storage Test

1. **Create several motion events**
2. **Check SD card** contains saved photos
3. **Verify file organization** and naming structure
4. **Ensure old files** are managed properly

### Connectivity Test

1. **Test WiFi reconnection:**
   - Temporarily disable WiFi network
   - Re-enable WiFi
   - Verify ESP32 reconnects automatically

2. **Test cellular connectivity:**
   - Verify SMS can be sent from different locations
   - Check for stable network registration

## Step 8: Final Installation

Once everything is working, prepare for permanent installation:

### Enclosure Installation

1. **Mount components** in weather-appropriate enclosure
2. **Secure all connections** with hot glue or cable ties
3. **Add strain relief** to external cables
4. **Seal openings** appropriate for installation location

### Mounting Considerations

1. **Camera positioning:**
   - Clear view of monitored area
   - Protected from direct sunlight
   - Suitable height (7-8 feet recommended)

2. **PIR sensor angle:**
   - Adjusted for detection zone
   - Avoid heat sources in field of view
   - Optimal sensitivity for environment

3. **Power availability:**
   - Proximity to power outlet
   - Cable routing
   - Protection from elements

### Final Configuration

1. **Adjust motion sensitivity** for environment
2. **Set appropriate cooldown** period
3. **Configure video resolution** for available bandwidth
4. **Document final settings** for future reference

## Step 9: System Verification

After installation, perform a final verification:

### Full System Test

1. **Verify power supplies** are stable
2. **Check all connections** are secure
3. **Test motion detection** in installed location
4. **Verify WiFi connectivity** at installation site
5. **Confirm SMS sending** works from final location

### Performance Metrics

Verify system meets these performance targets:
- **Boot time:** Under 15 seconds
- **Motion response:** Under 3 seconds
- **SMS delivery:** Under 30 seconds
- **Stream quality:** Smooth with minimal lag
- **Alert reliability:** 100% detection of test events

## Maintenance and Updates

### Regular Maintenance

Establish a maintenance schedule:
- **Weekly:** Check system status and connectivity
- **Monthly:** Verify SD card space and management
- **Quarterly:** Clean camera lens and enclosure

### Updates

1. **Firmware updates:**
   - Check for new firmware releases
   - Follow update procedure in `docs/setup/firmware-upload.md`
   - Document any configuration changes

2. **App updates:**
   - Install new APK when available
   - Reconfigure settings if needed
   - Test functionality after updates

## Troubleshooting

If you encounter issues during setup:

1. **Check power supplies first**
2. **Verify all connections** against wiring diagram
3. **Test components individually** if system not working
4. **Consult `docs/troubleshooting/common-issues.md`** for solutions
5. **Monitor Serial output** for error messages

### Most Common Setup Issues

1. **ESP32 won't connect to WiFi:**
   - Verify WiFi name and password
   - Ensure 2.4GHz network (ESP32 doesn't support 5GHz)
   - Check signal strength at installation location

2. **Camera not working:**
   - Verify PSRAM is enabled in Arduino IDE
   - Check camera ribbon cable connection
   - Test with example camera code

3. **SIM800L not sending SMS:**
   - Verify exact 4.0V power supply
   - Check SIM card is activated
   - Verify cellular signal strength
   - Test AT commands directly

4. **Android app can't connect:**
   - Ensure phone and ESP32 on same network
   - Verify correct IP address
   - Check for network restrictions or firewall issues

## Configuration Reference

### Default GPIO Assignments

```
GPIO 13: PIR Motion Sensor (Input)
GPIO 14: Buzzer Control (Output)
GPIO 16: SIM800L RX (Connect to TX of SIM800L)
GPIO 17: SIM800L TX (Connect to RX of SIM800L)
GPIO 4: Built-in Flash LED (Output)
```

### Default Network Settings

```
Web Server Port: 80
WebSocket Port: 81
Static IP: None (uses DHCP)
```

### Default System Parameters

```
Motion Cooldown: 30 seconds
Photos Per Event: 30
Photo Interval: 1 second
Photo Quality: 10 (Range 0-63, lower is better)
Photo Resolution: UXGA (1600x1200)
```

Congratulations! Your SecuriCam system should now be fully operational. If you encounter any issues, consult the troubleshooting guides or check for error messages in the Serial Monitor.

---
*First-Time Setup Guide Version: 1.0*  
*Part of SecuriCam ESP32 Security System Documentation*  
*Next: Operation Manual for Day-to-Day Usage*
