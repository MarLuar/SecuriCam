# Hardware Components Guide

This guide lists everything you need to buy and build your SecuriCam ESP32 security system. We've included prices, specifications, and where to buy each component.

## Budget Summary

| Category | Budget Range | Professional Range |
|----------|-------------|-------------------|
| **Core Components** | $35-45 | $50-65 |
| **Power Supplies** | $8-15 | $15-25 |
| **Assembly Materials** | $5-10 | $15-30 |
| **Tools** (if needed) | $20-40 | $50-100 |
| **Monthly SMS** | $5-15/month | $10-20/month |
| **Total First Build** | $73-125 | $140-240 |

## Essential Components (Required)

### 1. ESP32-CAM Module
**What it does:** Main brain of the system with built-in camera and WiFi

**Specifications:**
- ESP32-S chip with WiFi and Bluetooth
- 2MP camera with UXGA resolution (1600x1200)
- MicroSD card slot for photo storage
- 4MB flash memory
- GPIO pins for sensors and accessories

**Where to buy:**
- **Amazon:** Search "ESP32-CAM AI-Thinker" - $8-12
- **AliExpress:** $6-10 (longer shipping)
- **Adafruit:** ESP32-CAM breakout - $14-16 (higher quality)
- **Banggood:** $7-11

**What to look for:**
- AI-Thinker ESP32-CAM model (most common)
- Includes external antenna connector
- MicroSD card slot clearly visible
- Avoid "ESP32-S3" models (different pinout)

**Budget option:** Generic AI-Thinker ESP32-CAM ($8-10)  
**Professional option:** Freenove ESP32-CAM with breakout board ($15-20)

---

### 2. PIR Motion Sensor (HC-SR501)
**What it does:** Detects movement to trigger recording and alerts

**Specifications:**
- Detection range: 3-7 meters (adjustable)
- Detection angle: ~120 degrees
- Operating voltage: 5V to 12V
- Adjustable sensitivity and delay time
- Digital output (HIGH/LOW signal)

**Where to buy:**
- **Amazon:** Search "HC-SR501 PIR sensor" - $3-8
- **AliExpress:** $1-3 each (buy 2-3 for spares)
- **Local electronics store:** $5-10

**Features to look for:**
- Two adjustment potentiometers (sensitivity & time delay)
- Three pins: VCC, GND, OUT
- Small size (about 32mm x 24mm)
- White dome lens

**Budget option:** Generic HC-SR501 ($3-5)  
**Professional option:** Adafruit PIR sensor with better documentation ($8-10)

---

### 3. SIM800L GSM Module
**What it does:** Sends SMS text messages for alerts

**Specifications:**
- GSM/GPRS 850/900/1800/1900MHz
- Serial communication (UART)
- Operating voltage: 3.4V to 4.4V (Important!)
- Current: 300mA active, 1mA sleep
- Text messaging and basic calling

**Where to buy:**
- **Amazon:** Search "SIM800L GSM module" - $8-15
- **AliExpress:** $5-10
- **SparkFun:** SIM800L breakout - $25 (higher quality)

**Critical requirements:**
- Must include antenna (wire antenna is fine)
- Voltage regulator onboard (handles 5V input)
- Clear pin labels (VCC, GND, RX, TX, RST)
- **Must have 4V power supply** (see power section)

**Budget option:** Generic SIM800L with antenna ($8-12)  
**Professional option:** SparkFun or Adafruit SIM800L ($20-25)

---

### 4. Active Buzzer
**What it does:** Makes audible alarm sound for local alerts

**Specifications:**
- Operating voltage: 3-5V
- Sound level: 80-90dB
- Built-in oscillator (just apply power)
- 2 wires: positive and negative

**Where to buy:**
- **Amazon:** Search "5V active buzzer Arduino" - $2-5 for pack
- **AliExpress:** $1-3 for multiple pieces
- **Local electronics store:** $2-5 each

**What to look for:**
- "Active" buzzer (has internal oscillator)
- 5V or 3.3V compatible
- Wire leads or pin connections
- Avoid "passive" buzzers (need PWM signal)

**Budget option:** Generic 5V active buzzer ($2-3)  
**Professional option:** Higher-quality piezo buzzer ($5-8)

---

### 5. MicroSD Card
**What it does:** Stores photos captured during motion events

**Specifications:**
- Capacity: 8GB minimum, 32GB recommended
- Format: FAT32 (required for ESP32)
- Speed: Class 10 or higher
- Standard microSD size

**Where to buy:**
- **Amazon:** SanDisk, Samsung brands - $5-15
- **Best Buy, Target:** In-store availability
- **Local computer stores:** Wide selection

