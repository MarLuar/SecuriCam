# Technical Specifications

This document provides detailed technical specifications, API documentation, and advanced configuration options for the SecuriCam ESP32 Security System. This is intended for developers, advanced users, and those who want to modify or extend the system.

## System Architecture Overview

### High-Level Block Diagram

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Android App   │    │   ESP32-CAM     │    │   External      │
│                 │    │                 │    │   Services      │
│ - UI/UX         │◄──►│ - WiFi Server   │◄──►│ - GSM Network   │
│ - WebSocket     │    │ - Camera        │    │ - Internet      │
│ - HTTP Client   │    │ - Motion Det.   │    │                 │
│ - Notifications │    │ - SMS Control   │    │                 │
└─────────────────┘    │ - SD Storage    │    └─────────────────┘
                       │ - WebSocket     │    
                       └─────────────────┘    
                              │
                    ┌─────────┼─────────┐
                    │         │         │
            ┌───────▼───┐ ┌───▼───┐ ┌───▼────┐
            │PIR Sensor│ │Buzzer │ │SIM800L │
            │HC-SR501  │ │5V     │ │GSM     │
            └──────────┘ └───────┘ └────────┘
```

### Communication Protocols

| Component | Protocol | Baudrate | Purpose |
|-----------|----------|----------|---------|
| ESP32 ↔ Android | HTTP/WebSocket | N/A | Camera stream, control |
| ESP32 ↔ SIM800L | UART | 9600 | SMS commands |
| ESP32 ↔ PIR | Digital GPIO | N/A | Motion detection |
| ESP32 ↔ SD Card | SPI | 25MHz | Photo storage |
| ESP32 ↔ Buzzer | Digital GPIO | N/A | Alarm activation |

## Hardware Specifications

### ESP32-CAM Module

**Microcontroller:**
- **Chip:** ESP32-S (Xtensa dual-core 32-bit LX6)
- **Clock Speed:** 240MHz (adjustable)
- **RAM:** 520KB SRAM + 4MB PSRAM
- **Flash:** 4MB (3MB available for code)
- **Operating Voltage:** 3.0V to 3.6V (5V input via regulator)

**Camera Module:**
- **Sensor:** OV2640 (2 Megapixel)
- **Resolution:** Up to UXGA (1600×1200)
- **Formats:** JPEG, RGB565, YUV422
- **Frame Rate:** 25fps at VGA, 10fps at UXGA
- **Interface:** DVP (Digital Video Port)

**Connectivity:**
- **WiFi:** 802.11 b/g/n (2.4GHz only)
- **Bluetooth:** v4.2 BR/EDR and BLE
- **Antenna:** Built-in PCB antenna + external connector

**GPIO Specifications:**
```
Available Pins for SecuriCam:
GPIO 13: PIR Sensor Input (3.3V logic)
GPIO 14: Buzzer Output (3.3V, max 20mA)
GPIO 16: SIM800L RX (3.3V UART)
GPIO 17: SIM800L TX (3.3V UART)

