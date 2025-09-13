# ESP32 Security System - Project Structure

This document describes the organization of files and directories in this repository.

## 📁 Root Directory Structure

```
esp32-security-system/
├── 📄 README.md                    # Main project documentation
├── 📄 STRUCTURE.md                 # This file - project organization guide
├── 📄 .gitignore                   # Git ignore patterns
├── 📄 build.gradle                 # Main Gradle build configuration
├── 📄 APK_INSTALLATION_GUIDE.md    # Android app installation guide
├── 📄 ARDUINO_SERIAL_MONITOR_GUIDE.md # Arduino IDE setup guide
├── 📄 FACE_RECOGNITION_INTEGRATION.md # Face recognition feature docs
├── 📄 INTEGRATION_GUIDE.md         # System integration instructions
├── 📄 SERIAL_MONITOR_QUICK_REFERENCE.md # Serial debugging reference
├── 📄 test_esp32_communication.sh  # ESP32 communication test script
├── 📄 test_integration.py          # Python integration test script
│
├── 📁 android-app/                 # Android mobile application
│   ├── 📄 AndroidManifest.xml      # App manifest and permissions
│   ├── 📄 build.gradle             # Android build configuration
│   ├── 📄 gradle.properties        # Gradle build properties
│   ├── 📄 gradlew                  # Gradle wrapper (Linux/Mac)
│   ├── 📄 gradlew.bat              # Gradle wrapper (Windows)
│   ├── 📄 settings.gradle          # Gradle settings
│   └── 📁 src/                     # Android source code
│       ├── 📁 main/java/           # Java source files
│       └── 📁 main/res/            # Android resources (layouts, images)
│
├── 📁 bin/                         # Binary executables
│   └── 📄 arduino-cli              # Arduino command-line interface
│
├── 📁 docs/                        # Original documentation structure
│   └── 📁 hardware/                # Hardware documentation
│       ├── 📄 assembly.md          # Assembly instructions
│       ├── 📄 components.md        # Component specifications
│       └── 📄 wiring-guide.md      # Wiring diagrams and guides
│
├── 📁 documentation/               # Additional documentation (organized)
│   ├── 📁 setup/                   # Setup and configuration guides
│   │   ├── 📄 Circuit_Diagram.md   # Circuit diagram documentation
│   │   ├── 📄 NETWORK_CONFIGURATION.md # Network setup guide
│   │   ├── 📄 NETWORK_QUICK_START.md   # Quick network setup
│   │   ├── 📄 PACKAGE_CONTENTS.md      # Package contents overview
│   │   └── 📄 FACE_RECOGNITION_INTEGRATION_COMPLETE.md # Face recognition setup
│   └── 📁 windows/                 # Windows-specific documentation
│       ├── 📄 README_WINDOWS.md    # Windows setup overview
│       ├── 📄 WINDOWS_COMMANDS.md  # Windows command reference
│       ├── 📄 WINDOWS_DLIB_FIX.md  # Windows dlib troubleshooting
│       ├── 📄 WINDOWS_SETUP.md     # Detailed Windows setup
│       └── 📄 requirements_windows.txt # Windows Python requirements
│
├── 📁 facial-recognition/          # Advanced facial recognition system
│   ├── 📄 README.md                # Facial recognition system guide
│   ├── 📁 esp32-cam/               # ESP32-CAM firmware for face recognition
│   ├── 📁 server/                  # Full server system with database
│   ├── 📁 portable/                # Lightweight standalone system
│   ├── 📁 scripts/                 # Installation and testing utilities
│   └── 📁 docs/                    # Facial recognition documentation
│
├── 📁 firmware/                    # ESP32 firmware code
│   └── 📁 camerawebserver/         # ESP32-CAM web server firmware
│       └── 📄 camerawebserver.ino  # Main ESP32 Arduino sketch
│
├── 📁 hardware/                    # Hardware-related files
│   └── 📁 diagrams/                # Circuit diagrams and schematics
│       ├── 📄 ESP32_Security_Circuit_Diagram.png # Main circuit diagram
│       ├── 📄 hardware_schematic.svg            # Hardware schematic (SVG)
│       ├── 📄 view_schematic.html              # HTML schematic viewer
│       └── 📄 generate_circuit_diagram.py     # Circuit diagram generator
│
├── 📁 integration/                 # Python integration system
│   ├── 📄 config.json              # Integration configuration
│   ├── 📄 esp32_stream_bridge.py   # Main integration bridge
│   ├── 📄 find_esp32.py           # ESP32 device discovery
│   ├── 📄 flash_control.py        # Flash/LED control
│   ├── 📄 start_integrated_system.py # System startup script
│   ├── 📄 start_system.sh         # Linux system startup
│   ├── 📄 network_setup.sh        # Network configuration script
│   ├── 📄 esp32_bridge.log        # Bridge communication logs
│   ├── 📄 integrated_system.log   # System operation logs
│   └── 📁 __pycache__/            # Python compiled bytecode
│
├── 📁 pir_test/                    # PIR sensor testing code
│
├── 📁 scripts/                     # Utility scripts (organized)
│   ├── 📁 linux/                   # Linux/Unix scripts
│   │   ├── 📄 configure_network_linux.sh # Linux network configuration
│   │   ├── 📄 find_esp32.sh            # Find ESP32 devices (Linux)
│   │   └── 📄 update_esp32_ip.sh       # Update ESP32 IP (Linux)
│   └── 📁 windows/                 # Windows scripts and installers
│       ├── 📄 INSTALL_WINDOWS.bat      # Windows installation script
│       ├── 📄 configure_network_windows.bat # Windows network config
│       ├── 📄 find_esp32_windows.bat       # Find ESP32 devices (Windows)
│       ├── 📄 start_system_windows.bat     # Start system (Windows)
│       └── 📄 update_esp32_ip_windows.bat  # Update ESP32 IP (Windows)
│
└── 📁 sim800l_test/               # SIM800L GSM module testing code
```

