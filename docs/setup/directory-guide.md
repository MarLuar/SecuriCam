# Project Directory Guide

This document explains what every folder and file in the SecuriCam project contains and why it's there. Think of this as your roadmap to understanding how the project is organized.

## Main Project Structure

```
esp32-security-system/
├── 📄 README.md                    # Main project introduction (start here!)
├── 📁 docs/                        # All documentation
├── 📁 firmware/                    # ESP32 camera code
├── 📁 android-app/                 # Mobile app source code
├── 📁 pir_test/                    # Motion sensor testing code
├── 📁 sim800l_test/               # SMS module testing code
├── 📄 manage.sh                    # Build automation script
├── 📄 play_video.sh               # Video playback utility
├── 📄 build.gradle                # Android build configuration
├── 📄 gradle.properties           # Android build settings
├── 📁 gradle/                     # Android build system files
├── 📄 gradlew                     # Android build wrapper (Linux/Mac)
└── 📁 .gradle/                    # Android build cache (can delete)
```

## Documentation Structure (`docs/`)

The `docs/` folder contains all user guides and documentation, organized by purpose:

### Setup Guides (`docs/setup/`)
**What it contains:** Step-by-step instructions to get your system running

- `directory-guide.md` - This file! Explains project organization
- `arduino-setup.md` - How to install and configure Arduino IDE
- `firmware-upload.md` - How to program your ESP32-CAM  
- `first-time-setup.md` - Complete system configuration walkthrough

**When to use:** When you're building the system for the first time

### Hardware Guides (`docs/hardware/`)
**What it contains:** Everything about the physical components and connections

- `components.md` - Shopping list with prices and specifications
- `wiring-guide.md` - Detailed connection diagrams with ASCII art
- `assembly.md` - How to physically put everything together
- `power-guide.md` - Critical power supply requirements and safety

**When to use:** When wiring components or troubleshooting hardware issues

### Software Guides (`docs/software/`)
**What it contains:** How to use the system after it's built

- `android-app.md` - Install and use the mobile app
- `operation-manual.md` - Day-to-day usage instructions
- `configuration.md` - How to change settings and customize behavior

**When to use:** After hardware is working, for daily operation

### Troubleshooting (`docs/troubleshooting/`)
**What it contains:** Solutions to common problems and debugging steps

- `common-issues.md` - Most frequent problems and quick fixes
- `hardware-debug.md` - Testing individual components
- `software-debug.md` - App and connectivity problems  
- `network-debug.md` - WiFi and internet troubleshooting

**When to use:** When something isn't working as expected

### Technical Documentation (`docs/technical/`)
**What it contains:** Advanced information for developers and curious users

- `specifications.md` - Detailed technical specifications
- `api-reference.md` - HTTP endpoints and communication protocols
- `code-structure.md` - How the software is organized internally

**When to use:** For advanced customization or contributing to the project

## Code Directories

### ESP32 Firmware (`firmware/`)
**What it contains:** The main program that runs on the ESP32-CAM

```
firmware/
├── 📁 camerawebserver/             # Main firmware folder
│   ├── 📄 camerawebserver.ino     # Main Arduino sketch file
│   ├── 📄 camera_pins.h           # ESP32-CAM pin definitions
│   ├── 📄 README.md              # Firmware-specific documentation
│   └── 📄 libraries.txt          # List of required Arduino libraries
└── 📄 README.md                   # Overview of firmware structure
```

**Programming language:** Arduino C++ (based on C++)  
**What it does:** 
- Controls the camera and takes photos
- Manages WiFi connection and web server
- Handles motion detection from PIR sensor
- Sends SMS messages via SIM800L module
- Communicates with Android app

**When you'll modify it:** 
- To change GPIO pin assignments
- To adjust camera settings
- To modify SMS message content
- To add new sensors or features

### Android App (`android-app/`)
**What it contains:** The mobile app source code and build files

```
android-app/
├── 📁 app/                        # Main app source code
│   ├── 📁 src/                   # Java source files
│   │   └── 📁 main/
│   │       ├── 📁 java/          # Java code files
│   │       └── 📁 res/           # App resources (layouts, images)
│   ├── 📄 build.gradle          # App-specific build settings
│   └── 📄 AndroidManifest.xml   # App permissions and configuration
├── 📁 build/                     # Build output files (can delete)
└── 📄 build.gradle               # Project build configuration
```

**Programming language:** Java with Android SDK  
**What it does:**
- Shows live camera feed from ESP32
- Receives motion detection alerts  
- Provides "Known/Unknown person" decision interface
- Allows remote configuration of WiFi and phone numbers
- Manages connection to ESP32 web server

**When you'll modify it:**
- To change the user interface
- To add new features or settings
- To modify alert behavior
- To customize appearance

