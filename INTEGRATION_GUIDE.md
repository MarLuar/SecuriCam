# ESP32 Security System - Attendance Server Integration

## Overview

This document describes the complete integration between the ESP32-based SecuriCam security system and the facial recognition attendance server. The integration allows the security system to automatically identify known students/staff and reduce false alarms.

## System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────────┐
│   ESP32-CAM     │    │  Android SecuriCam │    │  Attendance Server  │
│  Security Device│◄──►│      App           │◄──►│  (Face Recognition) │
└─────────────────┘    └──────────────────┘    └─────────────────────┘
         │                        │                        │
         │                        │                        │
    ┌────▼────┐              ┌────▼────┐              ┌────▼────┐
    │PIR Sensor│              │WiFi/HTTP│              │Database │
    │ Camera   │              │ Client  │              │Students │
    │ Buzzer   │              │   UI    │              │Face Data│
    └─────────┘              └─────────┘              └─────────┘
```

## Components

### 1. ESP32 Security System
- **Hardware:** ESP32-CAM, PIR motion sensor (GPIO 12), Buzzer (GPIO 14)
- **IP Address:** Default `10.210.171.192` (configurable)
- **Key Features:**
  - Automatic PIR motion detection
  - Camera capture and streaming
  - Real-time alarm system
  - HTTP API endpoints for integration

### 2. Android SecuriCam App
- **Package:** `com.security.esp32cam`
- **Key Features:**
  - Live camera stream viewing
  - Motion alert notifications
  - Person identification interface
  - Integration with attendance server
  - Video recording controls

### 3. Attendance Server
- **Technology:** Python Flask
- **Default Port:** 5003
- **Key Features:**
  - Facial recognition engine
  - Student database management
  - Integration API endpoints
  - Real-time person identification

## API Endpoints

### ESP32 Security System Endpoints

| Endpoint | Method | Description |
|----------|---------|-------------|
| `/` | GET | Main web interface |
| `/motion_alert` | GET | Check for pending motion alerts |
| `/motion_response` | POST | Send user decision (known/unknown person) |
| `/capture` | GET | Capture current image from camera |
| `/debug_status` | GET | Get system debug information |
| `/stream` | GET | Live MJPEG video stream (port 81) |

### Attendance Server Endpoints

| Endpoint | Method | Description |
|----------|---------|-------------|
| `/health` | GET | Server health check |
| `/api/security/check_recognition` | GET | Check for recent face recognitions |
| `/api/security/identify_current` | POST | Identify person from uploaded image |
| `/api/security/stats` | GET | Get integration statistics |
| `/api/security/student_status/<id>` | GET | Get specific student status |

## Integration Flow

### Motion Detection Workflow

1. **Motion Detected**
   - PIR sensor on ESP32 detects motion
   - ESP32 sets `motionAlertPending = true`
   - System enters `AWAITING_USER_INPUT` state

2. **Android App Polling**
   - App polls `/motion_alert` every 2 seconds
   - Receives motion alert notification
   - Enables identification buttons in UI

3. **Attendance Context Check**
   - App calls `/api/security/check_recognition?window_seconds=30`
   - Checks if any known students were recently recognized
   - Displays context information to user

4. **User Decision**
   - User selects "Known Person" or "Unknown Person"
   - App sends decision to ESP32 via `/motion_response`
   - ESP32 takes appropriate action (alarm/no alarm)

### Identification Workflow

1. **Manual Identification**
   - User selects "Identify (Attendance)" from menu
   - App captures image from ESP32 `/capture` endpoint
   - Sends image to `/api/security/identify_current`

2. **Face Recognition**
   - Attendance server processes image
   - Returns identification results
   - Indicates if person is known student/staff

3. **Result Display**
   - App shows identification results
   - Updates UI with person information
   - Provides visual feedback to user

## Configuration

### ESP32 Configuration
```cpp
// WiFi Settings
const char *ssid = "your_wifi_network";
const char *password = "your_wifi_password";

// Pin Configuration
#define PIR_PIN 12
#define BUZZER_PIN 14

