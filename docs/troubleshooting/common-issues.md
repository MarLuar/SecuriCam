# Common Issues & Solutions

This guide covers the most frequent problems you'll encounter with your SecuriCam system and provides step-by-step solutions. Most issues can be resolved quickly with the right approach!

## How to Use This Guide

1. **Find your problem** in the table of contents
2. **Follow the diagnostic steps** to identify the root cause  
3. **Apply the solution** with detailed instructions
4. **Test the fix** to confirm it works
5. **Document any changes** for future reference

**Pro Tip:** Most problems fall into categories: Power, Wiring, Software, or Network. Start with the basics!

## Quick Problem Identifier

| Symptom | Most Likely Cause | Quick Check |
|---------|------------------|-------------|
| ESP32 won't turn on | Power supply issue | Check 5V with multimeter |
| No camera image | PSRAM not enabled | Check Arduino IDE settings |
| Motion detection not working | PIR sensor wiring | Test PIR output with multimeter |
| SMS not sending | SIM800L power/setup | Check 4V supply and LED status |
| App can't connect | WiFi configuration | Verify ESP32 IP address |
| Random resets | Insufficient power | Use 2A power supply |
| SD card errors | Wrong format | Format as FAT32 |

## Power Supply Problems

### Problem: ESP32-CAM Won't Start

**Symptoms:**
- No LED activity on ESP32-CAM
- Serial monitor shows nothing
- System appears completely dead

**Diagnostic Steps:**
1. **Check power supply voltage:**
   ```
   Use multimeter to measure power supply output
   Should read 4.8V to 5.2V with no load
   Voltage should not drop below 4.5V under load
   ```

2. **Test current capacity:**
   ```
   ESP32-CAM needs 300-500mA minimum
   Peak usage can reach 800mA during WiFi transmission
   Many phone chargers are insufficient
   ```

3. **Check connections:**
   ```
   Verify VCC pin has 5V
   Verify GND connections are solid
   Look for loose wires or cold solder joints
   ```

**Solutions:**

**Use proper power supply:**
- Minimum 5V 1A, recommended 5V 2A
- Use quality wall adapter, not computer USB
- Add large capacitor (1000μF) near ESP32 for current spikes

**Check wiring:**
- Ensure all ground connections are common
- Use thicker wires (22 AWG minimum) for power
- Keep power wires short to reduce voltage drop

**Test with minimal setup:**
- Disconnect all peripherals except ESP32-CAM
- Upload simple blink program to test basic operation
- Add components one by one to isolate problems

---

### Problem: System Randomly Resets

**Symptoms:**
- ESP32 restarts unexpectedly
- "Brownout detector was triggered" messages
- System works but periodically fails

**Diagnostic Steps:**
1. **Monitor serial output for reset cause:**
   ```
   Look for messages like:
   "Brownout detector was triggered"
   "Guru Meditation Error"
   "CPU 0 panic'ed"
   ```

2. **Measure voltage under load:**
   ```
   Check voltage during WiFi transmission
   Should not drop below 4.5V
   Use oscilloscope if available to see voltage dips
   ```

**Solutions:**

**Upgrade power supply:**
- Use 5V 2A or higher capacity supply
- Add large electrolytic capacitor (1000-2200μF) near ESP32
- Use shorter, thicker power wires

**Reduce power consumption:**
- Lower WiFi transmission power in code
- Reduce camera resolution temporarily
- Disable Bluetooth if not needed

---

## SIM800L SMS Problems

### Problem: SMS Messages Not Sending

**Symptoms:**
- No SMS received despite motion detection
- SIM800L LED not blinking correctly
- Serial shows SIM800L errors

**Diagnostic Steps:**
1. **Check SIM800L power supply:**
   ```bash
   Critical: Must be 4.0V (not 3.3V or 5V)
   Measure with multimeter: 3.8V to 4.2V acceptable
   Current capacity: minimum 500mA, recommend 1A
   ```