Reserved/Used Pins:
GPIO 0: Boot mode selection (programming)
GPIO 1: UART0 TX (Serial debugging)
GPIO 3: UART0 RX (Serial debugging)
GPIO 4: Flash LED
GPIO 12-15: SD Card interface
GPIO 2,5,18,19,21,22,26,27: Camera interface
```

### PIR Motion Sensor (HC-SR501)

**Detection Specifications:**
- **Range:** 3-7 meters (adjustable)
- **Angle:** 120° detection cone
- **Response Time:** 0.3-1.5 seconds
- **Output:** Digital HIGH (3.3V) when motion detected

**Power Requirements:**
- **Voltage:** 5V to 12V DC
- **Current:** 65mA typical, 80mA maximum
- **Standby Current:** <60µA

**Environmental:**
- **Operating Temperature:** -20°C to +60°C
- **Humidity:** <95% RH (non-condensing)
- **Detection Method:** Passive infrared (heat change)

### SIM800L GSM Module

**Cellular Specifications:**
- **Bands:** GSM 850/900/1800/1900MHz
- **Standards:** GSM Phase 2/2+ compatible
- **Class:** Class 4 (2W at 850/900MHz), Class 1 (1W at 1800/1900MHz)
- **Sensitivity:** -107dBm

**Communication:**
- **Data Rate:** Up to 85.6kbps
- **SMS:** Text and PDU mode
- **Voice:** Full duplex capability
- **AT Commands:** Standard 3GPP TS 27.007

**Power Requirements (Critical):**
- **Voltage:** 3.4V to 4.4V DC (4.0V optimal)
- **Current:** 300mA active, 1.5mA sleep
- **Peak Current:** 2A during transmission bursts
- **Power Supply:** Must be stable, low ripple

**Physical Interface:**
```
Pin Configuration:
VCC: 4.0V power input
GND: Ground reference
RX: UART receive (connect to ESP32 TX)
TX: UART transmit (connect to ESP32 RX)
RST: Reset pin (optional)
```

### Power Supply Requirements

**ESP32-CAM Power:**
- **Input Voltage:** 5V ± 5% DC
- **Current Consumption:**
  - Idle: 150mA
  - WiFi Active: 300mA
  - Camera + WiFi: 450mA
  - Peak (transmission): 800mA
- **Power Supply Rating:** 5V 2A minimum

**SIM800L Power (Separate Supply Required):**
- **Input Voltage:** 4.0V ± 0.2V DC
- **Current Requirements:**
  - Standby: 1.5mA
  - GSM Search: 300mA
  - SMS Transmission: 2A peak (200ms bursts)
- **Power Supply Rating:** 4V 1A with 2A peak capability

**Total System Power:**
- **Continuous:** ~500mA at 5V + 300mA at 4V = 3.7W
- **Peak:** 800mA at 5V + 2A at 4V = 12W (brief spikes)

## Software Architecture

### ESP32 Firmware Structure

**Main Components:**
```cpp
// Core system modules
#include "esp_camera.h"          // Camera driver
#include "WiFi.h"               // WiFi connectivity  
#include "WebSocketsServer.h"   // Real-time communication
#include "ESPAsyncWebServer.h"  // HTTP server
#include "EEPROM.h"            // Settings storage
#include "SD_MMC.h"            // SD card interface