## 🎯 Directory Purpose Guide

### Core System Files
- **Root directory**: Main documentation and configuration files
- **firmware/**: ESP32-CAM Arduino code for camera and sensor control
- **android-app/**: Complete Android application source code
- **integration/**: Python system for connecting ESP32 with face recognition

### Platform-Specific Organization
- **scripts/linux/**: All Linux/Unix shell scripts and utilities
- **scripts/windows/**: All Windows batch files and installers
- **documentation/windows/**: Windows-specific setup guides and troubleshooting

### Hardware and Documentation
- **hardware/diagrams/**: All circuit diagrams, schematics, and related tools
- **documentation/setup/**: Setup guides and configuration documentation
- **docs/hardware/**: Original detailed hardware documentation

### Testing and Development
- **pir_test/**: PIR motion sensor testing and calibration code
- **sim800l_test/**: GSM module testing and configuration code
- **bin/**: Binary executables and command-line tools

## 🚀 Getting Started

1. **Hardware Setup**: Start with `docs/hardware/` for component information
2. **Quick Start**: Check `documentation/setup/NETWORK_QUICK_START.md`
3. **Platform Setup**:
   - **Linux**: Use scripts in `scripts/linux/`
   - **Windows**: Use scripts in `scripts/windows/` and guides in `documentation/windows/`
4. **Integration**: Follow `INTEGRATION_GUIDE.md` for complete system setup

## 🔧 Development Workflow

1. **ESP32 Development**: Work in `firmware/camerawebserver/`
2. **Android Development**: Work in `android-app/`
3. **Python Integration**: Work in `integration/`
4. **Testing**: Use individual test directories for component testing

## 📝 Documentation Updates

When adding new files or features:
1. Update this structure guide
2. Update the main README.md if needed
3. Add appropriate documentation in `documentation/setup/`
4. Ensure platform-specific guides are updated in respective directories

---
*This structure is designed for clear organization, easy navigation, and platform-specific development support.*
