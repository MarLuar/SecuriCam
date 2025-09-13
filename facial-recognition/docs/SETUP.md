# ESP32-CAM Facial Recognition System - Setup Guide

This guide will walk you through setting up the complete ESP32-CAM facial recognition system, from hardware assembly to software configuration.

## Table of Contents

1. [Hardware Requirements](#hardware-requirements)
2. [Hardware Setup](#hardware-setup)
3. [Software Installation](#software-installation)
4. [Configuration](#configuration)
5. [First Run](#first-run)
6. [Adding Known Faces](#adding-known-faces)
7. [Testing](#testing)
8. [Troubleshooting](#troubleshooting)

## Hardware Requirements

### ESP32-CAM Module
- **ESP32-CAM AI-Thinker** (recommended)
- **MicroUSB to TTL Serial Adapter** for programming
- **Jumper wires** (female-to-female)
- **5V Power Supply** (minimum 2A, stable power is crucial)
- **MicroSD Card** (optional, 16GB+ for local image storage)

### Laptop/Computer
- **Ubuntu/Linux system** (tested on Ubuntu 20.04+)
- **Python 3.8+** 
- **At least 4GB RAM** (8GB+ recommended for dlib compilation)
- **WiFi connection** (same network as ESP32-CAM)
- **Webcam** (optional, for enrolling faces)

### Optional Components
- **PIR Motion Sensor** for improved motion detection
- **LED indicators** for status feedback
- **Breadboard and resistors** for prototyping

## Hardware Setup

### ESP32-CAM Wiring for Programming

Connect the ESP32-CAM to your USB-to-TTL adapter as follows:

```
ESP32-CAM    →    USB-TTL Adapter
VCC (5V)     →    5V
GND          →    GND
U0R (GPIO3)  →    TX
U0T (GPIO1)  →    RX
GPIO0        →    GND (for programming mode)
```

**Important:** 
- Connect GPIO0 to GND only during programming
- Disconnect GPIO0 from GND for normal operation
- Use a stable 5V power supply (USB power may be insufficient)

### Pin Configuration (AI-Thinker ESP32-CAM)

The following pins are used by the camera module:

```
Camera Interface Pins:
- XCLK:  GPIO0
- SIOD:  GPIO26 (SDA)
- SIOC:  GPIO27 (SCL)
- Y9:    GPIO35
- Y8:    GPIO34
- Y7:    GPIO39
- Y6:    GPIO36
- Y5:    GPIO21
- Y4:    GPIO19
- Y3:    GPIO18
- Y2:    GPIO5
- VSYNC: GPIO25
- HREF:  GPIO23
- PCLK:  GPIO22

Status LEDs:
- Flash LED: GPIO4
- Status LED: GPIO33

Available Pins:
- GPIO12, GPIO13, GPIO14, GPIO15, GPIO16 (use with caution)
```

## Software Installation

### Automatic Installation (Recommended)

1. **Clone or download** the project files to your laptop
2. **Open terminal** and navigate to the project directory
3. **Run the installation script**:
   ```bash
   cd esp32-cam-facial-recognition
   chmod +x scripts/install_dependencies.sh
   ./scripts/install_dependencies.sh
   ```

The script will:
- Install system dependencies
- Set up Python virtual environment
- Install all Python packages
- Verify the installation

### Manual Installation

If you prefer manual installation or the script fails:

1. **Install system dependencies**:
   ```bash
   sudo apt-get update
   sudo apt-get install python3 python3-pip python3-dev python3-venv
   sudo apt-get install build-essential cmake pkg-config
   sudo apt-get install libopencv-dev python3-opencv
   sudo apt-get install libdlib-dev libboost-all-dev
   sudo apt-get install libffi-dev libssl-dev
   ```

2. **Create virtual environment**:
   ```bash
   cd laptop-server
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Python packages**:
   ```bash
   pip install --upgrade pip
   pip install numpy==1.24.3
   pip install --no-cache-dir dlib==19.24.2
   pip install -r requirements.txt
   ```

## Configuration

### 1. Server Configuration

Edit `laptop-server/config.py`:

```python
# Security Settings - CHANGE THESE!
API_KEY = 'your-secure-api-key-here'  # Must match ESP32-CAM
WEB_PASSWORD = 'your-secure-password'  # Web interface password

# Network Settings
SERVER_HOST = '0.0.0.0'  # Listen on all interfaces
SERVER_PORT = 5000

# Face Recognition Settings
FACE_RECOGNITION_TOLERANCE = 0.6  # Lower = more strict
FACE_DETECTION_MODEL = 'hog'  # 'hog' or 'cnn'
```

### 2. ESP32-CAM Configuration

Edit `esp32-cam/config.h`:

```cpp
// WiFi Configuration - CHANGE THESE!
#define WIFI_SSID "Your_WiFi_Network"
#define WIFI_PASSWORD "Your_WiFi_Password"

// Server Configuration - UPDATE IP ADDRESS!
#define SERVER_URL "http://192.168.1.100:5000"  // Your laptop's IP
#define API_KEY "your-secure-api-key-here"       // Same as server

// Camera Settings (adjust as needed)
#define IMAGE_QUALITY 10          // 0-63, lower = better quality
#define CAPTURE_INTERVAL_MS 5000  // Capture every 5 seconds
#define MOTION_DETECTION_ENABLED false
#define USE_FLASH false           // Enable for low light
```

### 3. Find Your Laptop's IP Address

```bash
ip addr show | grep inet
# or
hostname -I
```

Update the `SERVER_URL` in `config.h` with your laptop's actual IP address.

## First Run

### 1. Start the Server

```bash
cd laptop-server
source venv/bin/activate
python app.py
```

You should see:
```
ESP32-CAM Face Recognition Server Configuration
Server: 0.0.0.0:5000
Known faces loaded: 0
Server will listen on 0.0.0.0:5000
```

### 2. Access Web Interface

Open your browser and go to: `http://localhost:5000`

- **Username:** (none)
- **Password:** `admin123` (default, change this!)

### 3. Program ESP32-CAM

1. **Install Arduino IDE** if not already installed
2. **Add ESP32 board support**:
   - File → Preferences → Additional Boards Manager URLs
   - Add: `https://dl.espressif.com/dl/package_esp32_index.json`
   - Tools → Board → Boards Manager → Search "ESP32" → Install

3. **Install required libraries**:
   - ArduinoJson
   - ESP32 Camera (by Espressif)

4. **Upload the code**:
   - Open `esp32-cam/esp32_cam_client.ino`
   - Select Board: "AI Thinker ESP32-CAM"
   - Connect ESP32-CAM with GPIO0 → GND
   - Upload the code
   - **Disconnect GPIO0 from GND**
   - Reset the ESP32-CAM

### 4. Verify Connection

Check the Serial Monitor (115200 baud) for:
```
ESP32-CAM Facial Recognition Client Starting...
WiFi connected! IP address: 192.168.1.123
Server connection test successful
Setup complete. Starting image capture...
```

## Adding Known Faces

### Method 1: Web Interface (Recommended)

1. Go to **Manage Faces** in the web interface
2. Click **Add New Face**
3. **Upload a clear photo** of the person
4. **Enter their name** and optional description
5. Click **Submit**

### Method 2: File System

1. Place clear face photos in `laptop-server/known_faces/`
2. Name files descriptively (e.g., `john_doe.jpg`)
3. Restart the server or click **Reload Faces**

### Face Photo Guidelines

For best recognition accuracy:
- **Clear, well-lit photos**
- **Face directly facing camera**
- **Good resolution** (at least 300x300 pixels)
- **Single person per photo**
- **Neutral expression preferred**
- **Avoid sunglasses or face coverings**

## Testing

### 1. Test ESP32-CAM Connection

The ESP32-CAM should automatically start capturing and sending images. Check:

- **Server logs** for incoming images
- **Web dashboard** for recognition results
- **ESP32-CAM Serial Monitor** for status messages

### 2. Test Face Recognition

1. **Position yourself** in front of the ESP32-CAM
2. **Wait for capture** (every 5 seconds by default)
3. **Check the dashboard** for recognition results
4. **View captured images** by clicking the eye icon

### 3. Test Motion Detection (Optional)

If motion detection is enabled:
1. **Stay still** in front of camera
2. **Move** to trigger capture
3. **Check** if motion is detected in logs

## Performance Optimization

### For Better Recognition Accuracy

- **Reduce tolerance**: Set `FACE_RECOGNITION_TOLERANCE = 0.5` (more strict)
- **Use CNN model**: Set `FACE_DETECTION_MODEL = 'cnn'` (slower but more accurate)
- **Good lighting**: Ensure adequate lighting for ESP32-CAM
- **Multiple angles**: Add multiple photos per person from different angles

### For Better Performance

- **Increase tolerance**: Set `FACE_RECOGNITION_TOLERANCE = 0.7` (less strict)
- **Use HOG model**: Set `FACE_DETECTION_MODEL = 'hog'` (faster)
- **Optimize image size**: Adjust `RESIZE_IMAGE_WIDTH = 800`
- **Limit faces**: Reduce `MAX_FACES_PER_IMAGE = 5`

## Security Considerations

### Essential Security Steps

1. **Change default passwords**:
   ```python
   API_KEY = 'use-a-strong-random-key-here'
   WEB_PASSWORD = 'use-a-strong-password'
   ```

2. **Enable HTTPS** (optional):
   ```python
   ENABLE_HTTPS = True
   ```
   Generate SSL certificates and place in `laptop-server/certs/`

3. **Restrict network access**:
   ```python
   SERVER_HOST = '127.0.0.1'  # Local only
   ```

4. **Enable rate limiting**:
   ```python
   RATE_LIMIT_PER_MINUTE = 30
   ```

### Network Security

- Use a **secure WiFi network**
- Consider **VPN** for remote access
- **Firewall rules** to restrict access
- **Regular updates** of all components

## Next Steps

Once your system is running:

1. **Monitor performance** through the dashboard
2. **Add more known faces** as needed
3. **Adjust settings** for your environment
4. **Set up alerts** (email notifications)
5. **Regular maintenance** (database cleanup)

## Getting Help

If you encounter issues:

1. **Check the logs** in `laptop-server/logs/`
2. **Review troubleshooting guide** in `TROUBLESHOOTING.md`
3. **Test components individually**
4. **Check network connectivity**
5. **Verify hardware connections**

## Success Indicators

Your system is working correctly when:

✅ ESP32-CAM connects to WiFi  
✅ Server receives health checks  
✅ Images are captured and uploaded  
✅ Known faces are recognized correctly  
✅ Web interface shows live results  
✅ Database stores recognition data  

Congratulations! Your ESP32-CAM facial recognition system is now operational.

---

*For advanced configuration and troubleshooting, see the additional documentation files in the `docs/` directory.*
