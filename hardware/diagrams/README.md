# SecuriCam Hardware Diagrams

This directory contains the hardware wiring diagrams and schematics for the SecuriCam ESP32 Security System.

## 📊 Main Hardware Diagram

### SecuriCam_Hardware_Diagram.png
**Complete system wiring diagram showing:**

- **ESP32-CAM Module** - Main microcontroller with built-in camera
- **PIR Motion Sensor** - Passive infrared motion detection
- **SIM800L GSM Module** - SMS messaging capability  
- **Active Buzzer** - Audio alarm component
- **5V Power Supply** - Main power distribution

## 🔌 Component Connections

The diagram shows the complete wiring layout for connecting all components:

### Power Distribution
- **5V Power Supply** provides power to ESP32-CAM and other components
- Proper voltage regulation for each module

### Signal Connections
- **PIR Sensor** → ESP32-CAM (motion detection input)
- **Buzzer** → ESP32-CAM (alarm output)
- **SIM800L** → ESP32-CAM (SMS communication)

### Key Features
- ✅ **Complete wiring layout** - Every connection clearly labeled
- ✅ **Color-coded wires** - Easy to follow connection paths
- ✅ **Component identification** - All parts clearly marked
- ✅ **Professional layout** - Clean, organized diagram

## 🛠️ Usage Instructions

1. **Follow the diagram exactly** - Each wire color and connection point is important
2. **Double-check connections** - Verify all wiring before powering on
3. **Use proper components** - Ensure you have the exact modules shown
4. **Test each component** - Use the test codes in the repository before final assembly

## ⚠️ Important Notes

- **Power supply voltage** - Ensure 5V supply is stable and adequate
- **SIM800L power** - May require separate 4V supply (check specifications)
- **Connection quality** - Use solid connections (soldering recommended)
- **Component orientation** - Pay attention to component pin layouts

## 📚 Additional Resources

- **Component specifications**: See `docs/hardware/components.md`
- **Assembly instructions**: See `docs/hardware/assembly.md` 
- **Troubleshooting**: See `docs/troubleshooting/hardware-debug.md`
- **Wiring guide**: See `docs/hardware/wiring-guide.md`

---

This diagram represents the complete SecuriCam hardware setup. Follow it carefully for a successful build!
