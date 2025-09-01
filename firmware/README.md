# ESP32 Camera Web Server with Video Recording

This enhanced ESP32 camera web server firmware adds comprehensive video recording functionality to your ESP32-CAM security system.

## ✨ New Features

### 📹 Video Recording
- **Start/Stop Recording**: Record video directly to SD card via HTTP commands
- **MJPEG Format**: Saves videos in Motion JPEG format for easy playback
- **Automatic File Management**: Creates sequentially numbered video files
- **Smart File Splitting**: Prevents files from becoming too large (1000 frames per file)
- **SD Card Integration**: Automatic SD card initialization and directory creation

### 🔌 HTTP API Endpoints

#### Video Recording Commands
- **Start Recording**: `GET /control?var=start_recording&val=1`
- **Stop Recording**: `GET /control?var=stop_recording&val=1`

#### Existing Camera Commands (Enhanced)
- All original camera settings and controls remain available
- LED control with improved auto-disable functionality
- Full camera configuration API maintained

### 💾 SD Card Features
- **Automatic Detection**: Supports MMC, SD, and SDHC cards
- **Directory Management**: Creates `/videos` folder automatically
- **File Naming**: Videos saved as `video_0001.mjpeg`, `video_0002.mjpeg`, etc.
- **Persistent Indexing**: File counter stored in EEPROM
- **Space Management**: Automatic file splitting to prevent large files

## 🚀 Setup Instructions

### Hardware Requirements
- ESP32-CAM board (AI-Thinker or compatible)
- MicroSD card (Class 10 recommended)
- Stable power supply (5V 2A recommended)

### Software Requirements
- Arduino IDE with ESP32 support
- Required libraries:
  - `esp_camera`
  - `ArduinoJson`
  - `FS` and `SD_MMC` (included with ESP32 core)
  - `EEPROM` (included with ESP32 core)

### Installation
1. **Load the firmware** into your ESP32-CAM:
   - Open `camerawebserver.ino` in Arduino IDE
   - Configure your WiFi credentials in the code
   - Select your ESP32-CAM board model in `board_config.h`
   - Upload to your ESP32-CAM

2. **Insert SD Card**:
   - Format SD card as FAT32
   - Insert into ESP32-CAM SD slot

3. **Power on and connect**:
   - The device will connect to WiFi
   - Note the IP address from Serial Monitor
   - Access via web browser or Android app

## 📱 Android App Integration

Your Android app now supports video recording with these new features:

### Video Recording Controls
- **Start Recording Button**: Begins video recording on ESP32-CAM
- **Stop Recording Button**: Stops recording and saves file
- **Recording Status**: Shows current recording state
- **Smart UI Updates**: Buttons enable/disable based on recording state

### API Integration
The app automatically handles:
- Port fallback (tries port 80, then 81)
- Error handling and status reporting
- UI state management during recording

## 🎯 Usage Examples

### Manual HTTP Commands
```bash
# Start recording
curl "http://192.168.1.100/control?var=start_recording&val=1"

# Stop recording  
curl "http://192.168.1.100/control?var=stop_recording&val=1"

# Check camera status
curl "http://192.168.1.100/status"
```

### Android App Usage
1. Open the Camera Settings activity
2. Use the "Start Recording" button to begin recording
3. Video is saved automatically to SD card
4. Use "Stop Recording" to finish and save the file
5. Status updates show recording progress

## 🔧 Technical Details

### Video Format
- **Container**: MJPEG (Motion JPEG)
- **Compression**: JPEG frames with size headers
- **Frame Rate**: Matches camera stream rate (typically 10-15 FPS)
- **Resolution**: Matches current camera resolution setting

### File Structure
```
/videos/
├── video_0001.mjpeg
├── video_0002.mjpeg
├── video_0003.mjpeg
└── ...
```

### Memory Management
- **Frame Buffering**: Uses existing camera frame buffers
- **SD Write Buffering**: Direct write to SD card for efficiency
- **EEPROM Storage**: Video file index persisted across reboots
- **Automatic Splitting**: Prevents memory overflow with large files

## 🛠️ Configuration

### Customizable Parameters (in `camerawebserver.ino`)
```cpp
const int maxFramesPerFile = 1000;  // Frames per video file
int videoFileIndex = 1;             // Starting file index
```

### SD Card Settings
- **Mount Point**: `/sdcard`
- **Video Directory**: `/videos`
- **File Format**: `video_NNNN.mjpeg`

## 📊 Performance

### Typical Specifications
- **Frame Rate**: 10-15 FPS during recording
- **File Size**: ~1MB per 100 frames (depends on quality/resolution)
- **SD Write Speed**: Limited by SD card class and ESP32 SPI speed
- **Simultaneous Operations**: Can stream and record simultaneously

### Optimization Tips
- Use Class 10 or better SD cards for best performance
- Lower quality settings for longer recording times
- Monitor SD card space regularly
- Consider frame rate vs. quality trade-offs

## 🔍 Troubleshooting

### Common Issues

**SD Card Not Detected**
- Check SD card formatting (FAT32)
- Verify SD card insertion
- Check power supply stability

**Recording Fails to Start**
- Ensure SD card has sufficient space
- Check SD card write permissions
- Verify `/videos` directory exists

**Poor Recording Quality**
- Adjust camera quality settings
- Check lighting conditions
- Verify stable power supply

**File Corruption**
- Don't remove power during recording
- Ensure proper stop recording procedure
- Use quality SD cards

### Serial Monitor Debug
Enable debug output to monitor:
- SD card initialization
- Recording start/stop events
- File creation and writing
- Error conditions

## 📝 API Reference

### Video Recording Commands
| Command | URL | Description |
|---------|-----|-------------|
| Start Recording | `/control?var=start_recording&val=1` | Begin video recording |
| Stop Recording | `/control?var=stop_recording&val=1` | Stop and save recording |

### Response Codes
- **200 OK**: Command successful
- **500 Error**: Command failed (check Serial output)

### JSON Status Fields
The `/status` endpoint now includes recording state information in the camera status JSON response.

## 🔐 Security Considerations

- **Network Security**: Use WPA2 WiFi encryption
- **Access Control**: Consider implementing authentication
- **Storage Security**: SD card contents are not encrypted
- **Physical Security**: Secure ESP32-CAM device placement

## 🎉 Conclusion

Your ESP32-CAM security system now features full video recording capabilities with seamless integration between the ESP32 firmware and Android app. Videos are automatically saved to SD card with proper file management and can be controlled remotely via HTTP API or the Android app interface.

The system maintains all original camera web server functionality while adding robust video recording features for comprehensive security monitoring.
