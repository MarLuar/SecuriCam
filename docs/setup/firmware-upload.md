# ESP32-CAM Firmware Upload Guide

This guide provides detailed instructions for uploading the SecuriCam firmware to your ESP32-CAM module. Follow these steps carefully to ensure successful programming.

## Prerequisites

Before starting, ensure you have:
- Arduino IDE installed with ESP32 board support
- All required libraries installed
- ESP32-CAM hardware properly wired for programming
- USB-to-Serial adapter connected to computer
- SecuriCam firmware code ready

## Programming Mode Setup

### Hardware Connection for Programming

The ESP32-CAM requires specific connections to enter programming mode:

```
USB-to-Serial Adapter → ESP32-CAM
GND                  → GND
5V                   → VCC (5V)
TX                   → RX (GPIO 3/U0R)
RX                   → TX (GPIO 1/U0T)
                     → GPIO 0 → GND (CRITICAL for programming)
```

**Important:** GPIO 0 must be connected to GND during firmware upload to enter programming mode.

### Step-by-Step Wiring

1. **Power Off:** Ensure all power is disconnected
2. **Connect Power:**
   - USB adapter GND to ESP32-CAM GND
   - USB adapter 5V to ESP32-CAM VCC
3. **Connect Data Lines:**
   - USB adapter TX to ESP32-CAM RX (GPIO 3)
   - USB adapter RX to ESP32-CAM TX (GPIO 1)
4. **Enable Programming Mode:**
   - Connect ESP32-CAM GPIO 0 to GND using jumper wire
5. **Connect USB:** Plug USB adapter into computer

## Arduino IDE Configuration

### Board Settings

Configure Arduino IDE with these exact settings:

- **Board:** "AI Thinker ESP32-CAM"
- **Upload Speed:** 115200
- **Flash Frequency:** 40MHz
- **Flash Mode:** DIO
- **Partition Scheme:** "Huge APP (3MB No OTA/1MB SPIFFS)"
- **Core Debug Level:** "None"
- **PSRAM:** "Enabled" (CRITICAL for camera operation)

### Port Selection

1. **Windows:** Look for COM port (COM3, COM4, etc.)
2. **macOS:** Look for /dev/cu.usbserial-* or /dev/cu.SLAB_USBtoUART
3. **Linux:** Look for /dev/ttyUSB0 or /dev/ttyACM0

If no port appears, check USB drivers for your adapter.

## Firmware Code Setup

### Required Libraries

Install these libraries in Arduino IDE Library Manager:

```
ESP32Servo
ArduinoJson
WebSocketsServer
AsyncTCP
ESPAsyncWebServer
```

### Configuration Parameters

Before uploading, modify these parameters in the firmware code:

```cpp
// WiFi Configuration (modify these)
const char* ssid = "YOUR_WIFI_NAME";
const char* password = "YOUR_WIFI_PASSWORD";

// System Configuration
const char* system_name = "SecuriCam_01";
const int motion_cooldown = 30000;  // 30 seconds
const int photos_per_event = 30;

// Pin Assignments (verify these match your wiring)
#define PIR_PIN 13
#define BUZZER_PIN 14
#define SIM_RX_PIN 17
#define SIM_TX_PIN 16
```

## Upload Process

### Step 1: Prepare for Upload

1. **Open firmware code** in Arduino IDE
2. **Verify board settings** are correct
3. **Select correct COM port**
4. **Ensure GPIO 0 connected to GND**

### Step 2: Compile Code

1. Click **Verify** button (checkmark icon)
2. Wait for compilation to complete
3. Check for any error messages
4. Note the compiled size (should be under 1.5MB)

### Step 3: Upload Firmware

1. **Click Upload** button (arrow icon)
2. **Immediately press and hold RST button** on ESP32-CAM (if available)
3. **Look for "Connecting..." message**
4. **Release RST button** when upload progress appears

**Expected Upload Sequence:**
```
Connecting........_____.....
Writing at 0x00001000... (6 %)
Writing at 0x00004000... (12 %)
...
Writing at 0x00100000... (100 %)
Hash of data verified.

Leaving...
Hard resetting via RTS pin...
```

### Step 4: Exit Programming Mode

After successful upload:
1. **Disconnect GPIO 0 from GND** (remove jumper wire)
2. **Press RST button** or power cycle ESP32-CAM
3. **Open Serial Monitor** (115200 baud)
4. **Verify normal boot sequence**

## Verification and Testing

### Serial Monitor Output

After successful upload and reset, Serial Monitor should show:

```
================================
SecuriCam System Starting
================================
Camera initializing...
Camera init: OK
SD Card mounting...
SD Card: OK
WiFi connecting to: YOUR_WIFI_NAME
WiFi connected! IP: 192.168.1.xxx
WebServer started on port 80
WebSocket server started on port 81
System ready for operation
================================
```

### Basic Function Test

