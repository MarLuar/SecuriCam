/*
 * Simple ESP32-CAM Test - Basic Camera Test
 * This minimal sketch tests if the ESP32-CAM can initialize without crashing
 */

#include "esp_camera.h"
#include <WiFi.h>

// Camera model selection
#define CAMERA_MODEL_AI_THINKER
#include "camera_pins.h"

const char* ssid = "koogs";
const char* password = "koogsthegrouper";

void setup() {
  Serial.begin(115200);
  Serial.setDebugOutput(true);
  Serial.println();
  Serial.println("Simple ESP32-CAM Test Starting...");

  // Initialize camera with minimal settings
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

  // Conservative settings to prevent crashes
  config.frame_size = FRAMESIZE_VGA;  // 640x480
  config.jpeg_quality = 30;           // Higher number = lower quality, less memory
  config.fb_count = 1;                // Single frame buffer

  // Initialize camera
  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("Camera init failed with error 0x%x", err);
    return;
  }
  Serial.println("Camera initialized successfully!");

  // Test WiFi connection
  WiFi.begin(ssid, password);
  Serial.print("Connecting to WiFi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }
  Serial.println();
  Serial.print("WiFi connected! IP: ");
  Serial.println(WiFi.localIP());

  Serial.println("Setup complete. Test successful!");
}

void loop() {
  // Simple test - capture a frame every 10 seconds
  delay(10000);
  
  Serial.println("Testing camera capture...");
  camera_fb_t * fb = esp_camera_fb_get();
  
  if (!fb) {
    Serial.println("Camera capture failed");
  } else {
    Serial.printf("Camera capture successful: %d bytes\n", fb->len);
    esp_camera_fb_return(fb);
  }
}
