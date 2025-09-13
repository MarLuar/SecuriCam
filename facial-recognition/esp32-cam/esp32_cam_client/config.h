/*
 * ESP32-CAM Configuration File
 * Update these settings for your environment
 */

#ifndef CONFIG_H
#define CONFIG_H

// WiFi Configuration - UPDATE THESE WITH YOUR ACTUAL WIFI CREDENTIALS
#define WIFI_SSID "TP-Link_59A3"                    // Your WiFi network name
#define WIFI_PASSWORD "26282169"   // Replace with your WiFi password 

// Server Configuration - UPDATED FOR YOUR SYSTEM
#define SERVER_URL "http://192.168.0.102:5003"  // Your laptop's IP and port
#define API_KEY "test-laptop-key-123"             // Your API key from config.py

// Static IP Configuration (set USE_STATIC_IP to true to enable)
#define USE_STATIC_IP false              // Set to false for DHCP
#define STATIC_IP "192.168.50.129"         // ESP32-CAM static IP
#define GATEWAY "192.168.50.254"           // Router/gateway IP                           
#define SUBNET "255.255.255.0"          // Subnet mask
#define PRIMARY_DNS "8.8.8.8"           // Primary DNS server
#define SECONDARY_DNS "8.8.4.4"         //                                                                                                                                                                                                                                                           Secondary DNS server

// Camera Settings - REDUCED FOR STABILITY
#define IMAGE_QUALITY 20          // JPEG quality (0-63, lower is better quality) - INCREASED for less memory
#define BRIGHTNESS 0              // -2 to 2
#define CONTRAST 0                // -2 to 2  
#define SATURATION 0              // -2 to 2

// Capture Settings
#define CAPTURE_INTERVAL_MS 10000  // Capture every 10 seconds (for CNN processing)
#define MOTION_DETECTION_ENABLED false  // Set to true to enable motion detection
#define MOTION_THRESHOLD 25       // Pixel difference threshold for motion detection
#define MOTION_SENSITIVITY 5.0    // Percentage of pixels that must change
#define USE_FLASH true            // Set to true to use flash LED in low light

// Note: Pin definitions are now in camera_pins.h

#endif // CONFIG_H