2. **Check LED status patterns:**
   ```
   Fast blinking (1 per second): Searching for network
   Slow blinking (3 second interval): Connected to network
   Off: No power or module failure
   Solid on: SIM card problem
   ```

3. **Test SIM card:**
   ```
   Insert SIM into regular phone first
   Verify SMS capability and account balance
   Check that SIM is not PIN-locked
   Ensure SIM card is active and in good standing
   ```

**Solutions:**

**Fix power supply:**
```
Option 1: Use LM2596 buck converter
- Input: 5V from main supply
- Output: Adjust to exactly 4.0V
- Test with multimeter before connecting

Option 2: Use AMS1117-4.0 regulator  
- Fixed 4V output
- Add input/output capacitors per datasheet
```

**Check wiring:**
```
SIM800L → ESP32-CAM
VCC     → 4V supply (NOT ESP32 power)
GND     → Common ground
TX      → GPIO 17
RX      → GPIO 16
```

**Test with AT commands:**
Upload this test code to verify SIM800L communication:
```cpp
void setup() {
  Serial.begin(115200);
  Serial2.begin(9600, SERIAL_8N1, 17, 16); // RX, TX
  delay(2000);
  
  // Test basic communication
  Serial2.println("AT");
  delay(1000);
  
  // Check network registration
  Serial2.println("AT+CREG?");
  delay(1000);
  
  // Check signal quality
  Serial2.println("AT+CSQ");
  delay(1000);
}

void loop() {
  if (Serial2.available()) {
    Serial.write(Serial2.read());
  }
  if (Serial.available()) {
    Serial2.write(Serial.read());
  }
}
```

Expected responses:
```
AT → OK
AT+CREG? → +CREG: 0,1 (registered on home network)
AT+CSQ → +CSQ: 10-30,99 (signal strength)
```

---

### Problem: SIM800L Gets Network but SMS Fails

**Symptoms:**
- LED shows network connection (slow blink)
- AT commands work
- SMS sending commands return ERROR

**Solutions:**

**Check SMS center number:**
```cpp
// Add this to your code setup()
Serial2.println("AT+CSCA?"); // Check SMS center
delay(1000);

// If not set, configure (example for T-Mobile US):
Serial2.println("AT+CSCA=\"+12063130004\""); 
delay(1000);
```

**Test SMS format:**
```cpp
// Use this sequence for reliable SMS:
Serial2.println("AT+CMGF=1"); // Text mode
delay(1000);
Serial2.println("AT+CMGS=\"+1234567890\""); // Replace with your number
delay(1000);
Serial2.print("Test message from SecuriCam");
delay(100);
Serial2.write(0x1A); // Send Ctrl+Z
delay(5000);
```

**Common SMS issues:**
- Phone number must include country code (+1 for US)
- Message length limited to 160 characters
- Some carriers block SMS from certain numbers
- Prepaid accounts need sufficient balance

---

## WiFi Connection Problems

### Problem: ESP32 Can't Connect to WiFi

**Symptoms:**
- "WiFi connection failed" in serial monitor
- ESP32 gets stuck in connection loop
- Can't access camera stream from phone

**Diagnostic Steps:**
1. **Check network compatibility:**
   ```
   ESP32 only supports 2.4GHz WiFi
   Check router settings - ensure 2.4GHz is enabled
   Many modern routers default to 5GHz only
   ```

2. **Verify credentials:**
   ```
   Double-check SSID (network name) - case sensitive
   Verify password - special characters can cause issues
   Ensure network is not hidden
   ```

3. **Test signal strength:**
   ```
   Use phone to check WiFi signal at ESP32 location
   Move ESP32 closer to router for testing
   Check for interference from other devices
   ```

**Solutions:**

**Configure router for ESP32:**
- Enable 2.4GHz band (disable band steering if needed)
- Use WPA2 security (avoid WEP, WPA3 may not work)
- Set channel to 1, 6, or 11 (avoid auto-channel)
- Disable MAC filtering temporarily