// Application modules
#include "motion_detection.h"   // PIR sensor handling
#include "sms_manager.h"       // SIM800L communication
#include "camera_manager.h"    // Photo capture/streaming
#include "settings_manager.h"  // Configuration management
```

**Memory Usage:**
- **Code Size:** ~1.2MB (40% of available flash)
- **RAM Usage:** ~180KB (35% of available RAM)
- **PSRAM Usage:** ~2MB for camera buffers
- **EEPROM:** 512 bytes for settings storage

**Task Structure:**
```cpp
// FreeRTOS task priorities and stack sizes
Task                Priority    Stack Size    Core
camera_task         3          8192 bytes    1
wifi_task           2          4096 bytes    0  
motion_task         4          2048 bytes    0
sms_task            1          4096 bytes    0
websocket_task      2          4096 bytes    1
```

### Android App Architecture

**Technology Stack:**
- **Language:** Java (Android SDK 21+)
- **Minimum Android:** 5.0 (API level 21)
- **Target Android:** 13 (API level 33)
- **Architecture:** MVVM (Model-View-ViewModel)

**Key Components:**
```java
// Main application classes
MainActivity.java           // Primary UI and camera display
SettingsActivity.java       // Configuration interface
MotionAlertService.java     // Background alert handling
WebSocketClient.java        // Real-time communication
HttpClient.java            // REST API communication
NotificationManager.java    // Push notification handling
```

**Memory Requirements:**
- **App Size:** ~25MB installed
- **RAM Usage:** 50-100MB typical, 150MB with video
- **Storage:** 10MB for logs and settings

## Network Protocols and APIs

### HTTP REST API Endpoints

The ESP32 serves a web interface with these endpoints:

#### Camera and Streaming
```http
GET /                          # Main camera interface
GET /capture                   # Take single photo
GET /stream                    # MJPEG video stream
POST /camera/settings          # Update camera parameters
GET /camera/status             # Camera health check
```

#### System Configuration
```http
GET /config                    # Get current settings
POST /config/wifi             # Update WiFi credentials
POST /config/sms              # Update phone numbers
POST /config/motion           # Motion detection settings
GET /status                   # System status
POST /restart                 # Restart ESP32
```

#### Motion Detection
```http
GET /motion/status            # Current motion state
POST /motion/sensitivity      # Adjust PIR sensitivity
GET /motion/history           # Recent motion events
POST /motion/test             # Trigger test motion
```

#### Storage Management
```http
GET /storage/info             # SD card space and status
GET /storage/photos           # List stored photos
GET /storage/download/{file}  # Download specific photo
DELETE /storage/clear         # Clear old photos
```

### WebSocket Real-Time Communication

**Connection Endpoint:**
```
ws://[ESP32_IP]:81/ws
```

**Message Format:**
```json
{
  "type": "message_type",
  "timestamp": 1692198345,
  "data": {
    // Message-specific data
  }
}
```

**Message Types:**

#### Motion Detection Alert
```json
{
  "type": "motion_detected",
  "timestamp": 1692198345,
  "data": {
    "sensor_id": "pir_001",
    "location": "front_door",
    "confidence": 95,
    "photos_captured": 30
  }
}
```

#### System Status Update
```json
{
  "type": "system_status",
  "timestamp": 1692198345,
  "data": {
    "wifi_connected": true,
    "gsm_connected": true,
    "sd_space_mb": 2048,
    "uptime_seconds": 86400,
    "memory_free_kb": 125
  }
}
```

#### User Decision Response
```json
{
  "type": "user_decision",
  "timestamp": 1692198345,
  "data": {
    "event_id": "motion_20240816_143022",
    "decision": "known_person", // or "unknown_person"
    "response_time_ms": 15000
  }
}
```

### SMS Protocol (AT Commands)

**SIM800L Communication:**
```cpp
// Basic AT command structure
Serial2.println("AT+COMMAND=parameter");
delay(wait_time);
String response = Serial2.readString();
```

**Key AT Commands Used:**
```
AT                     # Basic connectivity test
AT+CREG?              # Check network registration  
AT+CSQ                # Signal quality
AT+CMGF=1             # SMS text mode
AT+CMGS="+1234567890" # Send SMS to number
AT+CMGL="REC UNREAD"  # List unread messages
AT+CMGD=1,4           # Delete all messages
```

**SMS Message Format:**
```
SecuriCam Alert!
Motion detected at [timestamp]
Location: [system_name]
Decision needed: Check your phone app
- SecuriCam System
```

## Configuration Parameters

### Camera Settings

```cpp
camera_config_t config = {
  .pin_pwdn     = -1,           // Power down pin
  .pin_reset    = -1,           // Reset pin
  .pin_xclk     = 21,          // External clock
  .pin_sscb_sda = 26,          // I2C data
  .pin_sscb_scl = 27,          // I2C clock
  .pin_d7       = 35,          // Data pins
  .pin_d6       = 34,
  .pin_d5       = 39,
  .pin_d4       = 36,
  .pin_d3       = 19,
  .pin_d2       = 18,
  .pin_d1       = 5,
  .pin_d0       = 4,
  .pin_vsync    = 25,          // Vertical sync
  .pin_href     = 23,          // Horizontal reference
  .pin_pclk     = 22,          // Pixel clock
  .xclk_freq_hz = 20000000,    // External clock frequency
  .ledc_timer   = LEDC_TIMER_0,
  .ledc_channel = LEDC_CHANNEL_0,
  .pixel_format = PIXFORMAT_JPEG,
  .frame_size   = FRAMESIZE_UXGA,  // 1600x1200
  .jpeg_quality = 10,              // Lower = better quality
  .fb_count     = 2                // Frame buffers
};
```

**Adjustable Camera Parameters:**
```cpp
sensor_t * s = esp_camera_sensor_get();
s->set_brightness(s, 0);      // -2 to 2
s->set_contrast(s, 0);        // -2 to 2  
s->set_saturation(s, 0);      // -2 to 2
s->set_special_effect(s, 0);  // 0-6 (none, negative, etc.)
s->set_whitebal(s, 1);        // White balance enable
s->set_awb_gain(s, 1);        // Auto white balance gain
s->set_wb_mode(s, 0);         // White balance mode 0-4
s->set_exposure_ctrl(s, 1);   // Auto exposure enable
s->set_aec2(s, 0);           // Auto exposure algorithm
s->set_ae_level(s, 0);       // Auto exposure level -2 to 2
s->set_aec_value(s, 300);    // Manual exposure value 0-1200
s->set_gain_ctrl(s, 1);      // Auto gain enable
s->set_agc_gain(s, 0);       // Auto gain value 0-30
s->set_gainceiling(s, (gainceiling_t)0); // Gain ceiling 0-6
```

### WiFi Configuration

```cpp
// WiFi connection parameters
const char* default_ssid = "SecuriCam_Setup";
const char* default_password = "setup123456";
const int connection_timeout = 20000;  // 20 seconds
const int max_retry_attempts = 3;

