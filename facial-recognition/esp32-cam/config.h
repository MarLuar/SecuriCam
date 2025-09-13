/*
 * ESP32-CAM Configuration File
 * Update these settings for your environment
 */

#ifndef CONFIG_H
#define CONFIG_H

// WiFi Configuration - UPDATE THESE WITH YOUR ACTUAL WIFI CREDENTIALS
#define WIFI_SSID "Aloy"                    // Your WiFi network name
#define WIFI_PASSWORD "YOUR_WIFI_PASSWORD"   // Replace with your WiFi password

// Server Configuration - UPDATED FOR YOUR SYSTEM
#define SERVER_URL "http://192.168.50.234:5003"  // Your laptop's IP and port
#define API_KEY "test-laptop-key-123"             // Your API key from config.py

// Camera Settings
#define IMAGE_QUALITY 10          // JPEG quality (0-63, lower is better quality)
#define BRIGHTNESS 0              // -2 to 2
#define CONTRAST 0                // -2 to 2  
#define SATURATION 0              // -2 to 2

// Capture Settings
#define CAPTURE_INTERVAL_MS 5000  // Capture every 5 seconds (if motion detection disabled)
#define MOTION_DETECTION_ENABLED false  // Set to true to enable motion detection
#define MOTION_THRESHOLD 25       // Pixel difference threshold for motion detection
#define MOTION_SENSITIVITY 5.0    // Percentage of pixels that must change
#define USE_FLASH false           // Set to true to use flash LED in low light

// Note: Pin definitions are now in camera_pins.h

#endif // CONFIG_H
