/*
 * ESP32-CAM Facial Recognition Client
 * Captures images and sends them to laptop server for facial recognition
 * 
 * Hardware: ESP32-CAM (AI-Thinker)
 * Author: ESP32-CAM Facial Recognition System
 * Version: 1.0
 */

#include "esp_camera.h"
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include "config.h"

// Camera model selection
#define CAMERA_MODEL_AI_THINKER
#include "camera_pins.h"

// Global variables
camera_fb_t * fb = NULL;
bool motionDetected = false;
unsigned long lastCaptureTime = 0;
int captureCount = 0;

// LED pins
#define STATUS_LED 33
#define FLASH_LED 4

void setup() {
  Serial.begin(115200);
  Serial.setDebugOutput(true);
  Serial.println();
  Serial.println("ESP32-CAM Facial Recognition Client Starting...");

  // Initialize LEDs
  pinMode(STATUS_LED, OUTPUT);
  pinMode(FLASH_LED, OUTPUT);
  digitalWrite(STATUS_LED, LOW);
  digitalWrite(FLASH_LED, HIGH); // Turn flash LED on always

  // Initialize camera
  if (!initCamera()) {
    Serial.println("Camera init failed");
    ESP.restart();
  }

  // Connect to WiFi
  connectToWiFi();

  // Test server connection
  testServerConnection();

  Serial.println("Setup complete. Starting image capture...");
  digitalWrite(STATUS_LED, HIGH); // Indicate ready status
}

void loop() {
  // Check WiFi connection
  if (WiFi.status() != WL_CONNECTED) {
    Serial.println("WiFi disconnected. Reconnecting...");
    connectToWiFi();
    return;
  }

  // Capture image based on interval or motion
  bool shouldCapture = false;
  
  if (MOTION_DETECTION_ENABLED) {
    if (detectMotion()) {
      shouldCapture = true;
      Serial.println("Motion detected!");
    }
  } else {
    // Time-based capture
    if (millis() - lastCaptureTime > CAPTURE_INTERVAL_MS) {
      shouldCapture = true;
    }
  }

  if (shouldCapture) {
    captureAndSendImage();
    lastCaptureTime = millis();
    delay(1000); // Prevent rapid captures
  }

  delay(100); // Small delay for stability
}

bool initCamera() {
  camera_config_t config;
  config.ledc_channel = LEDC_CHANNEL_0;
  config.ledc_timer = LEDC_TIMER_0;
  config.pin_d0 = Y2_GPIO_NUM;
  config.pin_d1 = Y3_GPIO_NUM;
  config.pin_d2 = Y4_GPIO_NUM;
  config.pin_d3 = Y5_GPIO_NUM;
  config.pin_d4 = Y6_GPIO_NUM;
  config.pin_d5 = Y7_GPIO_NUM;
  config.pin_d6 = Y8_GPIO_NUM;
  config.pin_d7 = Y9_GPIO_NUM;
  config.pin_xclk = XCLK_GPIO_NUM;
  config.pin_pclk = PCLK_GPIO_NUM;
  config.pin_vsync = VSYNC_GPIO_NUM;
  config.pin_href = HREF_GPIO_NUM;
  config.pin_sscb_sda = SIOD_GPIO_NUM;
  config.pin_sscb_scl = SIOC_GPIO_NUM;
  config.pin_pwdn = PWDN_GPIO_NUM;
  config.pin_reset = RESET_GPIO_NUM;
  config.xclk_freq_hz = 20000000;
  config.pixel_format = PIXFORMAT_JPEG;

  // Frame size and quality settings - REDUCED FOR STABILITY
  if(psramFound()){
    config.frame_size = FRAMESIZE_SVGA; // 800x600 - REDUCED from UXGA
    config.jpeg_quality = IMAGE_QUALITY;
    config.fb_count = 2;
  } else {
    config.frame_size = FRAMESIZE_VGA; // 640x480 - REDUCED from SVGA
    config.jpeg_quality = IMAGE_QUALITY + 5; // INCREASED for less memory
    config.fb_count = 1;
  }

  // Initialize camera
  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("Camera init failed with error 0x%x", err);
    return false;
  }

  // Camera sensor settings
  sensor_t * s = esp_camera_sensor_get();
  s->set_brightness(s, BRIGHTNESS);     // -2 to 2
  s->set_contrast(s, CONTRAST);         // -2 to 2
  s->set_saturation(s, SATURATION);     // -2 to 2
  s->set_special_effect(s, 0);          // 0 to 6 (0-No Effect, 1-Negative, 2-Grayscale, 3-Red Tint, 4-Green Tint, 5-Blue Tint, 6-Sepia)
  s->set_whitebal(s, 1);                // 0 = disable , 1 = enable
  s->set_awb_gain(s, 1);                // 0 = disable , 1 = enable
  s->set_wb_mode(s, 0);                 // 0 to 4 - if awb_gain enabled (0 - Auto, 1 - Sunny, 2 - Cloudy, 3 - Office, 4 - Home)
  s->set_exposure_ctrl(s, 1);           // 0 = disable , 1 = enable
  s->set_aec2(s, 0);                    // 0 = disable , 1 = enable
  s->set_ae_level(s, 0);                // -2 to 2
  s->set_aec_value(s, 300);             // 0 to 1200
  s->set_gain_ctrl(s, 1);               // 0 = disable , 1 = enable
  s->set_agc_gain(s, 0);                // 0 to 30
  s->set_gainceiling(s, (gainceiling_t)0);  // 0 to 6
  s->set_bpc(s, 0);                     // 0 = disable , 1 = enable
  s->set_wpc(s, 1);                     // 0 = disable , 1 = enable
  s->set_raw_gma(s, 1);                 // 0 = disable , 1 = enable
  s->set_lenc(s, 1);                    // 0 = disable , 1 = enable
  s->set_hmirror(s, 0);                 // 0 = disable , 1 = enable
  s->set_vflip(s, 0);                   // 0 = disable , 1 = enable
  s->set_dcw(s, 1);                     // 0 = disable , 1 = enable
  s->set_colorbar(s, 0);                // 0 = disable , 1 = enable

  Serial.println("Camera initialized successfully");
  return true;
}