**Update WiFi credentials in code:**
```cpp
// In your ESP32 code:
const char* ssid = "YourNetworkName";      // Exact case match
const char* password = "YourPassword";     // Check special characters
```

**Add debugging to WiFi connection:**
```cpp
WiFi.begin(ssid, password);
Serial.print("Connecting to WiFi");

int attempts = 0;
while (WiFi.status() != WL_CONNECTED && attempts < 20) {
  delay(500);
  Serial.print(".");
  attempts++;
  
  if (attempts == 10) {
    Serial.println();
    Serial.print("WiFi Status: ");
    Serial.println(WiFi.status());
    // Status codes: 0=IDLE, 1=NO_SSID, 3=CONNECTED, 4=FAILED, 6=DISCONNECTED
  }
}

if (WiFi.status() == WL_CONNECTED) {
  Serial.println();
  Serial.print("Connected! IP address: ");
  Serial.println(WiFi.localIP());
} else {
  Serial.println();
  Serial.println("WiFi connection failed!");
}
```

---

### Problem: WiFi Connects but App Can't Access Camera

**Symptoms:**
- ESP32 shows "WiFi connected" with IP address
- Android app shows "Connection failed"
- Can't access camera stream in browser

**Diagnostic Steps:**
1. **Find ESP32 IP address:**
   ```
   Check serial monitor for IP address when ESP32 connects
   Should show something like "192.168.1.xxx"
   Write down this IP address
   ```

2. **Test from computer browser:**
   ```
   Open web browser on same WiFi network
   Go to: http://[ESP32_IP_ADDRESS]
   Should see camera stream interface
   ```

3. **Check firewall/network:**
   ```
   Ensure devices can communicate on local network
   Some routers have "AP Isolation" that blocks device communication
   Try from different device on same network
   ```

**Solutions:**

