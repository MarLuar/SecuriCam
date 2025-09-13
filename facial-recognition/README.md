# ESP32-CAM Facial Recognition System

Advanced facial recognition integration for the SecuriCam ESP32 Security System.

## 🔍 Overview

This facial recognition system provides three different deployment options for integrating face recognition with your ESP32-CAM security system:

1. **ESP32-CAM Firmware** - Camera client firmware for the ESP32-CAM module
2. **Server System** - Full laptop/desktop server for centralized processing
3. **Portable System** - Lightweight standalone facial recognition system

## 📁 System Components

```
facial-recognition/
├── 📁 esp32-cam/           # ESP32-CAM firmware and configuration
│   ├── camera_pins.h       # Pin configuration for different ESP32-CAM models
│   ├── config.h           # WiFi and server configuration
│   └── esp32_cam_client/   # Main ESP32-CAM client firmware
├── 📁 server/             # Laptop/Desktop server system
│   ├── app.py            # Main Flask web application
│   ├── facial_recognition.py # Face recognition engine
│   ├── database.py       # User and face data management
│   └── templates/        # Web interface templates
├── 📁 portable/          # Portable standalone system
│   ├── app.py           # Lightweight Flask application
│   ├── live_face_recognition.py # Real-time face recognition
│   ├── facial_recognition.py    # Core face recognition logic
│   └── templates/       # Simplified web interface
├── 📁 scripts/          # Installation and testing utilities
│   ├── install_dependencies.sh # Automated dependency installation
│   ├── test_system.py          # System functionality tests
│   └── test_webcam.py          # Camera connectivity tests
└── 📁 docs/            # Documentation and setup guides
    ├── FACIAL_RECOGNITION_README.md # Original system documentation
    └── SETUP.md                    # Detailed setup instructions
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
# Run the automated installation script
cd facial-recognition/scripts
chmod +x install_dependencies.sh
./install_dependencies.sh

# Or install manually
pip install -r portable/requirements.txt
```

### 2. Choose Your System

#### Option A: Portable System (Recommended for beginners)
```bash
cd facial-recognition/portable
python app.py
```
- Access web interface: http://localhost:5000
- Add faces through the web interface
- Start live face recognition

#### Option B: Full Server System
```bash
cd facial-recognition/server
python app.py
```
- More advanced features and database management
- Multi-user support with authentication
- Advanced face management tools

#### Option C: ESP32-CAM Integration
1. Flash the ESP32-CAM with firmware from `esp32-cam/esp32_cam_client/`
2. Configure WiFi and server settings in `config.h`
3. Run either the portable or server system
4. ESP32-CAM will stream to your facial recognition system

### 3. Test Your Setup
```bash
cd facial-recognition/scripts
python test_system.py    # Test all components
python test_webcam.py    # Test camera connectivity
```

## 🔧 Configuration

### ESP32-CAM Configuration
Edit `facial-recognition/esp32-cam/config.h`:
```cpp
// WiFi Configuration
#define WIFI_SSID "YourWiFiNetwork"
#define WIFI_PASSWORD "YourPassword"

// Server Configuration
#define SERVER_IP "192.168.1.100"  // Your computer's IP
#define SERVER_PORT 5000
```

### Python System Configuration
Edit `facial-recognition/portable/config.py` or `facial-recognition/server/config.py`:
```python
# Camera settings
CAMERA_INDEX = 0  # Default webcam
FRAME_WIDTH = 640
FRAME_HEIGHT = 480

# Face recognition settings
RECOGNITION_THRESHOLD = 0.6
FACE_DETECTION_SCALE = 1.1
```

## 🎯 Integration with SecuriCam

This facial recognition system integrates seamlessly with the main SecuriCam security system:

1. **Motion Detection Trigger**: When PIR sensor detects motion, it can trigger face recognition
2. **Smart Alerts**: Only send alerts for unrecognized faces
3. **Evidence Correlation**: Link face recognition results with captured photos
4. **Access Control**: Use face recognition for authorized person detection

### Integration Script
The main SecuriCam system can call the facial recognition system:
```python
# From your main SecuriCam code
import requests

def check_person(image_path):
    with open(image_path, 'rb') as img:
        response = requests.post('http://localhost:5000/recognize', 
                               files={'image': img})
        return response.json()
```

## 📱 Web Interface Features

### Face Management
- **Add New Faces**: Upload photos and assign names
- **Manage Existing**: Edit or delete face profiles
- **Bulk Operations**: Add multiple faces at once

### Live Recognition
- **Real-time Processing**: Live camera feed with face recognition
- **Recognition History**: Log of all recognition events
- **Confidence Scores**: See recognition confidence levels

### System Monitoring
- **Camera Status**: Monitor camera connectivity
- **Performance Stats**: Processing speed and accuracy metrics
- **System Health**: Resource usage and error logs

## 🔒 Privacy & Security

### Data Protection
- ✅ **Local Processing**: All face data stays on your device
- ✅ **No Cloud Services**: No external API calls or data sharing
- ✅ **Encrypted Storage**: Face encodings are stored securely
- ✅ **Access Control**: Web interface can be password protected

### Best Practices
1. **Regular Backups**: Backup face data and configurations
2. **Network Security**: Use strong WiFi passwords and network isolation
3. **Physical Security**: Secure physical access to the system
4. **Regular Updates**: Keep dependencies and firmware updated

## 🛠️ Troubleshooting

### Common Issues

#### Camera Not Detected
```bash
# Test camera connectivity
python facial-recognition/scripts/test_webcam.py

# Check available cameras
ls /dev/video*
```

#### ESP32-CAM Connection Issues
1. Check WiFi configuration in `config.h`
2. Verify server IP address and port
3. Monitor serial output for connection status
4. Check network connectivity

#### Poor Recognition Accuracy
1. Add more photos of each person (5-10 recommended)
2. Use photos with good lighting and clear face visibility
3. Adjust recognition threshold in configuration
4. Ensure camera quality and focus

#### Performance Issues
1. Reduce camera resolution in configuration
2. Increase recognition threshold to reduce processing
3. Close unnecessary applications
4. Check system resource usage

### Debug Mode
Enable detailed logging:
```bash
export FLASK_ENV=development
export FACE_DEBUG=true
python app.py
```

## 📚 Additional Resources

- **Original Documentation**: See `docs/FACIAL_RECOGNITION_README.md`
- **Setup Guide**: See `docs/SETUP.md`  
- **Main SecuriCam Docs**: See repository root documentation
- **Hardware Integration**: See `hardware/diagrams/` for wiring

## 🤝 Contributing

This facial recognition system is part of the larger SecuriCam project. Contributions welcome:

1. **Bug Reports**: Submit issues with detailed logs
2. **Feature Requests**: Suggest improvements and new features  
3. **Code Contributions**: Submit pull requests with tests
4. **Documentation**: Help improve setup guides and troubleshooting

## ⚖️ License

This facial recognition system follows the same MIT license as the main SecuriCam project. See the main repository LICENSE file for details.

---

**⚠️ Important**: This system processes and stores facial recognition data. Ensure compliance with local privacy laws and obtain appropriate consent before deploying in shared or public spaces.