void connectToWiFi() {
  // Configure static IP if enabled
  #if USE_STATIC_IP
    IPAddress local_IP;
    IPAddress gateway;
    IPAddress subnet;
    IPAddress primaryDNS;
    IPAddress secondaryDNS;
    
    local_IP.fromString(STATIC_IP);
    gateway.fromString(GATEWAY);
    subnet.fromString(SUBNET);
    primaryDNS.fromString(PRIMARY_DNS);
    secondaryDNS.fromString(SECONDARY_DNS);
    
    if (!WiFi.config(local_IP, gateway, subnet, primaryDNS, secondaryDNS)) {
      Serial.println("Static IP configuration failed!");
    } else {
      Serial.println("Static IP configuration set:");
      Serial.println("IP: " + String(STATIC_IP));
      Serial.println("Gateway: " + String(GATEWAY));
      Serial.println("Subnet: " + String(SUBNET));
    }
  #else
    Serial.println("Using DHCP for IP assignment");
  #endif
  
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  Serial.print("Connecting to WiFi");
  
  int attempts = 0;
  while (WiFi.status() != WL_CONNECTED && attempts < 20) {
    delay(500);
    Serial.print(".");
    attempts++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println();
    Serial.print("WiFi connected! IP address: ");
    Serial.println(WiFi.localIP());
    Serial.print("Gateway: ");
    Serial.println(WiFi.gatewayIP());
    Serial.print("Subnet: ");
    Serial.println(WiFi.subnetMask());
    Serial.print("DNS: ");
    Serial.println(WiFi.dnsIP());
  } else {
    Serial.println();
    Serial.println("WiFi connection failed. Restarting...");
    ESP.restart();
  }
}

bool testServerConnection() {
  HTTPClient http;
  http.begin(String(SERVER_URL) + "/health");
  http.addHeader("X-API-Key", API_KEY);
  
  int httpResponseCode = http.GET();
  
  if (httpResponseCode == 200) {
    Serial.println("Server connection test successful");
    http.end();
    return true;
  } else {
    Serial.printf("Server connection test failed. Response code: %d\n", httpResponseCode);
    http.end();
    return false;
  }
}

