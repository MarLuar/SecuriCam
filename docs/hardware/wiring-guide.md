# Complete Wiring Guide

This guide shows you exactly how to connect all components for your SecuriCam system. Take your time and double-check every connection - most problems come from wiring mistakes!

## What You'll Learn

- How to identify pins on each component
- Step-by-step wiring instructions
- Visual diagrams for every connection
- How to test connections safely
- Common wiring mistakes to avoid

**Safety First:** Always disconnect power when making connections!

## Before You Start

### Required Tools:
- Multimeter for testing connections
- Wire strippers
- Soldering iron and solder
- Small screwdrivers
- Jumper wires (male-to-female, male-to-male)

### Safety Checklist:
- [ ] All power supplies disconnected
- [ ] Work area clean and well-lit
- [ ] Anti-static precautions taken
- [ ] Multimeter ready for testing

## ESP32-CAM Pin Identification

The ESP32-CAM is the heart of your system. Understanding its pins is crucial:

```
ESP32-CAM Pin Layout (Top View)
                    
    ┌─────────────────┐
    │  [Antenna]      │
    │                 │
    │  ●●●●●●●●●●●●●●  │ ← Pin Headers
    │  ●●●●●●●●●●●●●●  │
    │                 │
    │    [Camera]     │
    │                 │
    │  [MicroSD Slot] │
    └─────────────────┘

Pin Functions (Left Side):
GND    - Ground connection
IO2    - Camera data pin (don't use)
IO0    - Boot mode (programming only)
GND    - Ground connection  
VCC    - 5V power input
U0R    - UART RX (GPIO 3)
U0T    - UART TX (GPIO 1)
IO4    - Flash LED (camera flash)

Pin Functions (Right Side):
IO16   - UART2 TX (for SIM800L)
IO17   - UART2 RX (for SIM800L) 
IO5    - Camera chip select
IO18   - Camera clock
IO19   - Camera data
IO21   - Camera data
3V3    - 3.3V output (limited current)
IO1    - TX pin (same as U0T)
IO3    - RX pin (same as U0R)
GND    - Ground connection
IO15   - SD card chip select
IO14   - Buzzer output
IO2    - Camera data (don't use for other purposes)
IO13   - PIR sensor input (our choice)
```

### Critical Pins for SecuriCam:
- **GPIO 13:** PIR Motion Sensor (digital input)
- **GPIO 14:** Buzzer (digital output)  
- **GPIO 16:** SIM800L RX (UART2 TX)
- **GPIO 17:** SIM800L TX (UART2 RX)
- **VCC (5V):** Main power input
- **GND:** Ground (multiple pins available)

## Component-by-Component Wiring

### 1. PIR Motion Sensor (HC-SR501)

The PIR sensor has three pins, usually labeled:

```
PIR Sensor Pins:
┌─────────────┐
│    [Dome]   │
│             │
│  VCC GND OUT│
│   ●   ●   ● │
└─────────────┘
```

**Connections:**
```
PIR Sensor  →  ESP32-CAM
VCC         →  5V (VCC pin)
GND         →  GND 
OUT         →  GPIO 13
```

**Wiring Steps:**
1. **Power Connection:**
   - Red wire from PIR VCC to ESP32-CAM VCC (5V)
   - Black wire from PIR GND to ESP32-CAM GND

2. **Signal Connection:**
   - Yellow/White wire from PIR OUT to ESP32-CAM GPIO 13

3. **Testing:**
   - Power on the system
   - Wave hand in front of PIR sensor
   - Should trigger detection (test with provided sketch)

### 2. Active Buzzer

Simple two-wire connection:

```
Buzzer Connections:
┌─────────┐
│ Buzzer  │
│   + -   │
│   ● ●   │
└─────────┘
```

**Connections:**
```
Buzzer  →  ESP32-CAM
+       →  GPIO 14
-       →  GND
```

**Wiring Steps:**
1. **Positive Wire:** Red wire from buzzer + to GPIO 14
2. **Negative Wire:** Black wire from buzzer - to GND
3. **Testing:** Send HIGH signal to GPIO 14 to test sound

### 3. SIM800L GSM Module

**Critical:** SIM800L needs 4V power, not 5V or 3.3V!

```
SIM800L Pin Layout:
┌─────────────────┐
│   [Antenna]     │
│                 │
│ RST VCC RX TX GND│
│  ●   ●  ●  ●  ● │
└─────────────────┘
```

**Connections:**
```
SIM800L  →  ESP32-CAM / Power Supply
VCC      →  4V Power Supply (+)
GND      →  Ground (common with ESP32)
TX       →  GPIO 17 (ESP32 RX)
RX       →  GPIO 16 (ESP32 TX)  
RST      →  Not connected (optional)
```

**Power Supply Setup:**
The SIM800L needs a separate 4V power supply. Here's how to create one:

**Option 1: Buck Converter (Recommended)**
```
5V Supply → LM2596 Buck Converter → 4V Output → SIM800L VCC
                 ↓
        Adjust potentiometer to 4.0V (measure with multimeter)
```

**Option 2: Fixed 4V Regulator**
```
5V Supply → AMS1117-4.0 Regulator → 4V Output → SIM800L VCC
```

**Wiring Steps:**
1. **Set up 4V power supply first**
2. **Measure output with multimeter** (must be 3.8-4.2V)
3. **Connect SIM800L VCC to 4V supply**
4. **Connect SIM800L GND to common ground**
5. **Connect data lines: TX→17, RX→16**
6. **Insert activated SIM card**

### 4. MicroSD Card

The SD card plugs directly into the ESP32-CAM slot:

**Requirements:**
- Format card as FAT32 before inserting
- Maximum 32GB capacity recommended
- Insert firmly until it clicks

**No wiring needed** - uses internal ESP32-CAM connections.

## 🔄 Complete System Wiring Diagram

Here's how everything connects together:

```
                    SecuriCam System Wiring Diagram

    5V Power Supply                          4V Power Supply  
         │                                        │
         ├─────────────┐                         │
         │             │                         │
         ▼             ▼                         ▼
    ┌─────────────────────┐                ┌──────────────┐
    │     ESP32-CAM       │                │   SIM800L    │
    │                     │                │              │
    │ VCC ●               │                │     ● VCC    │◄─────┘
    │ GND ●──────────┐    │                │     ● GND    │◄─┐
    │              ┌─┴┐   │                │     ● TX     │◄─┼──┐
    │ GPIO13 ●     │ G│   │                │     ● RX     │◄─┼─┐│
    │        │     │ N│   │                └──────────────┘  │ ││
    │ GPIO14 ●     │ D│   │                                  │ ││
    │        │     │  │   │ GPIO16 ●─────────────────────────┘ ││
    │        │     │ C│   │ GPIO17 ●───────────────────────────┘│
    │        │     │ O│   │                                     │
    │        │     │ M│   │                                     │
    │        │     │ M│   │                                     │
    │        │     │ O│   │                                     │
    │        │     │ N│   │                                     │
    └────────┼─────┴─┴┘   │                                     │
             │             │                                     │
             │             └─────────────────────────────────────┘
             │
    ┌────────┼──────┐              ┌──────────────┐
    │        ▼      │              │              │
    │   PIR Sensor  │              │    Buzzer    │
    │               │              │              │
    │ VCC ● GND ●   │              │   +  ●  -    │
    │     │OUT ●────┼──────────────┼──────┘       │
    │     │         │              │       ● ─────┼─────┐
    │     │         │              └──────────────┘     │
    │     └─────────┼─────────────────────────────────┘  │
    │               │                                    │
    └───────────────┘                                    │
                                                         │
    ┌────────────────────────────────────────────────────┘
    │
    ▼
    Ground Common Point
```

**Key Points:**
- All GND connections share common ground
- ESP32-CAM and PIR use 5V power
- SIM800L requires separate 4V power
- Signal wires are isolated (no shared connections)

## 📐 Breadboard Layout

For prototyping, here's a practical breadboard layout:

```
Breadboard Wiring Layout:

     a b c d e   f g h i j
   ┌─────────────────────────┐
 1 │ + + + + +   + + + + + │ ← 5V Power Rail
   │                       │
 5 │ - - - - -   - - - - - │ ← Ground Rail
   │                       │
10 │ ● ● ● ● ●   ● ● ● ● ● │
   │                       │ 
15 │ ● ● ● ● ●   ● ● ● ● ● │
   │                       │
20 │ ● ● ● ● ●   ● ● ● ● ● │
   │                       │
25 │ ● ● ● ● ●   ● ● ● ● ● │
   │                       │
30 │ - - - - -   - - - - - │ ← Ground Rail
   └─────────────────────────┘

Component Placement:
- ESP32-CAM: Use breakout board, span center gap (rows 10-20)
- PIR Sensor: Rows 21-23 (VCC, GND, OUT)  
- Buzzer: Connect across center gap (rows 24-25)
- Power supplies: Connect to power rails
- Jumper wires: Make connections as shown in diagram
```

## 🧪 Testing Each Connection

### Power Supply Testing:
```bash
1. Measure 5V supply with multimeter:
   - Should read 4.8V to 5.2V
   - No load current should be <10mA

2. Measure 4V supply for SIM800L:
   - Should read 3.8V to 4.2V  
   - Must be stable under 500mA load

3. Check ground continuity:
   - All GND points should show 0Ω resistance
   - No continuity between power and ground
```

