# ESP32 Security System - Circuit Diagram

## System Overview
This security system uses an ESP32-CAM board with PIR motion detection, buzzer alarm, and video recording capabilities. The system automatically detects motion and sends notifications via WiFi/Telegram.

## Circuit Diagram

```
                ESP32-CAM SECURITY SYSTEM CIRCUIT
                =====================================

    +5V Power Supply
         │
         ├── [5V Rail] ────────────────────────────────────────┐
         │                                                      │
         └── [3.3V Rail via ESP32 regulator]                    │
                  │                                             │
                  │                                             │
    ┌─────────────┴─────────────┐                              │
    │                           │                              │
    │      ESP32-CAM            │                              │
    │   (AI THINKER MODEL)      │                              │
    │                           │              ┌───────────────┴──────────┐
    │  ┌─────────────────────┐  │              │                          │
    │  │   CAMERA MODULE     │  │              │     PIR MOTION SENSOR    │
    │  │     (BUILT-IN)      │  │              │      HC-SR501            │
    │  └─────────────────────┘  │              │                          │
    │                           │              │  VCC ○ ── [RED]    ──────┘
    │  GPIO Pins:               │              │  GND ○ ── [BLACK]  ──┐
    │                           │              │  OUT ○ ── [YELLOW] ──┼─── GPIO 12
    │  ○ GPIO 12 ──────────────────────────────┘                      │
    │  ○ GPIO 14 ──────────────┐                                      │
    │  ○ GPIO  4 ──────────────┼── [Built-in Flash LED]              │
    │  ○ 5V      ──────────────┼── [+5V Power Rail]                   │
    │  ○ GND     ──────────────┼── [Ground Rail]                      │
    │  ○ 3.3V    ──────────────┼── [3.3V Power Rail]                  │
    │                           │                                      │
    │  Camera Data Pins:        │                                      │
    │  ○ GPIO  0 ── XCLK        │              ┌───────────────────────┴──┐
    │  ○ GPIO 26 ── SIOD        │              │                          │
    │  ○ GPIO 27 ── SIOC        │              │    ACTIVE BUZZER         │
    │  ○ GPIO 35 ── Y9          │              │     (5V/3.3V)           │
    │  ○ GPIO 34 ── Y8          │              │                          │
    │  ○ GPIO 39 ── Y7          │              │   + ○ ── [RED]     ──────┘
    │  ○ GPIO 36 ── Y6          │              │   - ○ ── [BLACK]   ──┐
    │  ○ GPIO 21 ── Y5          │              │                       │
    │  ○ GPIO 19 ── Y4          │              └───────────────────────┼──┐
    │  ○ GPIO 18 ── Y3          │                                      │  │
    │  ○ GPIO  5 ── Y2          │              ┌───────────────────────┘  │
    │  ○ GPIO 25 ── VSYNC       │              │                          │
    │  ○ GPIO 23 ── HREF        │          GPIO 14 ────────────────────────┘
    │  ○ GPIO 22 ── PCLK        │
    │  ○ GPIO 32 ── PWDN        │
    │                           │
    │  SD CARD SLOT (BUILT-IN)  │
    │  ┌─────────────────────┐  │
    │  │     MICRO SD        │  │              GROUND RAIL
    │  │   (Video Storage)   │  │         ═══════════════════════
    │  └─────────────────────┘  │           │   │   │
    └───────────────────────────┘           │   │   │
                                      ┌─────┘   │   └─────┐
                                      │         │         │
                                   GND○      GND○      GND○
                                 ESP32     PIR SEN.   BUZZER


    POWER DISTRIBUTION:
    ==================
    +5V  ═══════════════════════════════════════
      │                    │
      └── ESP32-CAM VIN    └── PIR Sensor VCC
      
    GND  ═══════════════════════════════════════
      │           │              │
      └── ESP32   └── PIR GND    └── Buzzer GND

    3.3V ═══════════════════════════════════════
      │
      └── ESP32-CAM 3.3V Output (from internal regulator)
```

## Component Connections Summary

| Component | ESP32-CAM Pin | Wire Color | Notes |
|-----------|---------------|------------|--------|
| **PIR Sensor HC-SR501** | | | |
| VCC | 5V | Red | 5V power input |
| GND | GND | Black | Ground connection |
| OUT | GPIO 12 | Yellow | Motion detection signal |
| **Active Buzzer** | | | |
| Positive (+) | GPIO 14 | Red | Signal pin (HIGH = ON) |
| Negative (-) | GND | Black | Ground connection |
| **Built-in Components** | | | |
| Camera Module | Various GPIOs | N/A | Pre-wired on board |
| Flash LED | GPIO 4 | N/A | Built-in connection |
|| SD Card Slot | SPI pins | N/A | Built-in connection |

## Pin Assignment Details

### ESP32-CAM (AI Thinker) Pin Configuration:
- **PIR Motion Sensor**: GPIO 12 (Digital Input)
- **Buzzer**: GPIO 14 (Digital Output) 
- **Flash LED**: GPIO 4 (PWM Output, built-in)
- **Camera Pins**: Multiple GPIOs (pre-configured)
- **SD Card**: SPI interface (built-in)

### Camera Module Pins (Built-in):
- XCLK: GPIO 0
- SIOD (SDA): GPIO 26  
- SIOC (SCL): GPIO 27
- Y9-Y2: GPIOs 35,34,39,36,21,19,18,5
- VSYNC: GPIO 25
- HREF: GPIO 23
- PCLK: GPIO 22
- PWDN: GPIO 32
- RESET: Not connected (-1)

## Component List

| Component | Quantity | Specifications |
|-----------|----------|----------------|
| ESP32-CAM (AI Thinker) | 1 | Main controller with built-in camera |
| PIR Motion Sensor HC-SR501 | 1 | 5V, adjustable sensitivity |
| Active Buzzer | 1 | 5V/3.3V compatible |
| MicroSD Card | 1 | For video storage (Class 10 recommended) |
| Jumper Wires | 6 | Male-to-Female for connections |
| Power Supply | 1 | 5V 2A minimum |
| Breadboard (optional) | 1 | For prototyping |

## Wiring Instructions

1. **Power Connections**:
   - Connect 5V power supply to ESP32-CAM VIN pin
   - Connect power supply GND to ESP32-CAM GND
   - Connect PIR sensor VCC to 5V rail
   - Connect PIR sensor GND to ground rail
   - Connect buzzer negative to ground rail

2. **Signal Connections**:
   - Connect PIR sensor OUT to ESP32 GPIO 12
   - Connect buzzer positive to ESP32 GPIO 14

3. **Setup Notes**:
   - Insert MicroSD card into ESP32-CAM slot
   - Ensure all connections are secure
   - PIR sensor needs 30 seconds settling time after power-on
   - Adjust PIR sensitivity using onboard potentiometer

## System Features

- **Automatic Motion Detection**: PIR sensor triggers on movement
- **Video Recording**: Saves MJPEG video files to SD card
- **Buzzer Alerts**: Different patterns for different events
- **WiFi Connectivity**: Sends notifications via Telegram
- **Web Interface**: Live camera stream and controls
- **Mobile App Integration**: Android app for remote monitoring

## Safety Notes

⚠️ **Important Safety Information**:
- Use proper 5V power supply (2A minimum)
- Ensure all connections are secure to prevent short circuits
- PIR sensor requires 5V for reliable operation
- Keep wiring away from camera lens area
- Test all connections before final installation
