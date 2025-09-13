# ESP32-CAM Troubleshooting Checklist

## Hardware Checklist ✅

### Power Supply
- [ ] Using 5V power supply (not 3.3V)
- [ ] Power supply provides at least 2A current
- [ ] NOT using computer USB port for power
- [ ] Stable power connections (no loose wires)
- [ ] Ground connections are solid

### Programming Mode vs Normal Mode
- [ ] GPIO0 connected to GND ONLY during upload
- [ ] GPIO0 disconnected from GND for normal operation
- [ ] RST (EN) pin not stuck to GND

### Wiring Check
```
Programming Mode:
ESP32-CAM    →    USB-TTL Adapter
VCC (5V)     →    5V (from external power supply)
GND          →    GND
U0R (GPIO3)  →    TX
U0T (GPIO1)  →    RX
GPIO0        →    GND (ONLY for programming)

Normal Operation:
ESP32-CAM    →    Power Supply
VCC (5V)     →    5V (2A minimum)
GND          →    GND
GPIO0        →    DISCONNECTED (floating)
```

## Software Checklist ✅

### Arduino IDE Settings
- [ ] Board: "AI Thinker ESP32-CAM"
- [ ] Upload Speed: 115200
- [ ] Flash Frequency: 40MHz
- [ ] Flash Mode: QIO
- [ ] Partition Scheme: Default 4MB

### Code Issues
- [ ] WiFi credentials are correct
- [ ] Server URL is reachable
- [ ] No infinite loops without delay()
- [ ] Proper error handling

## Common Error Messages

### "Camera init failed" 
**Cause:** Power supply too weak or PSRAM issues
**Solution:** Use stronger 5V/2A power supply

### "Guru Meditation Error"
**Cause:** Memory corruption or stack overflow  
**Solution:** Check for buffer overflows, reduce image quality

### "Brownout detector was triggered"
**Cause:** Voltage drop below threshold
**Solution:** Better power supply and shorter wires

### Continuous reboot loop
**Cause:** Usually power or GPIO0 issues
**Solution:** Check power supply and GPIO0 connection

## Quick Fixes to Try

1. **Power Fix:**
   - Use dedicated 5V/2A power adapter
   - Connect power directly to ESP32-CAM (not through USB-TTL)

2. **GPIO0 Fix:**
   - Completely disconnect GPIO0 from GND
   - Power cycle the ESP32-CAM

3. **Reset Fix:**
   - Press EN (reset) button after power-on
   - Hold EN for 2 seconds then release

4. **Code Fix:**
   - Try uploading minimal test code first
   - Reduce image quality in config.h