// WiFi power management
WiFi.setSleep(false);  // Disable sleep for reliability
WiFi.setTxPower(WIFI_POWER_19_5dBm);  // Maximum power
```

### Motion Detection Settings

```cpp
// PIR sensor configuration
const int PIR_PIN = 13;
const int MOTION_COOLDOWN = 30000;     // 30 second cooldown
const int PHOTO_COUNT = 30;            // Photos per event
const int PHOTO_INTERVAL = 1000;       // 1 second between photos

// Motion detection timing
unsigned long last_motion_time = 0;
bool motion_detection_enabled = true;
int false_positive_threshold = 3;      // Consecutive readings
```

### SMS Configuration

```cpp
// SIM800L UART settings
const int SIM_RX_PIN = 17;
const int SIM_TX_PIN = 16;
const int SIM_BAUD = 9600;
const int SMS_TIMEOUT = 30000;         // 30 second timeout

// SMS message settings
const int MAX_SMS_LENGTH = 160;
const char* SMS_PREFIX = "SecuriCam Alert: ";
const int SMS_RETRY_COUNT = 3;
const int SMS_RETRY_DELAY = 5000;      // 5 seconds between retries
```

## Performance Specifications

### System Performance Metrics

**Boot and Initialization:**
- **Cold Boot Time:** 8-12 seconds
- **WiFi Connection:** 5-10 seconds
- **Camera Initialization:** 2-3 seconds
- **SIM800L Network Registration:** 15-30 seconds

**Operational Performance:**
- **Motion Detection Response:** <2 seconds
- **Photo Capture Time:** 500ms per photo
- **SMS Send Time:** 5-15 seconds
- **WebSocket Message Latency:** <100ms
- **HTTP Request Response:** <500ms

**Throughput and Capacity:**
- **Video Stream:** 5-15 fps (depending on resolution)
- **Photo Storage:** ~2,600 events per 8GB SD card
- **Concurrent Connections:** 4 HTTP, 8 WebSocket
- **Daily SMS Limit:** ~1000 (carrier dependent)

### Memory and Storage

**Flash Memory Usage:**
```
Partition               Size      Used      Available
app                     1.5MB     1.2MB     300KB
spiffs                  1.5MB     50KB      1.45MB  
otadata                 8KB       8KB       0KB
phy_init                4KB       4KB       0KB
nvs                     24KB      2KB       22KB
```

**RAM Usage Breakdown:**
```
Component               RAM Usage  Purpose
Arduino Core            45KB       Basic system functions
WiFi Stack             38KB       Network communication
Camera Driver          25KB       Image processing
WebSocket Server       15KB       Real-time communication  
Application Code       57KB       SecuriCam logic
Free Memory           ~125KB      Buffer and dynamic allocation
```

**SD Card Storage:**
```
File Structure:
/photos/
  /2024/
    /08/
      /16/
        motion_20240816_143022_001.jpg
        motion_20240816_143022_002.jpg
        ...
        motion_20240816_143022_030.jpg
  /config/
    settings.json
    event_log.txt