## Testing Code

### PIR Motion Sensor Test (`pir_test/`)
**What it contains:** Simple code to test if your motion sensor is working

- `pir_test.ino` - Arduino sketch that prints "MOTION DETECTED!" when sensor triggers

**When to use:** When first setting up motion detection or troubleshooting PIR sensor issues

### SIM800L SMS Test (`sim800l_test/`)
**What it contains:** Basic code to test SMS sending functionality

- `sim800l_test.ino` - Arduino sketch that sends a test SMS message

**When to use:** When setting up SMS functionality or debugging GSM module problems

## Build and Configuration Files

### Android Build System
- `build.gradle` - Main Android project build configuration
- `gradle.properties` - Build settings and Android SDK versions
- `gradlew` - Gradle wrapper script (runs build commands)
- `gradle/` - Gradle build system files
- `.gradle/` - Build cache directory (automatically generated, can delete)

### Utility Scripts  
- `manage.sh` - Automation script for common tasks
- `play_video.sh` - Utility for playing recorded video files

## Files You Can Safely Ignore

These files are automatically generated or only used for development:

### Android Build Files (Safe to Delete)
```
.gradle/                # Build cache - regenerated automatically
android-app/build/      # Build outputs - regenerated when building app
local.properties        # Personal development environment settings
```

### IDE Configuration Files
```
.idea/                  # Android Studio IDE settings
*.iml                   # IntelliJ module files
```

### Version Control
```
.git/                   # Git version control (if using git)
.gitignore              # Files to ignore in version control
```

## Where to Start

### For First-Time Builders:
1. **Start here:** `README.md` (main project file)
2. **Then read:** `docs/setup/directory-guide.md` (this file)
3. **Next:** `docs/hardware/components.md` - see what to buy
4. **Then:** `docs/hardware/wiring-guide.md` - learn how to connect everything

### For Troubleshooting:
1. **Hardware problems:** `docs/troubleshooting/hardware-debug.md`
2. **Software problems:** `docs/troubleshooting/software-debug.md`
3. **Common issues:** `docs/troubleshooting/common-issues.md`

### For Daily Use:
1. **Using the app:** `docs/software/android-app.md`
2. **Changing settings:** `docs/software/configuration.md`
3. **Operation guide:** `docs/software/operation-manual.md`

## File Size Information

Understanding what takes up space:

| Directory | Typical Size | Purpose |
|-----------|-------------|---------|
| `docs/` | ~500 KB | All documentation files |
| `firmware/` | ~50 KB | ESP32 source code |
| `android-app/src/` | ~200 KB | Android app source |
| `android-app/build/` | ~50 MB | Build files (can delete) |
| `.gradle/` | ~100 MB | Build cache (can delete) |

**Total project:** ~150 MB (reduces to ~1 MB if you delete build files)

## Cleaning Up Build Files

To free up space, you can safely delete these folders:
```bash
rm -rf .gradle/
rm -rf android-app/build/
rm -f local.properties
```

They will be recreated automatically when you build the Android app.

## File Naming Conventions

The project follows consistent naming patterns:

### Documentation Files
- All guides end with `.md` (Markdown format)
- Use descriptive names: `arduino-setup.md`, `wiring-guide.md`
- Organized by purpose in subfolders

### Code Files  
- Arduino files end with `.ino`
- Main files use descriptive names: `camerawebserver.ino`
- Test files include "test" in name: `pir_test.ino`

### Configuration Files
- Build files: `build.gradle`, `gradle.properties`  
- Android manifest: `AndroidManifest.xml`
- README files in each major directory

## Understanding the Organization

The project is organized like a professional software project:

### **Documentation First**
- All user information in `docs/` folder
- Organized by when you'll need it (setup → operation → troubleshooting)
- Written for beginners but complete for experts

### **Code Separation**
- Firmware (ESP32) and Android app in separate folders
- Test code isolated for easy component testing
- Build files kept separate from source code

### **Practical Layout**
- Most important file (`README.md`) at the top level
- Related files grouped together
- Clear folder names that explain their purpose

This organization makes it easy to:
- Find what you need quickly
- Understand how pieces fit together  
- Share specific parts with others
- Maintain and update the project

## Next Steps

Now that you understand the project structure:

1. **Read the main README.md** for project overview
2. **Check the component list** in `docs/hardware/components.md`
3. **Follow the Arduino setup guide** in `docs/setup/arduino-setup.md`
4. **Start with hardware wiring** using `docs/hardware/wiring-guide.md`

Remember: Every file exists for a reason, and this organization will help you build your SecuriCam system efficiently and successfully!

---
*Guide Version: 1.0*  
*Part of SecuriCam ESP32 Security System Documentation*  
*For questions about project structure, see troubleshooting guides*