### Component Testing:
```bash
1. PIR Sensor Test:
   - Power on, wait 1 minute for calibration
   - Wave hand in front, should see output go HIGH
   - Check with multimeter: OUT pin 0V→3.3V

2. Buzzer Test:
   - Connect GPIO 14 to 3.3V manually
   - Should hear continuous tone
   - Remove connection, tone should stop

3. SIM800L Test:
   - Power on, wait 10 seconds
   - Look for blinking LED (network searching)
   - LED should blink every 3 seconds when connected
```

## ⚠️ Common Wiring Mistakes

### Power Issues:
- ❌ **Using 5V for SIM800L** → Module failure or poor performance
- ❌ **Insufficient current capacity** → Random resets
- ❌ **Mixed ground references** → Communication failures
- ✅ **Use dedicated 4V for SIM800L**
- ✅ **Common ground for all components**

### Signal Connections:
- ❌ **TX connected to TX** (should be TX→RX)
- ❌ **Wrong GPIO pins** → Features don't work
- ❌ **Floating inputs** → Random triggers
- ✅ **Double-check pin assignments**
- ✅ **Use pullup resistors if needed**

### Assembly Issues:
- ❌ **Loose connections** → Intermittent operation
- ❌ **Short circuits** → Component damage
- ❌ **Wrong component orientation** → No function
- ✅ **Secure all connections**
- ✅ **Test continuity before powering on**

## 🔧 Advanced Wiring Tips

### Improving Reliability:

1. **Add Decoupling Capacitors:**
   ```
   100μF electrolytic + 0.1μF ceramic near each power connection
   Reduces noise and improves stability
   ```

2. **Use Twisted Pair for Long Runs:**
   ```
   Twist power and ground wires together
   Twist TX/RX pairs for SIM800L
   Reduces electromagnetic interference
   ```

3. **Add Pull-up Resistors:**
   ```
   4.7kΩ resistor from GPIO pins to 3.3V
   Ensures clean digital signals
   ```

### Professional Assembly:

1. **Solder Connections:**
   - More reliable than breadboard
   - Use heat shrink tubing for insulation
   - Create service loops for strain relief

2. **Use Terminal Blocks:**
   - Easy connection/disconnection
   - Good for field maintenance
   - Clearly labeled connections

3. **Cable Management:**
   - Use different wire colors for different signals
   - Label wires at both ends
   - Route power and signal wires separately

## 📊 Connection Summary Table

| Component | ESP32-CAM Pin | Wire Color | Notes |
|-----------|---------------|------------|-------|
| **PIR Sensor** | | | |
| PIR VCC | 5V | Red | Share with ESP32 power |
| PIR GND | GND | Black | Common ground |
| PIR OUT | GPIO 13 | Yellow | Digital input |
| **Buzzer** | | | |
| Buzzer + | GPIO 14 | Orange | Digital output |
| Buzzer - | GND | Black | Common ground |
| **SIM800L** | | | |
| SIM VCC | 4V Supply | Red | **Separate 4V supply!** |
| SIM GND | Common GND | Black | Shared ground |
| SIM TX | GPIO 17 | Blue | ESP32 receives |
| SIM RX | GPIO 16 | Green | ESP32 transmits |

## 🔍 Troubleshooting Connections

### No Power Issues:
1. Check all power supply voltages with multimeter
2. Verify correct polarity (+ and -)
3. Ensure adequate current capacity
4. Look for loose wire connections

### Communication Issues:
1. Verify TX/RX are not swapped
2. Check baud rate settings in code
3. Test with simple serial echo program
4. Ensure common ground between devices

### Sensor Issues:
1. Allow PIR sensor to calibrate (1-2 minutes)
2. Adjust sensitivity potentiometer
3. Check for 3.3V output when triggered
4. Verify GPIO pin assignment in code

## 🎉 Final Testing Checklist

Before proceeding to software:

- [ ] **Power supplies tested and correct voltages**
- [ ] **All connections secure and correct**
- [ ] **No short circuits (check with multimeter)**
- [ ] **PIR sensor responds to motion**
- [ ] **Buzzer makes sound when activated**
- [ ] **SIM800L LED indicates network connection**
- [ ] **SD card properly inserted and formatted**
- [ ] **All components powered on without smoke or heating**

## 📖 Next Steps

Once wiring is complete and tested:

1. **Upload test firmware** to verify each component
2. **Test motion detection** with PIR sensor
3. **Test SMS sending** with SIM800L
4. **Upload main SecuriCam firmware**
5. **Configure WiFi and phone numbers**
6. **Perform full system integration test**

Remember: Take your time with wiring. Most project failures come from wiring mistakes, not code problems. Double-check every connection and test components individually before integrating the complete system.

---
*Wiring Guide Version: 1.0*  
*Part of SecuriCam ESP32 Security System Documentation*  
*Next: Assembly Guide → Firmware Upload → System Testing*