```

## Electrical Specifications

### Power Consumption Analysis

**ESP32-CAM Current Draw:**
```
State                   Current     Duration    Power
Boot Sequence          450mA       10s         22.5J
WiFi Connection        380mA       5s          9.5J  
Idle Monitoring        150mA       Continuous  0.75W
Camera Streaming       320mA       Variable    1.6W
Photo Capture          280mA       500ms/photo 0.7J
WiFi Transmission      650mA       100ms       0.325J
Peak Operation         800mA       Brief       4W
```

**SIM800L Current Draw:**
```
State                   Current     Duration    Power
Power On               2000mA      3s          24J
Network Search         300mA       15s         18J
Network Connected      30mA        Continuous  0.12W
SMS Transmission       2000mA      200ms       1.6J
Idle/Sleep            1.5mA       Continuous  0.006W
```

**Total System Power Budget:**
- **Standby:** 180mA at 5V + 30mA at 4V = 1.02W
- **Active:** 450mA at 5V + 300mA at 4V = 3.45W  
- **Peak:** 800mA at 5V + 2000mA at 4V = 12W

### GPIO Electrical Characteristics

```
ESP32 GPIO Specifications:
Maximum Voltage: 3.6V (5V tolerant on some pins)
Maximum Current: 20mA per pin, 200mA total
Logic High (VIH): >2.0V
Logic Low (VIL): <0.8V
Output High (VOH): >2.4V at 20mA
Output Low (VOL): <0.4V at 20mA
Input Impedance: >100kΩ
```

## Security Specifications

### Network Security

**WiFi Security:**
- **Encryption:** WPA2-PSK (AES-CCMP)
- **Authentication:** Pre-shared key (PSK)
- **Key Length:** 256-bit AES encryption
- **Protocol:** 802.11i standard

**HTTP Security:**
- **Protocol:** HTTP/1.1 (HTTPS not implemented)
- **Authentication:** Basic authentication optional
- **CORS:** Configured for local network access
- **Rate Limiting:** 10 requests/second per client

**WebSocket Security:**
- **Protocol:** WebSocket (ws://, not encrypted)
- **Origin Validation:** Local network only
- **Connection Limit:** 8 concurrent connections
- **Heartbeat:** 30-second ping/pong

### Data Privacy

**Local Data Storage:**
- **Photos:** Stored locally on SD card only
- **Settings:** Encrypted in EEPROM
- **Logs:** Local only, no cloud transmission
- **Network Traffic:** Local WiFi network only

**External Communications:**
- **SMS Only:** No internet data transmission
- **No Cloud Services:** All processing local
- **No Analytics:** No usage data collected
- **No Remote Access:** Local network access only

## Advanced Configuration

### Custom Firmware Modifications

**Adding New Sensors:**
```cpp
// Example: Adding temperature sensor
#include "DHT.h"
#define DHT_PIN 12
#define DHT_TYPE DHT22
DHT dht(DHT_PIN, DHT_TYPE);

void setup() {
  dht.begin();
  // Add to main setup routine
}

void loop() {
  float temp = dht.readTemperature();
  float humidity = dht.readHumidity();
  // Process sensor data
}
```

**Modifying Photo Capture:**
```cpp
// Custom photo burst settings
const int BURST_PHOTOS = 50;        // More photos per event
const int BURST_INTERVAL = 500;     // Faster capture rate
const int PHOTO_QUALITY = 8;        // Higher quality (larger files)