**Requirements:**
- 8GB to 128GB capacity (ESP32 limit)
- Must be formatted as FAT32
- Class 10 or higher for better performance
- Don't use NTFS or exFAT formats

**Budget option:** Generic 16GB Class 10 ($5-8)  
**Professional option:** SanDisk Extreme 32GB ($10-15)

---

### 6. SIM Card
**What it does:** Provides cellular connection for SMS messaging

**Requirements:**
- GSM network compatible
- SMS/text messaging plan
- Can be prepaid or postpaid
- Must fit SIM800L (standard size)

**Options:**
- **Prepaid:** T-Mobile, AT&T, Verizon prepaid plans ($10-20/month)
- **IoT plans:** Specialized low-data plans ($5-15/month)
- **International:** Check local GSM carriers

**What you need:**
- SMS texting capability
- GSM network (not CDMA)
- Standard SIM size (may need adapter)
- Active plan with credit/monthly service

**Budget option:** Basic prepaid SIM with SMS ($5-10/month)  
**Professional option:** IoT-specific plan with better reliability ($15-20/month)

---

## Power Supply Components

### ESP32-CAM Power (5V Supply)
**Requirements:**
- Output: 5V DC, 1A minimum (2A recommended)
- Input: 110-240V AC (wall adapter)
- Connector: 2.1mm barrel plug or USB
- Stable voltage (ESP32-CAM is sensitive to power fluctuations)

**Options:**
- **USB power bank:** 10,000mAh for 8-12 hours runtime ($15-25)
- **Wall adapter:** 5V 2A power supply ($5-10)
- **Buck converter:** From 12V to 5V for automotive use ($3-7)

**Where to buy:**
- Amazon: Search "5V 2A power supply Arduino"
- Local electronics store
- Phone charger (if 5V output)

---

### SIM800L Power (4V Supply) - CRITICAL!
**Requirements:**
- Output: 4.0V DC (not 3.3V or 5V!)
- Current: 500mA minimum (1A recommended)
- Very stable voltage (SIM800L fails with voltage fluctuations)

**Why 4V is critical:**
- SIM800L needs 3.4V-4.4V range
- 3.3V is too low for GSM transmission
- 5V may damage the module
- Most issues with SIM800L are power-related

**Solutions:**
1. **LM2596 Buck Converter:** Adjust 5V down to 4V ($3-5)
2. **AMS1117-4.0 Regulator:** Fixed 4V output ($2-3)
3. **Separate 4V power supply:** Dedicated supply ($8-12)

**Budget option:** LM2596 adjustable buck converter ($3-5)  
**Professional option:** Dedicated 4V regulated supply ($10-15)

---

## Connection and Assembly Materials

### Essential Wiring
- **Jumper wires:** Male-to-female, various lengths ($3-8)
- **Breadboard:** Half-size for prototyping ($5-10)
- **Soldering supplies:** Solder, flux, wire ($10-20)
- **Heat shrink tubing:** For insulating connections ($3-5)

### Mechanical Assembly
- **Project box:** Weather-resistant enclosure ($8-20)
- **Mounting hardware:** Screws, standoffs ($5-10)
- **Cable glands:** Weatherproof cable entries ($3-8)
- **Double-sided tape:** For temporary mounting ($2-5)

### Optional Improvements
- **PCB board:** Custom board for permanent connections ($5-15)
- **Terminal blocks:** Removable connections ($3-8)
- **LED indicators:** Status lights ($2-5)
- **External antenna:** Better WiFi/GSM range ($5-15)

---

## Required Tools

### Basic Electronics Tools
- **Soldering iron:** 40W adjustable temperature ($15-30)
- **Multimeter:** For testing voltages and connections ($10-25)
- **Wire strippers:** For preparing wire connections ($5-15)
- **Small screwdrivers:** Phillips and flathead set ($5-10)

### Nice to Have
- **Logic analyzer:** For debugging serial communication ($15-40)
- **Oscilloscope:** For advanced debugging ($50-200)
- **Hot air station:** For advanced soldering ($30-80)
- **Third hand:** Helping hands for holding parts ($5-15)

---

## Complete Shopping Lists

### Budget Build ($73-85 total)
```
□ ESP32-CAM AI-Thinker           $8
□ HC-SR501 PIR sensor           $3
□ SIM800L GSM module            $8
□ 5V Active buzzer              $2
□ 16GB MicroSD card             $6
□ LM2596 buck converter         $3
□ 5V 2A power supply           $5
□ Jumper wires & breadboard     $8
□ Basic soldering iron         $15
□ Multimeter                   $12
□ Project box                   $8
□ SIM card (monthly)           $5
```