bool detectMotion() {
  // Simple motion detection using camera frames
  // This is a basic implementation - you can enhance with PIR sensors
  static camera_fb_t *prev_fb = NULL;
  static bool first_frame = true;
  
  if (first_frame) {
    prev_fb = esp_camera_fb_get();
    first_frame = false;
    if (prev_fb) {
      esp_camera_fb_return(prev_fb);
    }
    return false;
  }
  
  camera_fb_t *current_fb = esp_camera_fb_get();
  if (!current_fb) {
    return false;
  }
  
  bool motion_detected = false;
  
  // Simple pixel difference detection (you can improve this)
  if (prev_fb && current_fb && prev_fb->len == current_fb->len) {
    uint32_t diff_count = 0;
    uint32_t total_pixels = current_fb->len / 100; // Sample every 100th byte
    
    for (uint32_t i = 0; i < current_fb->len; i += 100) {
      if (abs(current_fb->buf[i] - prev_fb->buf[i]) > MOTION_THRESHOLD) {
        diff_count++;
      }
    }
    
    float diff_percentage = (float)diff_count / total_pixels * 100;
    if (diff_percentage > MOTION_SENSITIVITY) {
      motion_detected = true;
    }
  }
  
  if (prev_fb) {
    esp_camera_fb_return(prev_fb);
  }
  prev_fb = current_fb;
  
  return motion_detected;
}

void captureAndSendImage() {
  Serial.println("Capturing image...");
  
  // Flash LED is always on (set in setup)
  // No need to toggle flash during capture
  
  // Capture image
  camera_fb_t * fb = esp_camera_fb_get();
  
  if (!fb) {
    Serial.println("Camera capture failed");
    return;
  }
  
  Serial.printf("Image captured: %d bytes\n", fb->len);
  
  // Send image to server
  bool success = sendImageToServer(fb->buf, fb->len);
  
  if (success) {
    captureCount++;
    Serial.printf("Image sent successfully. Total captures: %d\n", captureCount);
    
    // Blink status LED to indicate success
    for (int i = 0; i < 3; i++) {
      digitalWrite(STATUS_LED, LOW);
      delay(100);
      digitalWrite(STATUS_LED, HIGH);
      delay(100);
    }
  } else {
    Serial.println("Failed to send image");
  }
  
  esp_camera_fb_return(fb);
}

bool sendImageToServer(uint8_t *image_data, size_t image_size) {
  HTTPClient http;
  http.begin(String(SERVER_URL) + "/upload");
  http.addHeader("Content-Type", "multipart/form-data; boundary=ESP32CAM");
  http.addHeader("X-API-Key", API_KEY);
  http.setTimeout(60000); // 60 second timeout for CNN processing
  
  // Create multipart form data
  String boundary = "ESP32CAM";
  String header = "--" + boundary + "\r\n";
  header += "Content-Disposition: form-data; name=\"image\"; filename=\"capture.jpg\"\r\n";
  header += "Content-Type: image/jpeg\r\n\r\n";
  String footer = "\r\n--" + boundary + "--\r\n";
  
  // Calculate total size
  int total_size = header.length() + image_size + footer.length();
  
  // Create complete payload
  uint8_t *payload = (uint8_t*)malloc(total_size);
  if (!payload) {
    Serial.println("Memory allocation failed");
    return false;
  }
  
  // Copy header
  memcpy(payload, header.c_str(), header.length());
  
  // Copy image data
  memcpy(payload + header.length(), image_data, image_size);
  
  // Copy footer
  memcpy(payload + header.length() + image_size, footer.c_str(), footer.length());
  
  // Send POST request
  int httpResponseCode = http.POST(payload, total_size);
  
  free(payload);
  
  bool success = false;
  if (httpResponseCode == 200) {
    String response = http.getString();
    Serial.println("Server response: " + response);
    success = true;
  } else {
    Serial.printf("HTTP POST failed. Response code: %d\n", httpResponseCode);
    if (httpResponseCode > 0) {
      Serial.println("Error response: " + http.getString());
    }
  }
  
  http.end();
  return success;
}

void blinkStatusLED(int times, int delay_ms) {
  for (int i = 0; i < times; i++) {
    digitalWrite(STATUS_LED, LOW);
    delay(delay_ms);
    digitalWrite(STATUS_LED, HIGH);
    delay(delay_ms);
  }
}
