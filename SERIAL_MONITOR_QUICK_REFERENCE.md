# Serial Monitor Quick Reference Card

## 🚀 Quick Setup Checklist

- [ ] **Arduino IDE installed** with ESP32 board support
- [ ] **Board selected:** AI Thinker ESP32-CAM
- [ ] **PSRAM enabled:** Tools → PSRAM → Enabled
- [ ] **Correct port:** Tools → Port → (your USB adapter)
- [ ] **Baud rate:** 115200 in both code and Serial Monitor
- [ ] **Hardware connected:** TX→RX, RX→TX, GND→GND, 5V→5V

---

## 📋 Hardware Connection Quick Check

```
USB-Serial Adapter  ↔  ESP32-CAM
─────────────────────────────────
5V                 →   5V
GND                →   GND  
TX                 →   RX (GPIO3)
RX                 →   TX (GPIO1)

For Programming:
GPIO 0             →   GND (temporarily)
```

---

## 🔍 Common Serial Monitor Messages

### ✅ Good Messages (System Working)
```
WiFi connected! IP address: 192.168.1.xxx
Camera initialization: OK
PIR sensor ready
SMS service ready
System ready for operation
```

### ⚠️ Warning Messages (Check These)
```
Camera init failed with error 0x20001  → Enable PSRAM
WiFi connection failed                  → Check credentials
SIM800L not responding                 → Check 4V power supply
SD card mount failed                   → Format as FAT32
```

### 🚨 Error Messages (Fix Immediately)
```
Brownout detector was triggered        → Increase power supply
Guru Meditation Error                  → Hardware issue
No response to AT command             → SIM800L wiring/power
Camera probe failed                    → Camera connection
```

---

## ⚙️ Serial Monitor Settings

| Setting | Recommended Value | Notes |
|---------|------------------|-------|
| **Baud Rate** | 115200 | Must match `Serial.begin(115200)` |
| **Line Ending** | Both NL & CR | Best compatibility |
| **Timestamp** | On | Helps with debugging timing |
| **Autoscroll** | On | Follow live output |

---

## 🐛 Troubleshooting Decision Tree

### No Output in Serial Monitor?
```
1. Check baud rate (115200) ✓
2. Check port selection ✓
3. Check TX/RX wiring ✓
4. Check power supply ✓
5. Try different USB cable ✓
```

### Garbled Text?
```
1. Wrong baud rate → Change to 115200
2. Loose connections → Check all wires
3. Power issues → Use stable 5V supply
```

### ESP32 Keeps Restarting?
```
1. Power supply too weak → Use 5V 2A
2. Add capacitor → 1000μF near ESP32
3. Check for short circuits ✓
```

---

## 📨 Test Commands You Can Send

Type these in the Serial Monitor input field:

| Command | Function |
|---------|----------|
| `status` | Show system status |
| `wifi` | Display WiFi information |
| `test_sms` | Send test SMS message |
| `reset` | Restart ESP32 |
| `memory` | Show free memory |
| `camera` | Test camera capture |

*(Add these to your ESP32 code for interactive debugging)*

---

## 📊 Normal Startup Sequence Timeline

```
0-2s    System boot, ESP32 chip info
2-5s    Camera initialization  
5-10s   WiFi connection attempt
10-15s  PIR sensor calibration
15-20s  SIM800L network registration
20-25s  Web server startup
25s+    System ready message
```

**If stuck longer than expected at any step, there's likely an issue.**

---

## 🔧 Quick Debug Code Snippets

### Add to setup() for basic debugging:
```cpp
Serial.begin(115200);
Serial.println("=== DEBUG MODE ===");
Serial.printf("Free heap: %d bytes\n", ESP.getFreeHeap());
Serial.printf("Flash size: %d MB\n", ESP.getFlashChipSize()/(1024*1024));
```

### WiFi debug:
```cpp
Serial.print("WiFi status: ");
Serial.println(WiFi.status()); // 3 = connected
Serial.print("IP: ");
Serial.println(WiFi.localIP());
```

### Memory monitoring:
```cpp
void checkMemory() {
  Serial.printf("[MEM] Free: %d, Min Free: %d\n", 
    ESP.getFreeHeap(), ESP.getMinFreeHeap());
}
```

---

## 📱 Expected System Behavior

### Motion Detection Sequence:
```
[PIR] Motion detected → [CAMERA] Capturing photos → 
[WEBSOCKET] Sending alert → [SMS] Sending message → 
[SYSTEM] Event logged
```

### WiFi Reconnection:
```
[WIFI] Connection lost → [WIFI] Attempting reconnect → 
[WIFI] Connected successfully → [SYSTEM] Services restored
```

---

## ⚡ Power Supply Voltage Reference

| Component | Voltage | Current | Notes |
|-----------|---------|---------|-------|
| ESP32-CAM | 5V | 300-800mA | Use 2A supply |
| SIM800L | 4.0V | 300mA-2A peak | CRITICAL: Not 5V! |
| PIR Sensor | 5V | 65mA | Can share ESP32 power |
| Buzzer | 3.3-5V | 20mA | Low current |

---

## 🚨 Emergency Troubleshooting

### System Completely Dead:
1. Check power supply voltage with multimeter
2. Verify USB-Serial adapter working (test with different device)
3. Try different ESP32-CAM board
4. Check for physical damage

### System Powers On But No Serial:
1. Swap TX/RX connections
2. Try different baud rates (9600, 57600, 115200)
3. Check ground connection is solid
4. Try different terminal program

### SMS Not Working:
1. **FIRST:** Verify 4V power to SIM800L with multimeter
2. Test SIM card in regular phone
3. Check AT commands manually
4. Verify antenna connection

### Camera Not Working:
1. **FIRST:** Enable PSRAM in Arduino IDE
2. Re-upload code after enabling PSRAM
3. Check camera ribbon cable
4. Try different frame size in code

---

## 💡 Pro Tips

- **Always start Serial Monitor before powering ESP32** to catch boot messages
- **Save successful debug output** for comparison when issues arise
- **Use timestamps** to identify timing-related problems
- **Test components individually** before combining
- **Keep a backup of working code** for quick recovery

---

## 🆘 When to Ask for Help

Provide this information when seeking help:

1. **Complete Serial Monitor output** (copy/paste)
2. **Wiring diagram or photos** of connections
3. **Power supply specifications** (voltage/current)
4. **Code modifications** you've made
5. **Component part numbers** and sources

---

## 📞 Component-Specific Debugging

### ESP32-CAM Issues:
- Check PSRAM enabled
- Verify 5V power supply
- Test camera ribbon cable
- Check flash memory

### SIM800L Issues:
- Verify 4.0V power (most critical!)
- Test with AT commands
- Check SIM card in phone first
- Verify antenna connection

### PIR Sensor Issues:
- Wait 60 seconds after power-on
- Adjust sensitivity potentiometer  
- Check 5V power supply
- Test with multimeter on output pin

---

**Keep this reference handy while debugging your SecuriCam system!** 🛠️

*For detailed setup instructions, see ARDUINO_SERIAL_MONITOR_GUIDE.md*