// Timing Settings
#define MOTION_DEBOUNCE_TIME 2000
#define USER_RESPONSE_TIMEOUT 15000
```

### Android App Configuration
Settings stored in SharedPreferences:
- `esp32_ip`: ESP32 camera IP address
- `attendance_server_url`: Attendance server URL
- `attendance_api_key`: API key for attendance server

### Attendance Server Configuration
```python
# config.py
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 5003
API_KEY = "test-laptop-key-123"
REQUIRE_API_KEY = True
```

## Setup Instructions

### 1. ESP32 Security System Setup

1. **Hardware Assembly**
   - Connect PIR sensor to GPIO 12
   - Connect buzzer to GPIO 14
   - Flash the security firmware

2. **Network Configuration**
   - Update WiFi credentials in `camerawebserver.ino`
   - Note the assigned IP address from serial monitor

### 2. Attendance Server Setup

1. **Installation**
   ```bash
   cd portable_face_recognition
   pip install -r requirements.txt
   ```

2. **Start Server**
   ```bash
   python app.py
   ```

3. **Start Stream Bridge** (optional)
   ```bash
   python stream_bridge.py
   ```

### 3. Android App Setup

1. **Install APK**
   - Build and install the SecuriCam app
   - Grant camera and network permissions

2. **Configure Settings**
   - Set ESP32 IP address
   - Set attendance server URL
   - Configure API key

## Testing

### Automated Testing
Run the integration test script:
```bash
python test_integration.py --esp32-ip 10.210.171.192 --attendance-url http://127.0.0.1:5003
```

### Manual Testing

1. **Motion Detection Test**
   - Wave hand in front of PIR sensor
   - Verify Android app receives motion alert
   - Test both "Known" and "Unknown" person responses

2. **Identification Test**
   - Use "Identify (Attendance)" menu option
   - Verify face recognition works correctly
   - Check results display in app

3. **Integration Test**
   - Add students to attendance database
   - Trigger motion with known student present
   - Verify reduced false alarms

## API Response Examples

### Motion Alert Response
```json
{
  "motion_alert": true,
  "timeout_expired": false,
  "timestamp": 1234567890
}
```

### Recognition Check Response
```json
{
  "success": true,
  "known_person_detected": true,
  "recent_recognitions": [
    {
      "name": "John Doe",
      "student_id": "2024001",
      "confidence": 0.95,
      "timestamp": "2024-01-15T10:30:00"
    }
  ],
  "window_seconds": 30
}
```

### Identification Response
```json
{
  "success": true,
  "faces_detected": 1,
  "unknown_faces": 0,
  "is_known_person": true,
  "recognized_persons": [
    {
      "name": "Jane Smith",
      "confidence": 0.92,
      "student_info": {
        "student_id": "2024002",
        "class": "Grade 10A",
        "grade": "10"
      },
      "is_student": true
    }
  ]
}
```

## Troubleshooting

### Common Issues

1. **ESP32 Not Responding**
   - Check power supply and WiFi connection
   - Verify IP address is correct
   - Check serial monitor for errors

2. **Android App Can't Connect**
   - Verify ESP32 IP in app settings
   - Check WiFi network connectivity
   - Test endpoints with browser

3. **Attendance Server Connection Failed**
   - Verify server is running on port 5003
   - Check API key configuration
   - Review server logs for errors

4. **Face Recognition Not Working**
   - Ensure students are registered in database
   - Check image quality and lighting
   - Verify face encoding data

### Debug Commands

**ESP32 Serial Commands:**
- `help` - Show available commands
- `status` - Show system status
- `test` - Test PIR sensor
- `pir` - PIR diagnostics
- `telegram` - Test Telegram functionality

**Server Debug:**
- Check logs in `face_recognition.log`
- Use `/debug_status` endpoint
- Monitor network traffic

## Security Considerations

1. **API Key Protection**
   - Change default API keys in production
   - Use HTTPS in production environments
   - Implement rate limiting

2. **Network Security**
   - Use secured WiFi networks
   - Consider VPN for remote access
   - Regular firmware updates

3. **Data Privacy**
   - Secure student data storage
   - Regular database backups
   - Compliance with privacy laws

## Future Enhancements

1. **Enhanced Integration**
   - Real-time streaming between systems
   - Advanced AI-based person tracking
   - Multi-camera support

2. **Mobile Features**
   - Push notifications
   - Remote system control
   - Advanced settings management

3. **Server Features**
   - Web dashboard for integration
   - Advanced analytics
   - Export/import functionality

## Support

For technical support or feature requests:
- Review ESP32 serial output for hardware issues
- Check server logs for API problems
- Use the integration test script for diagnostics
- Monitor Android app logs for connectivity issues

---

**Last Updated:** January 2024
**Version:** 1.0