### Professional Build ($140-170 total)
```
□ ESP32-CAM with breakout      $16
□ Adafruit PIR sensor          $9
□ SparkFun SIM800L module     $25
□ Professional buzzer          $6
□ SanDisk 32GB Extreme         $12
□ Regulated 4V supply          $12
□ 5V 2A quality supply         $8
□ PCB and terminal blocks      $12
□ Quality soldering station    $35
□ Good multimeter              $25
□ Weather-resistant enclosure   $20
□ IoT SIM plan (monthly)       $15
```

---

## Recommended Suppliers

### For Quick Delivery (2-3 days):
- **Amazon:** Best for fast shipping, good return policy
- **Best Buy:** Local pickup for common items
- **Micro Center:** In-store electronics expertise

### For Best Prices (1-3 weeks):
- **AliExpress:** Cheapest prices, longer shipping
- **Banggood:** Good electronics selection
- **LCSC:** Electronic components specialist

### For Reliability (3-7 days):
- **Adafruit:** Excellent documentation and support
- **SparkFun:** High-quality breakout boards
- **DigiKey:** Professional component distributor

---

## Component Checklist

Before starting assembly, verify you have:

### Core Electronics:
- [ ] ESP32-CAM module with camera
- [ ] PIR motion sensor (HC-SR501)
- [ ] SIM800L GSM module with antenna
- [ ] Active buzzer (3-5V compatible)
- [ ] MicroSD card (formatted FAT32)
- [ ] SIM card with active SMS plan

### Power Supplies:
- [ ] 5V power supply for ESP32-CAM
- [ ] 4V power supply for SIM800L
- [ ] Both supplies provide adequate current

### Assembly Materials:
- [ ] Jumper wires (male-to-female)
- [ ] Breadboard for prototyping
- [ ] Soldering iron and solder
- [ ] Multimeter for testing
- [ ] Project enclosure

### Optional but Recommended:
- [ ] USB-to-Serial adapter (for programming)
- [ ] External antennas for better range
- [ ] Weather-resistant enclosure
- [ ] Backup components (extra sensors, wires)

---

## Money-Saving Tips

### Bulk Purchasing:
- Buy multiple PIR sensors (they're cheap and useful for other projects)
- Get variety packs of jumper wires
- Order extra ESP32-CAM modules (good for experimenting)

### Alternative Sources:
- Check local electronics stores for basic components
- University surplus stores often have good deals
- Electronics flea markets and maker spaces

### Avoid These Common Mistakes:
- Don't buy ESP32 without camera (ESP32-CAM specifically needed)
- Don't assume any 5V supply will work (check current ratings)
- Don't forget the 4V requirement for SIM800L
- Don't buy passive buzzers thinking they're active

---

## Future Expansion Components

Once your basic system works, consider these additions:

### Enhanced Sensors:
- **Temperature/humidity sensor** (DHT22) - $5-8
- **Light sensor** (LDR or TSL2561) - $2-5  
- **Door/window sensors** (magnetic switches) - $3-8
- **Sound sensor** (microphone breakout) - $5-10

### Communication Upgrades:
- **ESP32 with Ethernet** for wired connection - $12-18
- **Long-range radio** (LoRa modules) - $8-15
- **WiFi range extender** - $20-40

### Power Improvements:
- **Solar panel** for outdoor installation - $20-50
- **Battery backup** system - $15-30
- **Low-power optimization** components - $5-15

---

## Getting Help with Components

### Before Purchasing:
1. Double-check compatibility with ESP32-CAM pinout
2. Verify voltage requirements (3.3V vs 5V)
3. Read reviews for quality and reliability
4. Check return policies for defective items

### After Purchasing:
1. Test each component individually before assembly
2. Use the provided test sketches to verify functionality
3. Keep receipts and packaging for potential returns
4. Document any issues for troubleshooting

### Component Testing:
- Use our test sketches for PIR sensor and SIM800L
- Verify power supply voltages with multimeter
- Test SD card formatting and capacity
- Confirm SIM card works in a regular phone first

---

The component selection is crucial for a successful build. Take time to choose quality parts within your budget, and don't hesitate to invest a bit more in power supplies and core components - they make the difference between a frustrating project and a reliable security system!

---
*Components Guide Version: 1.0*  
*Part of SecuriCam ESP32 Security System Documentation*  
*Next: Wiring Guide → Assembly Instructions → Testing Procedures*
