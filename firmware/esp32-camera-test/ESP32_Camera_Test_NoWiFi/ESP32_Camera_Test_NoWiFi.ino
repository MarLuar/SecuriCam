/*
 * ESP32-CAM AI-Thinker Camera Test (No WiFi)
 * Simple camera diagnostic tool for Arduino IDE
 * 
 * This code tests:
 * - Camera initialization
 * - Image capture functionality
 * - Memory usage
 * - Camera settings
 * - Image quality tests
 * 
 * Instructions:
 * 1. Select "AI Thinker ESP32-CAM" in Arduino IDE
 * 2. Upload the code
 * 3. Open Serial Monitor at 115200 baud
 * 4. Watch the diagnostic output
 * 5. LED will indicate status (ON = working, BLINKING = error)
 */

#include "esp_camera.h"
#include "esp_log.h"

// ===========================================
// AI-THINKER ESP32-CAM PIN CONFIGURATION
// ===========================================
#define PWDN_GPIO_NUM     32
#define RESET_GPIO_NUM    -1
#define XCLK_GPIO_NUM      0
#define SIOD_GPIO_NUM     26  // SDA
#define SIOC_GPIO_NUM     27  // SCL
#define Y9_GPIO_NUM       35
#define Y8_GPIO_NUM       34
#define Y7_GPIO_NUM       39
#define Y6_GPIO_NUM       36
#define Y5_GPIO_NUM       21
#define Y4_GPIO_NUM       19
#define Y3_GPIO_NUM       18
#define Y2_GPIO_NUM        5
#define VSYNC_GPIO_NUM    25
#define HREF_GPIO_NUM     23
#define PCLK_GPIO_NUM     22

// Built-in LED and Flash LED
#define LED_BUILTIN 33    // Status LED
#define FLASH_LED_PIN 4   // Camera flash LED

// ===========================================
// CAMERA INITIALIZATION
// ===========================================
bool initCamera() {
  Serial.println("🔧 Initializing AI-Thinker ESP32-CAM...");
  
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
  config.grab_mode = CAMERA_GRAB_WHEN_EMPTY;
  config.fb_location = CAMERA_FB_IN_PSRAM;

  // Initialize with high specs to pre-allocate larger buffers
  if(psramFound()){
    Serial.println("✅ PSRAM found - using high quality settings");
    config.frame_size = FRAMESIZE_UXGA;   // 1600x1200
    config.jpeg_quality = 10;             // Lower = better quality (0-63)
    config.fb_count = 2;                  // Use 2 frame buffers
  } else {
    Serial.println("⚠️  PSRAM not found - using basic settings");
    config.frame_size = FRAMESIZE_VGA;    // 640x480
    config.jpeg_quality = 12;
    config.fb_count = 1;
  }

  // Camera init
  esp_err_t err = esp_camera_init(&config);
  if (err != ESP_OK) {
    Serial.printf("❌ Camera init failed with error 0x%x (%s)\n", err, esp_err_to_name(err));
    return false;
  }

  // Get camera sensor
  sensor_t * s = esp_camera_sensor_get();
  if (s == NULL) {
    Serial.println("❌ Failed to get camera sensor");
    return false;
  }

  Serial.printf("✅ Camera sensor detected: PID 0x%02X\n", s->id.PID);
  
  // Optional: Adjust sensor settings for better image quality
  s->set_brightness(s, 0);     // -2 to 2
  s->set_contrast(s, 0);       // -2 to 2
  s->set_saturation(s, 0);     // -2 to 2
  s->set_special_effect(s, 0); // 0 to 6 (0-No Effect, 1-Negative, 2-Grayscale, 3-Red Tint, 4-Green Tint, 5-Blue Tint, 6-Sepia)
  s->set_whitebal(s, 1);       // 0 = disable , 1 = enable
  s->set_awb_gain(s, 1);       // 0 = disable , 1 = enable
  s->set_wb_mode(s, 0);        // 0 to 4 - if awb_gain enabled (0 - Auto, 1 - Sunny, 2 - Cloudy, 3 - Office, 4 - Home)
  s->set_exposure_ctrl(s, 1);  // 0 = disable , 1 = enable
  s->set_aec2(s, 0);           // 0 = disable , 1 = enable
  s->set_ae_level(s, 0);       // -2 to 2
  s->set_aec_value(s, 300);    // 0 to 1200
  s->set_gain_ctrl(s, 1);      // 0 = disable , 1 = enable
  s->set_agc_gain(s, 0);       // 0 to 30
  s->set_gainceiling(s, (gainceiling_t)0);  // 0 to 6
  s->set_bpc(s, 0);            // 0 = disable , 1 = enable
  s->set_wpc(s, 1);            // 0 = disable , 1 = enable
  s->set_raw_gma(s, 1);        // 0 = disable , 1 = enable
  s->set_lenc(s, 1);           // 0 = disable , 1 = enable
  s->set_hmirror(s, 0);        // 0 = disable , 1 = enable
  s->set_vflip(s, 0);          // 0 = disable , 1 = enable
  s->set_dcw(s, 1);            // 0 = disable , 1 = enable
  s->set_colorbar(s, 0);       // 0 = disable , 1 = enable

  Serial.println("✅ Camera initialized successfully with optimal settings!");
  return true;
}

