# SecuriCam ESP32 Security System

A complete DIY home security system that's easy to build, affordable, and puts you in full control of your privacy and security.

## What is SecuriCam?

SecuriCam is a smart security camera system built around the ESP32-CAM microcontroller. Think of it as creating your own Ring doorbell or security camera system, but:

- **Much cheaper** - About $40-50 in parts vs $200+ commercial systems
- **Completely private** - No cloud services, no monthly fees, your data stays with you
- **Fully customizable** - You control every feature and can modify anything
- **Educational** - Perfect for learning electronics, programming, and IoT concepts

## How Does It Work? (In Simple Terms)

1. **Watching**: A motion sensor detects when someone moves in front of the camera
2. **Recording**: The camera automatically takes 30 photos and saves them to an SD card
3. **Alerting**: Your Android phone gets a notification asking "Do you know this person?"
4. **Deciding**: You can respond "Yes" (known person) or "No" (stranger)
5. **Acting**: If it's a stranger, the system sounds an alarm and sends SMS alerts to you and optionally to authorities

It's like having a security guard that never sleeps and always asks for your opinion before taking action!

## Key Features
### Live Video Streaming
- Watch live camera feed on your Android phone
- High quality video up to 1600×1200 resolution
- Works over your home WiFi network

### Smart Motion Detection  
- Automatically detects movement using PIR sensor
- Adjustable sensitivity settings
- Only triggers on actual motion (not shadows or lighting changes)

### 🆕 **Advanced Facial Recognition System**
- **NEW**: Complete facial recognition integration with multiple deployment options
- **ESP32-CAM Integration**: Direct camera streaming to facial recognition system
- **Standalone Systems**: Portable and server-based facial recognition options
- **Web Interface**: Easy face management through browser interface
- **Real-time Processing**: Live camera feed with instant face recognition
- **Privacy-First**: All processing done locally, no cloud services
- **Smart Alerts**: Only send notifications for unrecognized faces
- **Evidence Correlation**: Link face recognition results with security events

### Evidence Collection
- Automatically saves 30 timestamped photos when motion is detected
- All evidence stored locally on SD card
- Photos organized by date and time

### Interactive Alerts
- Real-time notifications to your Android phone
- **Enhanced**: Automatic identification before manual confirmation
- Smart alerts that show person details if recognized
- Simple "Yes/No" interface for quick decisions when auto-ID fails

### SMS Notifications
- Sends text message alerts when strangers are detected
- Can notify you and emergency contacts
- Works with any GSM network

### Remote Configuration
- Change WiFi settings from your phone
- Update phone numbers for SMS alerts
- Adjust motion sensitivity
- All settings saved permanently

## What You Need to Build It

### Electronics Components (About $40-50 total)
- **ESP32-CAM module** ($8-12) - The main brain with built-in camera
- **PIR Motion Sensor** ($3-5) - Detects movement (HC-SR501 model)
- **SIM800L GSM Module** ($8-12) - Sends SMS messages
- **Active Buzzer** ($2-3) - Makes alarm sound
- **MicroSD Card** ($5-10) - Stores photos (8GB or larger)
- **Power Supplies** ($10-15) - 5V for ESP32, 4V for SIM800L
- **SIM Card** ($5-10/month) - For sending SMS (prepaid works fine)

### Tools You'll Need
- Soldering iron and solder
- Breadboard or PCB for connections
- Jumper wires
- Computer with USB port
- Basic electronics tools

### Skills Required
- **Beginner friendly!** No previous experience required
- Basic computer skills (downloading software, following instructions)
- Willingness to learn and follow detailed guides
- Patience for troubleshooting (we provide complete troubleshooting guides)

## Project Structure

> 📋 **For complete project organization details, see [STRUCTURE.md](STRUCTURE.md)**

```
esp32-security-system/
├── 📄 README.md                    # Main project documentation (this file)
├── 📄 STRUCTURE.md                 # Complete project organization guide
├── 📁 firmware/                    # ESP32 camera firmware
├── 📁 android-app/                 # Mobile application
├── 📁 integration/                 # Python face recognition integration
├── 📁 scripts/                     # Platform-specific utility scripts
│   ├── linux/                     # Linux/Unix scripts
│   └── windows/                    # Windows scripts and installers
├── 📁 documentation/               # Organized setup and platform guides
│   ├── setup/                      # Configuration and setup guides
│   └── windows/                    # Windows-specific documentation
├── 📁 hardware/diagrams/           # Circuit diagrams and schematics
├── 📁 docs/hardware/               # Detailed hardware documentation
├── 📁 pir_test/                    # Motion sensor testing
└── 📁 sim800l_test/               # GSM module testing
```

## Quick Start Guide

### Step 1: Read the Documentation
Start with these guides in order:
1. `docs/setup/directory-guide.md` - Understand the project structure
2. `docs/hardware/wiring-guide.md` - Learn how to connect components
3. `docs/setup/arduino-setup.md` - Set up your development environment
4. `docs/setup/firmware-upload.md` - Program your ESP32-CAM

### Step 2: Build the Hardware
- Follow the detailed wiring diagrams in `docs/hardware/`
- Test each component individually using the test code provided
- Assemble everything in a protective case