1. **WiFi Connection:** Verify IP address is assigned
2. **Camera Test:** Access http://[IP_ADDRESS] in browser
3. **Motion Test:** Wave hand in front of PIR sensor
4. **Serial Output:** Check for motion detection messages

## Troubleshooting Upload Issues

### "Failed to connect to ESP32" Error

**Causes and Solutions:**
1. **GPIO 0 not grounded:** Ensure GPIO 0 connected to GND during upload
2. **Wrong COM port:** Select correct port in Tools menu
3. **TX/RX swapped:** Verify TX→RX, RX→TX connections
4. **Power issues:** Check 5V supply and connections
5. **USB driver issues:** Install proper drivers for USB adapter

### "Brownout detector was triggered" Error

**Causes and Solutions:**
1. **Insufficient power:** Use 5V 2A power supply
2. **Voltage drop:** Use shorter, thicker power wires
3. **Capacitor needed:** Add 1000µF capacitor near ESP32-CAM

### Upload Succeeds but Device Won't Boot

**Causes and Solutions:**
1. **PSRAM not enabled:** Check Arduino IDE PSRAM setting
2. **GPIO 0 still grounded:** Remove GPIO 0 to GND connection
3. **Partition scheme:** Use "Huge APP" partition scheme
4. **Code issues:** Check for infinite loops or memory issues

### Partial Upload or Corruption

**Causes and Solutions:**
1. **Lower upload speed:** Try 921600 or 460800 baud
2. **USB cable quality:** Use high-quality, short USB cable
3. **Port conflicts:** Close other serial applications
4. **Timing issues:** Hold RST longer during upload start

## Advanced Upload Options

### Using esptool.py (Alternative Method)

For advanced users, direct esptool.py usage:

```bash
# Erase flash
esptool.py --chip esp32 --port COM3 erase_flash

# Upload firmware binary
esptool.py --chip esp32 --port COM3 --baud 921600 write_flash -z 0x1000 firmware.bin
```

### OTA Updates (After Initial Upload)

Once system is running, firmware can be updated over WiFi:

1. **Build firmware binary** in Arduino IDE
2. **Access web interface:** http://[ESP32_IP]/update
3. **Upload binary file** through web interface
4. **System will reboot** with new firmware

## Best Practices

### Before Each Upload

1. **Backup current settings** if system was working
2. **Test code compilation** before connecting hardware
3. **Verify all connections** with multimeter if possible
4. **Close other applications** using serial ports

### After Upload

1. **Test basic functions** before closing programming setup
2. **Document any configuration changes** made
3. **Verify system performance** meets requirements
4. **Keep backup firmware** that works

### Development Workflow

1. **Make small changes** and test frequently
2. **Use version control** for firmware code
3. **Document pin assignments** and configuration changes
4. **Test on breadboard** before permanent installation

## Firmware Updates

### When to Update

- **Bug fixes:** Critical issues affecting operation
- **New features:** Additional sensors or capabilities
- **Security updates:** Network or system vulnerabilities
- **Performance improvements:** Optimization updates

### Update Procedure

1. **Test new firmware** on development setup first
2. **Backup current configuration** settings
3. **Note current system behavior** for comparison
4. **Upload new firmware** following standard procedure
5. **Verify all functions** work as expected
6. **Update documentation** if features changed

## Multiple ESP32-CAM Programming

### Managing Multiple Devices

For multiple camera setup:

1. **Program each device individually**
2. **Modify system_name** for each device
3. **Document IP addresses** and locations
4. **Test each device** before installation
5. **Maintain firmware versions** consistently

### Configuration Management

```cpp
// Device-specific configuration
#ifdef CAMERA_FRONT_DOOR
  const char* system_name = "SecuriCam_Front";
  const char* location = "Front Door";
#elif CAMERA_BACK_YARD
  const char* system_name = "SecuriCam_Back";
  const char* location = "Back Yard";
#endif
```

## Safety and Precautions

### Electrical Safety

- **Always disconnect power** when changing connections
- **Verify voltages** with multimeter before connecting
- **Use proper ESD precautions** when handling modules
- **Don't exceed current ratings** of components

### Data Safety

- **Backup firmware** before making changes
- **Test thoroughly** before deployment
- **Keep programming setup** available for future updates
- **Document all modifications** for future reference

## Support and Resources

### Official Documentation

- ESP32-CAM datasheet and specifications
- Arduino ESP32 core documentation
- ESP32 programming guides

### Community Resources

- Arduino forums ESP32 section
- ESP32 community documentation
- GitHub repositories and examples

### Debugging Tools

- **Serial Monitor:** Basic debugging and status messages
- **Logic Analyzer:** For advanced signal debugging
- **Multimeter:** Power and connection verification
- **Oscilloscope:** Timing and signal analysis

This firmware upload guide provides the foundation for successfully programming your ESP32-CAM with the SecuriCam firmware. Take your time with each step and verify connections before proceeding.

---
*Firmware Upload Guide Version: 1.0*  
*Part of SecuriCam ESP32 Security System Documentation*  
*Next: System Testing and Configuration*