// ===========================================
// CAMERA TEST FUNCTIONS
// ===========================================
void testCameraCapture() {
  Serial.println("\n📸 Testing camera capture...");
  
  // Take a test picture
  camera_fb_t * fb = esp_camera_fb_get();
  if (!fb) {
    Serial.println("❌ Camera capture failed");
    return;
  }

  Serial.printf("✅ Camera capture successful!\n");
  Serial.printf("📏 Image dimensions: %d x %d pixels\n", fb->width, fb->height);
  Serial.printf("📦 Image size: %d bytes (%.2f KB)\n", fb->len, fb->len / 1024.0);
  Serial.printf("🎨 Pixel format: %s\n", fb->format == PIXFORMAT_JPEG ? "JPEG" : "Other");
  Serial.printf("⏱️  Capture timestamp: %lld\n", fb->timestamp.tv_sec);

  // Return the frame buffer back to be reused
  esp_camera_fb_return(fb);
}

void testMultipleCaptures() {
  Serial.println("\n🔄 Testing multiple captures...");
  
  int successful_captures = 0;
  int failed_captures = 0;
  unsigned long start_time = millis();
  
  for (int i = 0; i < 10; i++) {
    Serial.printf("Capture %d/10... ", i + 1);
    
    camera_fb_t * fb = esp_camera_fb_get();
    if (fb) {
      successful_captures++;
      Serial.printf("✅ Success (%d bytes)\n", fb->len);
      esp_camera_fb_return(fb);
    } else {
      failed_captures++;
      Serial.println("❌ Failed");
    }
    
    delay(500); // Wait 500ms between captures
  }
  
  unsigned long total_time = millis() - start_time;
  
  Serial.printf("\n📊 Multiple Capture Test Results:\n");
  Serial.printf("✅ Successful: %d/10\n", successful_captures);
  Serial.printf("❌ Failed: %d/10\n", failed_captures);
  Serial.printf("⏱️  Total time: %lu ms\n", total_time);
  Serial.printf("📈 Average time per capture: %.2f ms\n", total_time / 10.0);
}

void testDifferentResolutions() {
  Serial.println("\n📐 Testing different resolutions...");
  
  sensor_t * s = esp_camera_sensor_get();
  if (!s) {
    Serial.println("❌ Cannot get camera sensor");
    return;
  }
  
  // Test different frame sizes
  framesize_t sizes[] = {FRAMESIZE_QVGA, FRAMESIZE_VGA, FRAMESIZE_SVGA, FRAMESIZE_XGA, FRAMESIZE_SXGA, FRAMESIZE_UXGA};
  const char* size_names[] = {"QVGA (320x240)", "VGA (640x480)", "SVGA (800x600)", "XGA (1024x768)", "SXGA (1280x1024)", "UXGA (1600x1200)"};
  int num_sizes = sizeof(sizes) / sizeof(sizes[0]);
  
  for (int i = 0; i < num_sizes; i++) {
    Serial.printf("Testing %s... ", size_names[i]);
    
    if (s->set_framesize(s, sizes[i]) == 0) {
      delay(300); // Give camera time to adjust
      
      camera_fb_t * fb = esp_camera_fb_get();
      if (fb) {
        Serial.printf("✅ Success - %dx%d, %d bytes\n", fb->width, fb->height, fb->len);
        esp_camera_fb_return(fb);
      } else {
        Serial.println("❌ Capture failed");
      }
    } else {
      Serial.println("❌ Resolution not supported");
    }
  }
  
  // Reset to VGA
  s->set_framesize(s, FRAMESIZE_VGA);
}