// Custom filename format
String generateFilename() {
  return String("/photos/") + 
         String(year()) + String(month()) + String(day()) + "/" +
         "motion_" + String(millis()) + ".jpg";
}
```

### Performance Tuning

**CPU Frequency Optimization:**
```cpp
// Set CPU frequency for power/performance balance
setCpuFrequencyMhz(240);  // Maximum performance
// setCpuFrequencyMhz(160);  // Balanced
// setCpuFrequencyMhz(80);   // Power saving
```

**Camera Buffer Optimization:**
```cpp
// Adjust frame buffer count for performance
config.fb_count = 2;      // Standard (smooth stream)
// config.fb_count = 1;   // Memory saving (choppy stream)  
// config.fb_count = 3;   // High performance (more memory)
```

**WiFi Power Optimization:**
```cpp
// Adjust WiFi power for range vs battery
WiFi.setTxPower(WIFI_POWER_19_5dBm);  // Maximum range
// WiFi.setTxPower(WIFI_POWER_15dBm);   // Balanced
// WiFi.setTxPower(WIFI_POWER_11dBm);   // Power saving
```

## Scalability and Extensions

### Multi-Camera Setup

**Network Architecture:**
```
Router (192.168.1.1)
├── ESP32-CAM #1 (192.168.1.101) - Front Door
├── ESP32-CAM #2 (192.168.1.102) - Back Yard  
├── ESP32-CAM #3 (192.168.1.103) - Garage
└── Android App (192.168.1.xxx) - Mobile Client
```

**Centralized Management:**
- Each ESP32 operates independently
- Android app manages multiple IP addresses
- Shared SMS alerting system
- Centralized photo storage per device

### Integration Options

**Home Automation Integration:**
```cpp
// MQTT publish for home automation
#include <PubSubClient.h>

void publishMotionEvent() {
  mqttClient.publish("securicam/motion", "detected");
  mqttClient.publish("securicam/location", "front_door");
  mqttClient.publish("securicam/timestamp", String(millis()));
}
```

**Database Integration:**
```cpp
// Log events to external database
void logEventToDatabase(String event_type, String location) {
  HTTPClient http;
  http.begin("http://192.168.1.100:3000/api/events");
  http.addHeader("Content-Type", "application/json");
  
  String payload = "{\"type\":\"" + event_type + 
                  "\",\"location\":\"" + location + 
                  "\",\"timestamp\":" + String(millis()) + "}";
                  
  http.POST(payload);
  http.end();
}
```

## Testing and Validation

### Unit Testing Framework

**Component Test Coverage:**
- Camera initialization and capture
- PIR sensor response timing
- SIM800L AT command processing  
- WiFi connection reliability
- SD card read/write operations
- WebSocket message handling

**Test Procedures:**
```cpp
// Example motion detection test
bool testMotionDetection() {
  // Simulate motion trigger
  digitalWrite(PIR_PIN, HIGH);
  delay(100);
  
  bool motion_detected = checkMotionSensor();
  
  digitalWrite(PIR_PIN, LOW);
  
  return motion_detected;
}
```

### Performance Benchmarks

**Standard Test Scenarios:**
1. **Cold Boot Test:** Time from power-on to fully operational
2. **Motion Response Test:** PIR trigger to photo capture completion
3. **Network Stress Test:** Multiple simultaneous connections
4. **SMS Reliability Test:** Success rate over 100 attempts
5. **Storage Endurance Test:** 10,000 photo captures
6. **Power Consumption Test:** 24-hour operation measurement

**Acceptance Criteria:**
- Boot time <15 seconds
- Motion response <3 seconds  
- Video stream <2 second latency
- SMS delivery >95% success rate
- 24-hour uptime without restart
- <5% packet loss under normal conditions

This technical specification provides the foundation for understanding, modifying, and extending the SecuriCam system. All parameters are configurable and can be adapted for specific deployment requirements.

---
*Technical Specifications Version: 1.0*  
*Part of SecuriCam ESP32 Security System Documentation*  
*For implementation details, see source code comments and API documentation*
