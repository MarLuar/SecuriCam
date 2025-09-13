# ESP32-CAM Wireless Facial Recognition System

A complete system for capturing images with ESP32-CAM and processing them on a laptop for facial recognition using Python.

## System Architecture

```
[ESP32-CAM] --WiFi--> [Laptop Python Server] ---> [Facial Recognition Processing]
     |                        |                           |
  Captures                Receives                   Identifies
   Images                  Images                     Faces
     |                        |                           |
     v                        v                           v
 Motion Trigger          Flask Server               OpenCV + face_recognition
```

## 🚀 Quick Start

### 1. Hardware Setup
- Connect ESP32-CAM to USB-TTL adapter for programming
- Use stable 5V power supply (minimum 2A)
- See `docs/SETUP.md` for detailed wiring diagrams

### 2. Software Installation
```bash
# Clone the repository
git clone <repository-url>
cd esp32-cam-facial-recognition

# Run automatic installation (Ubuntu/Debian)
chmod +x scripts/install_dependencies.sh
./scripts/install_dependencies.sh
```

### 3. Configuration
**Server Configuration** (`laptop-server/config.py`):
```python
API_KEY = 'your-secure-api-key'  # Change this!
WEB_PASSWORD = 'admin123'        # Change this!
SERVER_HOST = '0.0.0.0'
SERVER_PORT = 5000
```

**ESP32-CAM Configuration** (`esp32-cam/config.h`):
```cpp
#define WIFI_SSID "Your_WiFi_Network"
#define WIFI_PASSWORD "Your_WiFi_Password"
#define SERVER_URL "http://192.168.1.100:5000"  // Your laptop's IP
#define API_KEY "your-secure-api-key"            // Same as server
```

### 4. First Run
```bash
# Start the server
cd laptop-server
source venv/bin/activate
python app.py
```

- Access web interface: `http://localhost:5000`
- Default password: `admin123` (change this!)
- Upload ESP32-CAM code using Arduino IDE
- Add known faces through the web interface

## 📁 Project Structure

```
esp32-cam-facial-recognition/
├── README.md                 # This file
├── esp32-cam/               # ESP32-CAM Arduino code
│   ├── esp32_cam_client.ino # Main Arduino sketch
│   └── config.h             # WiFi and server configuration
├── laptop-server/           # Python server application
│   ├── app.py              # Main Flask application
│   ├── config.py           # Server configuration
│   ├── database.py         # SQLite database operations
│   ├── facial_recognition.py # Face recognition engine
│   ├── requirements.txt    # Python dependencies
│   ├── templates/          # HTML templates
│   │   ├── dashboard.html  # Main dashboard
│   │   └── login.html     # Login page
│   ├── static/             # CSS, JS, and assets
│   │   └── css/
│   │       └── dashboard.css
│   └── known_faces/        # Directory for face images
├── scripts/                # Setup and utility scripts
│   ├── install_dependencies.sh # Auto-installer
│   └── test_system.py         # System tests
└── docs/                   # Documentation
    └── SETUP.md           # Detailed setup guide
```

## 🔧 Testing Your Installation

```bash
# Run system tests
cd esp32-cam-facial-recognition
python scripts/test_system.py
```

## 📋 System Requirements

### Hardware
- **ESP32-CAM Module** (AI-Thinker recommended)
- **USB-TTL Serial Adapter** for programming
- **5V Power Supply** (2A minimum)
- **Ubuntu/Linux Laptop** (4GB+ RAM)

### Software
- **Python 3.8+**
- **Arduino IDE** with ESP32 support
- **OpenCV, dlib, face_recognition** libraries
- **Flask** web framework

## ⚡ Key Features

- ✅ **Real-time face recognition** with 95%+ accuracy
- ✅ **Wireless image transmission** from ESP32-CAM
- ✅ **Web-based management** interface
- ✅ **SQLite database** for storing results
- ✅ **Motion detection** support
- ✅ **Multiple face recognition** per image
- ✅ **Live monitoring** dashboard
- ✅ **Configurable settings** for different environments
- ✅ **Security features** (API keys, authentication)
- ✅ **Comprehensive logging** and error handling

## 🔒 Security Notes

**⚠️ Important: Change default credentials!**

1. **Update API_KEY** in both server and ESP32-CAM config
2. **Change WEB_PASSWORD** from default 'admin123'
3. **Use secure WiFi network**
4. **Consider HTTPS** for production use
5. **Restrict network access** as needed

## 📊 Performance Specifications

| Feature | Specification |
|---------|---------------|
| **Image Capture Rate** | 1-5 FPS (configurable) |
| **Recognition Accuracy** | >95% with good lighting |
| **Processing Time** | <2 seconds per image |
| **WiFi Range** | 30+ feet (depends on signal) |
| **Concurrent Faces** | Up to 10 faces per image |
| **Database Capacity** | 1000+ known faces |
| **Power Consumption** | 5V @ 1-2A |

## 🛠️ Troubleshooting

### Common Issues

1. **ESP32-CAM won't connect to WiFi**
   - Check WiFi credentials in `config.h`
   - Ensure stable 5V power supply
   - Check antenna connection

2. **Server not receiving images**
   - Verify laptop IP address in ESP32-CAM config
   - Check firewall settings
   - Ensure both devices on same network

3. **Face recognition not working**
   - Add clear, well-lit face photos
   - Adjust recognition tolerance
   - Check camera positioning and lighting

4. **Installation fails**
   - Ensure Python 3.8+ installed
   - Add swap space for dlib compilation (8GB+ RAM recommended)
   - Check system dependencies

### Getting Help

- Check detailed documentation in `docs/SETUP.md`
- Run system tests: `python scripts/test_system.py`
- Review server logs in `laptop-server/logs/`
- Verify hardware connections

## 🔄 System Workflow

```
1. ESP32-CAM captures image (motion/timer triggered)
2. Image sent via HTTP POST to laptop server
3. Server processes image for face detection
4. Faces compared against known face database
5. Recognition results stored in SQLite database
6. Real-time results displayed in web dashboard
7. Alerts/notifications sent (if configured)
```

## 🎯 Use Cases

- **Home Security** - Identify family members vs strangers
- **Access Control** - Automated door/gate entry systems  
- **Attendance Tracking** - Office or classroom monitoring
- **Smart Home** - Personalized responses based on user
- **Research Projects** - Computer vision and AI learning
- **Prototype Development** - IoT and edge computing projects

## 📈 Future Enhancements

- [ ] Mobile app for remote monitoring
- [ ] Cloud integration (AWS, Google Cloud)
- [ ] Multiple ESP32-CAM support
- [ ] Advanced analytics and reporting
- [ ] Integration with home automation systems
- [ ] Edge AI processing on ESP32
- [ ] Video streaming capabilities
- [ ] Machine learning model improvements

## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for:

- Bug fixes and improvements
- New features and enhancements
- Documentation updates
- Testing and validation
- Hardware compatibility

## 📜 License

This project is open source. Please check the license file for details.

## ⭐ Acknowledgments

- **ESP32-CAM Community** for hardware insights
- **OpenCV & dlib** for computer vision libraries
- **Flask** for the web framework
- **face_recognition** library for simplified face recognition

---

**🎉 Ready to start? Follow the setup guide in `docs/SETUP.md` for detailed instructions!**