**Verify IP address in Android app:**
- Enter exact IP address shown in ESP32 serial monitor
- Don't use http:// prefix in app (just the numbers)
- Example: 192.168.1.105 (not http://192.168.1.105)

**Check router settings:**
- Disable AP isolation (also called "Wireless Isolation")
- Ensure devices can ping each other
- Try connecting both devices to main router (not guest network)

**Test with browser first:**
- On phone browser, go to http://[ESP32_IP]
- If browser works but app doesn't, it's an app issue
- If neither works, it's a network/ESP32 issue

---

## Camera Problems

### Problem: Camera Shows Black Screen or No Image

**Symptoms:**
- Camera stream loads but shows black screen
- "Camera init failed" error messages
- Stream shows previous frame stuck

**Diagnostic Steps:**
1. **Check PSRAM setting:**
   ```
   In Arduino IDE: Tools → PSRAM → "Enabled"
   This is critical for camera operation
   Re-upload firmware after changing this setting
   ```

2. **Verify camera connection:**
   ```
   Camera ribbon cable must be firmly connected
   Cable has specific orientation - connector side faces down
   Check for damage to ribbon cable
   ```

**Solutions:**

**Enable PSRAM:**
- Arduino IDE → Tools → PSRAM → Enabled
- Upload code again after changing this setting
- PSRAM is required for camera buffer memory

**Reset camera module:**
```cpp
// Add this to setup() before camera init:
pinMode(32, OUTPUT); // Reset pin  
digitalWrite(32, LOW);
delay(100);
digitalWrite(32, HIGH);
delay(100);
```

**Lower camera resolution:**
```cpp
// In camera config:
config.frame_size = FRAMESIZE_SVGA;  // Instead of UXGA
config.pixel_format = PIXFORMAT_JPEG;
config.jpeg_quality = 12; // Lower number = better quality
```

---

### Problem: Camera Image Quality Poor

**Symptoms:**
- Blurry or pixelated images
- Very dark or very bright images
- Images have wrong colors

**Solutions:**

**Adjust image settings:**
```cpp
// Add after camera initialization:
sensor_t * s = esp_camera_sensor_get();
s->set_brightness(s, 0);     // -2 to 2
s->set_contrast(s, 0);       // -2 to 2
s->set_saturation(s, 0);     // -2 to 2
s->set_special_effect(s, 0); // 0-6
s->set_whitebal(s, 1);       // 0 = disable , 1 = enable
s->set_awb_gain(s, 1);       // 0 = disable , 1 = enable
s->set_wb_mode(s, 0);        // 0-4
s->set_exposure_ctrl(s, 1);  // 0 = disable , 1 = enable
s->set_aec2(s, 0);           // 0 = disable , 1 = enable
s->set_ae_level(s, 0);       // -2 to 2
s->set_aec_value(s, 300);    // 0-1200
s->set_gain_ctrl(s, 1);      // 0 = disable , 1 = enable
s->set_agc_gain(s, 0);       // 0-30
s->set_gainceiling(s, (gainceiling_t)0); // 0-6
s->set_bpc(s, 0);            // 0 = disable , 1 = enable
s->set_wpc(s, 1);            // 0 = disable , 1 = enable
s->set_raw_gma(s, 1);        // 0 = disable , 1 = enable
s->set_lenc(s, 1);           // 0 = disable , 1 = enable
s->set_hmirror(s, 0);        // 0 = disable , 1 = enable
s->set_vflip(s, 0);          // 0 = disable , 1 = enable
s->set_dcw(s, 1);            // 0 = disable , 1 = enable
s->set_colorbar(s, 0);       // 0 = disable , 1 = enable
```

---

## Motion Detection Issues

### Problem: PIR Sensor Not Detecting Motion

**Symptoms:**
- No motion alerts despite movement
- Serial monitor shows no PIR triggers
- System seems to ignore motion sensor

**Diagnostic Steps:**
1. **Test PIR sensor output:**
   ```
   Use multimeter to measure PIR OUT pin
   Should be 0V normally, 3.3V when motion detected
   Allow 1-2 minutes after power-on for calibration
   ```

2. **Check sensitivity adjustment:**
   ```
   PIR sensor has two potentiometers
   Left pot: Sensitivity (how much motion needed)
   Right pot: Time delay (how long output stays high)
   Turn clockwise to increase
   ```

**Solutions:**

**Verify wiring:**
```
PIR Sensor → ESP32-CAM
VCC        → 5V
GND        → GND
OUT        → GPIO 13
```

**Test with simple code:**
```cpp
void setup() {
  Serial.begin(115200);
  pinMode(13, INPUT);
  Serial.println("PIR Test Starting...");
  Serial.println("Wait 1 minute for calibration");
  delay(60000);
  Serial.println("Ready - wave hand in front of sensor");
}

void loop() {
  int pirValue = digitalRead(13);
  if (pirValue == HIGH) {
    Serial.println("MOTION DETECTED!");
    delay(1000);
  }
  delay(100);
}
```

**Adjust PIR settings:**
- Sensitivity pot: Start at middle position, adjust as needed
- Time delay pot: Set to minimum for testing
- Wait 1-2 minutes after power-on before testing

---

### Problem: False Motion Detection

**Symptoms:**
- System triggers without visible motion
- Constant motion alerts
- PIR sensor seems overly sensitive

**Solutions:**

**Reduce PIR sensitivity:**
- Turn sensitivity potentiometer counter-clockwise
- Position sensor away from heat sources
- Ensure sensor is stable (not vibrating)

**Add software filtering:**
```cpp
// Add this to reduce false positives:
bool motionDetected = false;
unsigned long lastMotionTime = 0;
const unsigned long motionCooldown = 30000; // 30 seconds

void checkMotion() {
  if (digitalRead(13) == HIGH) {
    if (millis() - lastMotionTime > motionCooldown) {
      motionDetected = true;
      lastMotionTime = millis();
      Serial.println("Valid motion detected");
    }
  }
}
```

---

## SD Card Problems

### Problem: SD Card Not Recognized

**Symptoms:**
- "SD card mount failed" error
- No photos saved during motion events
- System can't access SD card

**Diagnostic Steps:**
1. **Check SD card format:**
   ```
   Must be formatted as FAT32
   Not NTFS, exFAT, or other formats
   Maximum size: 32GB (ESP32 limitation)
   ```

2. **Test SD card in computer:**
   ```
   Insert SD card in computer
   Format as FAT32 if needed
   Create test file to verify read/write
   ```

**Solutions:**

**Format SD card correctly:**
1. Insert SD card in computer
2. Right-click → Format
3. File system: FAT32
4. Allocation unit size: Default
5. Volume label: (optional name)
6. Quick format: Checked
7. Click Start

**Check card compatibility:**
- Use Class 10 or better SD card
- Avoid very old or very new card types
- Try different brand if problems persist

**Test with minimal code:**
```cpp
#include "SD_MMC.h"

void setup() {
  Serial.begin(115200);
  
  if (!SD_MMC.begin()) {
    Serial.println("SD Card Mount Failed");
    return;
  }
  
  uint8_t cardType = SD_MMC.cardType();
  if (cardType == CARD_NONE) {
    Serial.println("No SD card attached");
    return;
  }
  
  Serial.println("SD Card initialized successfully");
  Serial.printf("SD Card Size: %lluMB\n", SD_MMC.cardSize() / (1024 * 1024));
}

void loop() {
  // Empty
}
```

---

## Android App Issues

### Problem: App Can't Connect to ESP32

**Symptoms:**
- "Connection failed" message in app
- App shows "Connecting..." indefinitely  
- Camera stream doesn't load

**Solutions:**

**Verify network connection:**
- Ensure phone and ESP32 on same WiFi network
- Check ESP32 IP address in serial monitor
- Try accessing IP address in phone browser first

**Check app settings:**
- Enter IP address without http:// (just numbers)
- Example: 192.168.1.105
- Ensure port number is correct (usually 80)

**Reset app data:**
- Android Settings → Apps → SecuriCam
- Storage → Clear Data
- Restart app and reconfigure

---

### Problem: Motion Alerts Not Received

**Symptoms:**
- Motion detection works (visible in logs)
- No notification on phone
- App doesn't show motion events

**Solutions:**

**Check WebSocket connection:**
- App must stay connected for real-time alerts
- Some phones aggressively close background apps
- Keep app in foreground during testing

**Verify notification permissions:**
- Android Settings → Apps → SecuriCam → Permissions
- Enable all requested permissions
- Check notification settings for app

---

## General Debugging Tips

### Serial Monitor Debugging

Always use Serial Monitor to diagnose issues:

```cpp
Serial.begin(115200);
Serial.println("System starting...");

// Add debug prints throughout your code:
Serial.print("WiFi connecting to: ");
Serial.println(ssid);

Serial.print("Camera init result: ");
Serial.println(camera_init_result);

Serial.print("PIR sensor value: ");
Serial.println(digitalRead(13));
```

### Systematic Troubleshooting Approach

1. **Start Simple:** Test each component individually
2. **Check Power:** Verify all voltages with multimeter
3. **Verify Wiring:** Double-check every connection
4. **Test Software:** Use minimal test code for each function
5. **Add Complexity:** Combine components one at a time
6. **Document Changes:** Keep notes on what fixes work

### When to Ask for Help

If you've tried these solutions and still have problems:

1. **Document your setup:** Take photos of wiring
2. **Record error messages:** Copy exact text from Serial Monitor
3. **List what you've tried:** Include all troubleshooting steps
4. **Check component specifications:** Verify part numbers and ratings

Most issues are solved by careful attention to power supplies, correct wiring, and proper software configuration. Take your time, be methodical, and don't hesitate to start over with a minimal working setup if needed!

---
*Troubleshooting Guide Version: 1.0*  
*Part of SecuriCam ESP32 Security System Documentation*  
*For additional help: See Hardware Debug Guide and Software Debug Guide*