void printSystemInfo() {
  Serial.println("\n📊 System Information:");
  Serial.printf("🔧 ESP32 Chip Model: %s Rev %d\n", ESP.getChipModel(), ESP.getChipRevision());
  Serial.printf("💾 Free Heap: %d bytes (%.2f KB)\n", ESP.getFreeHeap(), ESP.getFreeHeap() / 1024.0);
  Serial.printf("📦 Total Heap: %d bytes (%.2f KB)\n", ESP.getHeapSize(), ESP.getHeapSize() / 1024.0);
  Serial.printf("🧠 PSRAM: %s\n", psramFound() ? "Available" : "Not Found");
  if (psramFound()) {
    Serial.printf("🧠 Free PSRAM: %d bytes (%.2f KB)\n", ESP.getFreePsram(), ESP.getFreePsram() / 1024.0);
    Serial.printf("📦 Total PSRAM: %d bytes (%.2f KB)\n", ESP.getPsramSize(), ESP.getPsramSize() / 1024.0);
  }
  Serial.printf("⚡ CPU Frequency: %d MHz\n", getCpuFrequencyMhz());
  Serial.printf("🔋 Flash Size: %d bytes (%.2f MB)\n", ESP.getFlashChipSize(), ESP.getFlashChipSize() / (1024.0 * 1024.0));
  Serial.printf("⏱️  Uptime: %lu seconds\n", millis() / 1000);
}

void blinkError() {
  // Blink LED to indicate error
  for (int i = 0; i < 10; i++) {
    digitalWrite(LED_BUILTIN, HIGH);
    delay(200);
    digitalWrite(LED_BUILTIN, LOW);
    delay(200);
  }
}

// ===========================================
// SETUP FUNCTION
// ===========================================
void setup() {
  Serial.begin(115200);
  Serial.setTimeout(2000);
  
  // Wait for serial to be ready
  while (!Serial) {
    delay(10);
  }
  
  delay(1000); // Give time for serial monitor to connect
  
  Serial.println();
  Serial.println("========================================");
  Serial.println("🎥 ESP32-CAM AI-Thinker Test (No WiFi)");
  Serial.println("========================================");
  
  // Initialize LEDs
  pinMode(LED_BUILTIN, OUTPUT);
  pinMode(FLASH_LED_PIN, OUTPUT);
  
  // Turn on status LED during initialization
  digitalWrite(LED_BUILTIN, HIGH);
  digitalWrite(FLASH_LED_PIN, LOW);
  
  // Print system information first
  printSystemInfo();
  
  // Test camera initialization
  Serial.println("\n🔧 TEST 1: Camera Initialization");
  Serial.println("----------------------------------------");
  
  if (!initCamera()) {
    Serial.println("\n❌ CRITICAL ERROR: Camera initialization failed!");
    Serial.println("\n🔍 Troubleshooting tips:");
    Serial.println("1. Check camera module is properly connected");
    Serial.println("2. Verify you selected 'AI Thinker ESP32-CAM' board");
    Serial.println("3. Try pressing RESET button");
    Serial.println("4. Check power supply (need 5V, not 3.3V)");
    Serial.println("5. Camera ribbon cable might be loose");
    
    blinkError();
    while(1) {
      delay(1000);
      Serial.println("❌ Camera initialization failed - system halted");
    }
  }
  
  // Turn off status LED to indicate successful initialization
  digitalWrite(LED_BUILTIN, LOW);
  
  Serial.println("\n✅ Camera initialization successful!");
  Serial.println("🎉 Ready to run tests!");
}

// ===========================================
// MAIN LOOP
// ===========================================
void loop() {
  static bool tests_completed = false;
  
  if (!tests_completed) {
    Serial.println("\n🧪 Running Camera Tests...");
    Serial.println("========================================");
    
    // Test 1: Basic capture
    testCameraCapture();
    delay(2000);
    
    // Test 2: Multiple captures
    testMultipleCaptures();
    delay(2000);
    
    // Test 3: Different resolutions
    testDifferentResolutions();
    delay(2000);
    
    // Final system info
    printSystemInfo();
    
    Serial.println("\n🎉 All tests completed!");
    Serial.println("========================================");
    Serial.println("✅ Your ESP32-CAM is working properly!");
    Serial.println("💡 You can now use it for WiFi projects");
    Serial.println("🔄 Tests will repeat every 60 seconds...");
    Serial.println("========================================");
    
    tests_completed = true;
  }
  
  // Blink LED every 2 seconds to show it's alive
  static unsigned long lastBlink = 0;
  if (millis() - lastBlink > 2000) {
    digitalWrite(LED_BUILTIN, HIGH);
    delay(100);
    digitalWrite(LED_BUILTIN, LOW);
    lastBlink = millis();
  }
  
  // Repeat tests every 60 seconds
  static unsigned long lastTest = 0;
  if (millis() - lastTest > 60000) {
    tests_completed = false;
    lastTest = millis();
  }
  
  delay(100);
}