### Step 3: Set up the Software
- Upload firmware to ESP32-CAM using Arduino IDE
- Install and configure the Android app
- Connect to your WiFi network and configure settings

### Step 4: Test Everything
- Verify motion detection works
- Test SMS sending functionality  
- Confirm live video streaming
- Practice the user decision flow

## 📋 Documentation Index

### 🛠️ Setup Guides
- **[Directory Guide](docs/setup/directory-guide.md)** - What each folder contains
- **[Arduino Setup](docs/setup/arduino-setup.md)** - Install and configure Arduino IDE
- **[Firmware Upload](docs/setup/firmware-upload.md)** - Program your ESP32-CAM
- **[First Time Setup](docs/setup/first-time-setup.md)** - Complete configuration guide

### 🔌 Hardware Guides  
- **[Component List](docs/hardware/components.md)** - Everything you need to buy
- **[Wiring Diagrams](docs/hardware/wiring-guide.md)** - How to connect everything
- **[Assembly Guide](docs/hardware/assembly.md)** - Physical construction tips
- **[Power Supply Guide](docs/hardware/power-guide.md)** - Critical power requirements

### 📱 Software Guides
- **[Android App](docs/software/android-app.md)** - Install and use the mobile app
- **[Operation Manual](docs/software/operation-manual.md)** - How to use the system daily
- **[Configuration Guide](docs/software/configuration.md)** - Settings and customization

### 🔧 Troubleshooting
- **[Common Issues](docs/troubleshooting/common-issues.md)** - Most frequent problems and solutions
- **[Hardware Problems](docs/troubleshooting/hardware-debug.md)** - Component testing and debugging
- **[Software Problems](docs/troubleshooting/software-debug.md)** - Code and connectivity issues
- **[Network Issues](docs/troubleshooting/network-debug.md)** - WiFi and internet problems

### 📖 Technical Documentation
- **[System Specifications](docs/technical/specifications.md)** - Detailed technical specs
- **[API Documentation](docs/technical/api-reference.md)** - For advanced users and developers
- **[Code Architecture](docs/technical/code-structure.md)** - How the software works

## ⚠️ Important Safety Notes

### Electrical Safety
- Always disconnect power when making connections
- Double-check wiring before powering on
- Use proper power supplies (voltages matter!)
- Work in a static-free environment

### Privacy and Security
- Change default passwords immediately
- Use strong WiFi encryption (WPA2/WPA3)
- Regularly update firmware
- Keep SMS phone numbers private

### Legal Considerations
- Check local laws about security cameras
- Inform visitors about recording (if required by law)
- Respect neighbors' privacy
- Use only in areas you own/control

## 🆘 Getting Help

### Documentation
- Start with our comprehensive troubleshooting guides
- All common issues and solutions are documented
- Step-by-step debugging procedures provided

### Self-Help Resources
- Test code provided for each component
- Detailed error message explanations
- Component-by-component testing guides

### Community Support
- This is an open-source project
- Share improvements and modifications
- Help others learn and build

## 🎖️ What You'll Learn

### Electronics Skills
- Microcontroller programming (ESP32)
- Sensor interfacing (motion detection)
- Communication protocols (GSM, WiFi, HTTP)
- Power supply design and management

### Programming Skills
- Arduino C++ programming
- Android app development (Java)
- Network programming (HTTP, WebSocket)
- Real-time systems programming

### System Integration
- Hardware-software integration
- IoT device development
- Mobile app communication
- Database and file management

## 🏆 Project Benefits

### Financial
- One-time cost vs monthly subscriptions
- Much cheaper than commercial systems
- No hidden fees or service charges
- Expandable without additional licensing

### Privacy
- All data stays on your local network
- No cloud services collecting your information
- Complete control over recordings
- No external dependencies (except SMS)

### Educational
- Hands-on learning experience
- Real-world applicable skills
- Understanding of IoT concepts
- Problem-solving and debugging practice

### Practical
- Functional home security system
- Customizable for your specific needs
- Expandable with additional sensors
- Professional-quality results

## 🚦 Project Status

✅ **Complete and Tested** - All features fully implemented  
✅ **Production Ready** - Stable and reliable for daily use  
✅ **Well Documented** - Comprehensive guides for all skill levels  
✅ **Community Supported** - Open source with active development  

## 📄 License and Usage

This project is open source - feel free to:
- Build it for personal use
- Modify and improve the design
- Share your improvements with others
- Use it for educational purposes

**Not permitted:**
- Commercial sale without permission
- Claiming the design as your own
- Using for illegal surveillance

---

## 🎯 Ready to Start?

1. **Read** the [Directory Guide](docs/setup/directory-guide.md) to understand the project structure
2. **Plan** your build by reviewing the [Component List](docs/hardware/components.md) 
3. **Order** your components and gather your tools
4. **Follow** the step-by-step setup guides
5. **Build** your own SecuriCam system!

**Remember:** This project is designed for beginners, but don't hesitate to ask questions and take your time. Every expert was once a beginner, and this system will teach you valuable skills that apply to many other projects.

**Good luck, and welcome to the world of DIY electronics and IoT development!** 🚀

---
*Project: SecuriCam ESP32 Security System*  
*Documentation Version: 2.0*  
*Last Updated: August 2024*  
*Status: Ready for Publication*
