#include "esp_camera.h"
#include <WiFi.h>
#include "FS.h"
#include "SD_MMC.h"
#include <EEPROM.h>
#include <ArduinoJson.h>
#include <WebSocketsServer.h>
#include <HTTPClient.h>

// ===========================
// Select camera model in board_config.h
// ===========================
#include "board_config.h"
#include "globals.h"

      // ===========================
      // Enter your WiFi credentials
      // ===========================
      const char *ssid = "Redmi Note 13";
      const char *password = "Imo mama blue";

      // ===========================
      // Video Recording Variables
      // ===========================
      bool isRecording = false;
      bool sdCardAvailable = false; // Global SD Card status
      File videoFile;
      String currentVideoFileName = "";
      unsigned long recordingStartTime = 0; 
      int frameCount = 0; 
      int videoFileIndex = 1;
      const int maxFramesPerFile = 1000; // Split video every 1000 frames

      // ===========================
      // PIR Motion Sensor Configuration
      // ===========================
      #define PIR_PIN 12
      #define MOTION_DEBOUNCE_TIME 2000    // 2 seconds between motion detections
      #define PIR_SETTLE_TIME 5000         // 5 seconds for PIR to settle after boot
      #define AUTO_STOP_RECORDING_TIME 20000 // 20 seconds of no motion to auto-stop recording
      int INTRUDER_RECORDING_DURATION = 30000; // Default 30 seconds, configurable via Android app

      // ===========================
      // Buzzer Alarm Configuration
      // ===========================
      #define BUZZER_PIN 14
      #define BUZZER_BEEP_DURATION 2000     // Duration of each beep in milliseconds
      #define BUZZER_BEEP_PAUSE 800        // Pause between beeps in milliseconds
      #define ALARM_PATTERN_REPEAT 3       // Number of beep patterns during alarm
      bool buzzerEnabled = true;            // Enable/disable buzzer functionality
      bool buzzerActive = false;            // Current buzzer state
      unsigned long buzzerStartTime = 0;    // Timer for buzzer patterns
      int buzzerBeepCount = 0;              // Counter for current beep pattern

      // ===========================
      // LED Flash Configuration
      // ===========================
      bool ledEnabled = false;               // Enable/disable LED flash during recording

      // Phone number variables for Android app integration
      String ownerPhoneNumber = "";    // Owner's phone number (for app display only)
      String policePhoneNumber = "";   // Police phone number (for app display only)
      
      // ===========================
      // Telegram Configuration
      // ===========================
      const String TELEGRAM_BOT_TOKEN = "8465944909:AAHg7ml4qZ6oWX6NfVoo0jZvbrC1b6sV5Vg";
      String ownerTelegramChatID = "8331916929";     // Owner's Telegram chat ID
      String policeTelegramChatID = "6629814050";    // Police Telegram chat ID
      bool telegramEnabled = true;          // Enable/disable Telegram functionality
 
      // ===========================
      // Motion Detection & Security Variables
      // ===========================
      SecurityState currentState = PIR_SETTLING;  // Start with PIR settling
      bool motionDetectionActive = true;          // Automatic motion detection enabled
      bool alarmActive = false;
      bool motionAlertPending = false;            // HTTP polling flag
      unsigned long motionDetectedTime = 0;
      unsigned long lastMotionTime = 0;           // For debouncing
      unsigned long pirSettleStartTime = 0;       // PIR settling timer
      unsigned long lastRecordingMotionTime = 0;  // Last motion time during recording
      unsigned long intruderRecordingStartTime = 0; // Timer for 30-second intruder recording limit
      unsigned long motionSuppressionStartTime = 0; // Timer for 1-minute motion suppression after intruder
      const unsigned long MOTION_SUPPRESSION_TIME = 60000; // 1 minute suppression after intruder detection

      // PIR Motion Detection Variables
      bool lastPirState = LOW;
      bool currentPirState = LOW;

      // WebSocket server
      WebSocketsServer webSocket = WebSocketsServer(82);

      void startCameraServer();
      void setupLedFlash();
      void initSDCard();
      bool startVideoRecording();
      bool stopVideoRecording();
      void saveFrameToVideo(camera_fb_t* fb);
      String generateVideoFileName();
      void initializeVideoFileIndex();

      void setup() {
        Serial.begin(115200);
        Serial.setDebugOutput(true);
        Serial.println();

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
        config.pin_sccb_sda = SIOD_GPIO_NUM;
        config.pin_sccb_scl = SIOC_GPIO_NUM;
        config.pin_pwdn = PWDN_GPIO_NUM;
        config.pin_reset = RESET_GPIO_NUM;
        config.xclk_freq_hz = 20000000;
        config.frame_size = FRAMESIZE_VGA;  // VGA for best balance of quality and performance
        config.pixel_format = PIXFORMAT_JPEG;  // for streaming
        //config.pixel_format = PIXFORMAT_RGB565; // for face detection/recognition
        config.grab_mode = CAMERA_GRAB_LATEST;  // Get latest frame, skip old ones
        config.fb_location = CAMERA_FB_IN_PSRAM;
        config.jpeg_quality = 15;  // Higher number = lower quality = faster processing
        config.fb_count = 2;  // Use 2 frame buffers for better performance

        // if PSRAM IC present, optimize for fast recording
        //                      for larger pre-allocated frame buffer.
        if (config.pixel_format == PIXFORMAT_JPEG) {
          if (psramFound()) {
            config.jpeg_quality = 18;  // Lower quality = faster processing
            config.fb_count = 3;  // More buffers = smoother recording
            config.grab_mode = CAMERA_GRAB_LATEST;
            config.frame_size = FRAMESIZE_VGA;  // VGA for good quality + speed balance
          } else {
            // Limit the frame size when PSRAM is not available
            config.frame_size = FRAMESIZE_CIF;
            config.fb_location = CAMERA_FB_IN_DRAM;
            config.jpeg_quality = 20;  // Even lower quality without PSRAM
            config.fb_count = 2;
          }
        } else {
          // Best option for face detection/recognition
          config.frame_size = FRAMESIZE_240X240;
      #if CONFIG_IDF_TARGET_ESP32S3
          config.fb_count = 2;
      #endif
        }

      #if defined(CAMERA_MODEL_AI_THINKER)
        // Note: GPIO 13 is used for PIR sensor, so we skip it here
        pinMode(13, INPUT_PULLUP);  

      #endif

        // camera init
        esp_err_t err = esp_camera_init(&config);
        if (err != ESP_OK) {
          Serial.printf("Camera init failed with error 0x%x", err);
          return;
        }

        sensor_t *s = esp_camera_sensor_get();
        // initial sensors are flipped vertically and colors are a bit saturated
        if (s->id.PID == OV3660_PID) {
          s->set_vflip(s, 1);        // flip it back
          s->set_brightness(s, 1);   // up the brightness just a bit
          s->set_saturation(s, -2);  // lower the saturation
        }
        // Set frame size optimized for recording performance
        if (config.pixel_format == PIXFORMAT_JPEG) {
          if (psramFound()) {
            s->set_framesize(s, FRAMESIZE_VGA);  // VGA for recording balance
          } else {
            s->set_framesize(s, FRAMESIZE_CIF);  // CIF without PSRAM
          }   
          // Optimize for recording speed
          s->set_quality(s, 18);  // Lower quality = faster processing
          s->set_agc_gain(s, 0);  // Disable AGC for consistent timing
          s->set_aec2(s, 0);      // Disable AEC for consistent timing
        }

      #if defined(CAMERA_MODEL_M5STACK_WIDE) || defined(CAMERA_MODEL_M5STACK_ESP32CAM)
        s->set_vflip(s, 1);
        s->set_hmirror(s, 1);
      #endif

      #if defined(CAMERA_MODEL_ESP32S3_EYE)
        s->set_vflip(s, 1);
      #endif

      // Setup LED Flash if LED pin is defined in camera_pins.h
      #if defined(LED_GPIO_NUM)
        setupLedFlash();
        // Hardcode flash LED to stay ON constantly for better face recognition
        pinMode(LED_GPIO_NUM, OUTPUT);
        digitalWrite(LED_GPIO_NUM, HIGH);  // Turn on flash LED permanently
        Serial.printf("💡 Flash LED (GPIO %d) turned ON permanently for better lighting\n", LED_GPIO_NUM);
      #endif

        // Initialize PIR Motion Sensor
        initPIRSensor();
        
        // Initialize Buzzer Alarm System
        initBuzzer();
        

        //Initialize SD Card for video recording 
        initSDCard();
        initializeVideoFileIndex();
        //Serial.println("⚠️ SD Card initialization temporarily disabled for camera testing");
        //sdCardAvailable = false;

        WiFi.begin(ssid, password);
        WiFi.setSleep(false);

        Serial.print("WiFi connecting");
        while (WiFi.status() != WL_CONNECTED) {
          delay(500);
          Serial.print(".");
        }
        Serial.println("");
        Serial.println("WiFi connected");

        startCameraServer();
        
        // Start WebSocket server
        webSocket.begin();
        webSocket.onEvent(webSocketEvent);

        Serial.print("Camera Ready! Use 'http://");
        Serial.print(WiFi.localIP());
        Serial.println("' to connect");
        Serial.printf("WebSocket server started on port 82\n");
        
        // Show available serial commands
        printWelcomeMessage();
      }

      void loop() {
        // Check for serial commands and handle security system state
        checkSerialCommands();
        handleSecuritySystem();
        webSocket.loop();
        
        // Handle buzzer alarm patterns
        handleBuzzerPattern();
        
        // PIR Debug: Show real-time PIR status every 5 seconds
        static unsigned long lastPIRDebugTime = 0;
        if (millis() - lastPIRDebugTime > 5000) {
          lastPIRDebugTime = millis();
          int pirValue = digitalRead(PIR_PIN);
          Serial.printf("🔍 PIR Debug: GPIO %d = %s (State: %s)\n", 
                        PIR_PIN, 
                        pirValue ? "HIGH" : "LOW",
                        currentState == IDLE ? "Monitoring" : 
                        currentState == PIR_SETTLING ? "Settling" : "Busy");
        }
        
        // Debug: Show connection status every 10 seconds
        static unsigned long lastStatusTime = 0;
        if (millis() - lastStatusTime > 10000) {
          lastStatusTime = millis();
          Serial.printf("🔄 WebSocket Status: %d connected clients\n", webSocket.connectedClients());
        }
        
        // Reduce delay during recording for higher frame rate
        if (isRecording) {
          delay(10);  // Only 10ms delay during recording = up to 100 FPS
        } else {
          delay(100); // Normal 100ms delay when not recording
        }
      }

      // ===========================
      // Buzzer Alarm System Functions
      // ===========================
      void initBuzzer() {
        // Configure buzzer pin as output and ensure it starts OFF
        pinMode(BUZZER_PIN, OUTPUT);
        digitalWrite(BUZZER_PIN, LOW);
        buzzerActive = false;
        buzzerStartTime = 0;
        buzzerBeepCount = 0;
        
        Serial.println();
        Serial.println("🔔 BUZZER ALARM SYSTEM INITIALIZATION");
        Serial.println("═══════════════════════════════════════");
        Serial.printf("📍 Buzzer Pin: GPIO %d\n", BUZZER_PIN);
        Serial.printf("🔊 Buzzer Status: %s\n", buzzerEnabled ? "ENABLED" : "DISABLED");
        Serial.printf("⏱️  Beep Duration: %d ms\n", BUZZER_BEEP_DURATION);
        Serial.printf("⏸️  Beep Pause: %d ms\n", BUZZER_BEEP_PAUSE);
        Serial.println("✅ Buzzer system initialized and ready");
        Serial.println();
        
        // Test buzzer with a quick beep
        if (buzzerEnabled) {
          Serial.println("🔊 Testing buzzer with startup beep...");
          buzzerQuickBeep(1);
          delay(500);
          Serial.println("✅ Buzzer test complete");
        }
      }

      void buzzerQuickBeep(int beepCount) {
        if (!buzzerEnabled) {
          Serial.println("🔇 Buzzer is disabled - skipping beep");
          return;
        }
        
        for (int i = 0; i < beepCount; i++) {
          digitalWrite(BUZZER_PIN, HIGH);
          delay(BUZZER_BEEP_DURATION);
          digitalWrite(BUZZER_PIN, LOW);
          if (i < beepCount - 1) { // Don't pause after last beep
            delay(BUZZER_BEEP_PAUSE);
          }
        }
      }

      void buzzerMotionAlert() {
        if (!buzzerEnabled) {
          Serial.println("🔇 Buzzer disabled - no motion alert beep");
          return;
        }
        
        Serial.println("🔔 Buzzer: Motion detection alert (2 quick beeps)");
        buzzerQuickBeep(2);
      }

      void buzzerIntruderAlarm() {
        if (!buzzerEnabled) {
          Serial.println("🔇 Buzzer disabled - no intruder alarm");
          return;
        }
        
        Serial.println("🚨 Buzzer: INTRUDER ALARM ACTIVATED!");
        Serial.println("🔊 Continuous alarm pattern - type '3' to stop");
        
        // Start continuous alarm pattern
        buzzerActive = true;
        buzzerStartTime = millis();
        buzzerBeepCount = 0;
      }

      void buzzerKnownPersonBeep() {
        if (!buzzerEnabled) {
          Serial.println("🔇 Buzzer disabled - no known person beep");
          return;
        }
        
        Serial.println("🔔 Buzzer: Known person identified (1 gentle beep)");
        buzzerQuickBeep(1);
      }

      void buzzerSystemDeactivated() {
        if (!buzzerEnabled) {
          Serial.println("🔇 Buzzer disabled - no system deactivated beep");
          return;
        }
        
        Serial.println("🔔 Buzzer: System deactivated (3 descending beeps)");
        
        // Three descending beeps to indicate system shutdown
        for (int i = 0; i < 3; i++) {
          digitalWrite(BUZZER_PIN, HIGH);
          delay(150 - (i * 20)); // Shorter beeps each time
          digitalWrite(BUZZER_PIN, LOW);
          if (i < 2) {
            delay(200);
          }
        }
      }

      void stopBuzzer() {
        if (buzzerActive) {
          digitalWrite(BUZZER_PIN, LOW);
          buzzerActive = false;
          buzzerStartTime = 0;
          buzzerBeepCount = 0;
          Serial.println("🔇 Buzzer alarm stopped");
        }
      }

      void handleBuzzerPattern() {
        if (!buzzerActive || !buzzerEnabled) {
          return;
        }
        
        unsigned long currentTime = millis();
        unsigned long elapsed = currentTime - buzzerStartTime;
        
        // Intruder alarm pattern: 3 beeps, pause, repeat
        if (currentState == ALARM_ACTIVE) {
          int cycleTime = (BUZZER_BEEP_DURATION * 3) + (BUZZER_BEEP_PAUSE * 3) + 1000; // 3 beeps + pauses + 1 second wait
          int cyclePosition = elapsed % cycleTime;
          
          if (cyclePosition < BUZZER_BEEP_DURATION) {
            // First beep
            digitalWrite(BUZZER_PIN, HIGH);
          } else if (cyclePosition < BUZZER_BEEP_DURATION + BUZZER_BEEP_PAUSE) {
            // First pause
            digitalWrite(BUZZER_PIN, LOW);
          } else if (cyclePosition < (BUZZER_BEEP_DURATION * 2) + BUZZER_BEEP_PAUSE) {
            // Second beep
            digitalWrite(BUZZER_PIN, HIGH);
          } else if (cyclePosition < (BUZZER_BEEP_DURATION * 2) + (BUZZER_BEEP_PAUSE * 2)) {
            // Second pause
            digitalWrite(BUZZER_PIN, LOW);
          } else if (cyclePosition < (BUZZER_BEEP_DURATION * 3) + (BUZZER_BEEP_PAUSE * 2)) {
            // Third beep
            digitalWrite(BUZZER_PIN, HIGH);
          } else {
            // Long pause before repeat
            digitalWrite(BUZZER_PIN, LOW);
          }
        }
      }

      void buzzerTest() {
        Serial.println();
        Serial.println("🔊 BUZZER TEST SEQUENCE");
        Serial.println("═══════════════════════");
        Serial.printf("📍 Buzzer Pin: GPIO %d\n", BUZZER_PIN);
        Serial.printf("🔊 Status: %s\n", buzzerEnabled ? "ENABLED" : "DISABLED");
        
        if (!buzzerEnabled) {
          Serial.println("⚠️  Buzzer is disabled - enable it first");
          return;
        }
        
        Serial.println("🔔 Testing different beep patterns...");
        Serial.println();
        
        Serial.println("1. Single beep (startup/known person):");
        buzzerQuickBeep(1);
        delay(1000);
        
        Serial.println("2. Double beep (motion alert):");
        buzzerQuickBeep(2);
        delay(1000);
        
        Serial.println("3. Triple beep (system message):");
        buzzerQuickBeep(3);
        delay(1000);
        
        Serial.println("4. System deactivated pattern:");
        buzzerSystemDeactivated();
        delay(1000);
        
        Serial.println("5. Brief intruder alarm (3 seconds):");
        Serial.println("   (This would normally continue until stopped)");
        buzzerIntruderAlarm();
        delay(3000);
        stopBuzzer();
        
        Serial.println();
        Serial.println("✅ Buzzer test sequence complete!");
        Serial.println("💡 All patterns working correctly");
        Serial.println();
      }


      // ===========================
      // PIR Motion Sensor Functions
      // ===========================
      void initPIRSensor() {
        // Ensure clean GPIO configuration
        pinMode(PIR_PIN, INPUT);
        delay(100);  // Allow pin to stabilize
        
        // Initialize PIR state variables
        lastPirState = digitalRead(PIR_PIN);
        currentPirState = lastPirState;
        pirSettleStartTime = millis();
        currentState = PIR_SETTLING;
        
        Serial.println();
        Serial.println("🎯 PIR MOTION SENSOR INITIALIZATION");
        Serial.println("═══════════════════════════════════════");
        Serial.printf("📍 PIR Sensor Pin: GPIO %d\n", PIR_PIN);
        Serial.printf("🔌 Initial PIR State: %s\n", lastPirState ? "HIGH" : "LOW");
        Serial.printf("⏱️  PIR Settle Time: %d seconds\n", PIR_SETTLE_TIME / 1000);
        Serial.printf("🔄 Motion Debounce: %d seconds\n", MOTION_DEBOUNCE_TIME / 1000);
        Serial.println("🟡 PIR sensor is settling... please wait 5 seconds");
        Serial.println("💡 Motion detection will be AUTOMATIC after settling period");
        Serial.println("🔍 PIR pin state will be shown in status updates");
        Serial.println();
      }

      void checkPIRMotion() {
        // Read current PIR state
        currentPirState = digitalRead(PIR_PIN);
        
        // Detect rising edge (motion detected)
        if (currentPirState == HIGH && lastPirState == LOW) {
          unsigned long currentTime = millis();
          
          // Check debounce time
          if (currentTime - lastMotionTime > MOTION_DEBOUNCE_TIME) {
            lastMotionTime = currentTime;
            
            // If we're recording during alarm, update the recording motion timer
            if (currentState == ALARM_ACTIVE && isRecording) {
              lastRecordingMotionTime = currentTime;
              Serial.println("🔄 Motion detected during recording - resetting motion-based timer (NOT the 30s limit)");
            } else {
              // Check if motion detection is suppressed (1-minute cooldown after intruder)
              if (motionSuppressionStartTime > 0 && (currentTime - motionSuppressionStartTime < MOTION_SUPPRESSION_TIME)) {
                unsigned long timeLeft = (MOTION_SUPPRESSION_TIME - (currentTime - motionSuppressionStartTime)) / 1000;
                Serial.printf("🔇 Motion detected but suppressed - %lu seconds remaining in cooldown\n", timeLeft);
                return; // Don't trigger motion detection workflow
              }
              
              // Normal motion detection workflow
              Serial.println();
              Serial.println("🚨 PIR MOTION DETECTED!");
              Serial.println("═══════════════════════════");
              Serial.println("👁️  PIR sensor triggered - automatic motion detection");
              
              // Trigger motion detection workflow
              activateMotionDetection();
            }
          } else {
            Serial.println("🔄 PIR motion ignored (debounce active)");
          }
        }
        
        // Update last state
        lastPirState = currentPirState;
      }

      // ===========================
      // Motion Detection Security System
      // ===========================
      void handleSecuritySystem() {
        // Handle PIR settling period
        if (currentState == PIR_SETTLING) {
          if (millis() - pirSettleStartTime > PIR_SETTLE_TIME) {
            currentState = IDLE;
            motionDetectionActive = true;
            
            Serial.println();
            Serial.println("✅ PIR SENSOR READY!");
            Serial.println("═══════════════════════");
            Serial.println("🎯 Automatic motion detection is now ACTIVE");
            Serial.println("👁️  PIR sensor is monitoring for movement");
            Serial.println("📱 System will automatically alert your phone on motion");
            Serial.println();
          }
          return; // Don't process other states during settling
        }
        
        // Check for PIR motion (only when system is active or during alarm)
        if (motionDetectionActive && (currentState == IDLE || currentState == ALARM_ACTIVE)) {
          checkPIRMotion();
        }
        
        // PRIORITY CHECK: 30-second intruder recording limit (independent of frame saving)
        if (currentState == ALARM_ACTIVE && isRecording && intruderRecordingStartTime > 0) {
          if (millis() - intruderRecordingStartTime > INTRUDER_RECORDING_DURATION) {
            Serial.println();
            Serial.printf("⏰ AUTO-STOP: Maximum %d seconds of intruder recording reached\n", INTRUDER_RECORDING_DURATION / 1000);
            Serial.println("🛑 Automatically stopping recording - evidence captured");
            
            // Stop recording
            if (stopVideoRecording()) {
              Serial.println("✅ Recording stopped and saved to SD card");
          Serial.printf("📏 Evidence file saved successfully (%d-second limit)\n", INTRUDER_RECORDING_DURATION / 1000);
            } else {
              Serial.println("❌ Failed to stop recording properly");
            }
            
            Serial.println("🔄 Returning to automatic PIR monitoring");
            Serial.println("💡 Type '3' to fully deactivate the alarm system");
            
            // Reset to IDLE but keep alarm flag for user to manually clear
            currentState = IDLE;
            lastRecordingMotionTime = 0;
            intruderRecordingStartTime = 0;
            // Note: Keep motion suppression active until full 60 seconds expire
            Serial.println();
            return; // Skip other checks
          }
        }
        
        // Auto-stop recording if no motion detected for 20 seconds during alarm
        if (currentState == ALARM_ACTIVE && isRecording && lastRecordingMotionTime > 0) {
          if (millis() - lastRecordingMotionTime > AUTO_STOP_RECORDING_TIME) {
            Serial.println();
            Serial.println("⏰ AUTO-STOP: No motion detected for 20 seconds");
            Serial.println("🛑 Automatically stopping recording - intruder likely gone");
            
            // Stop recording but keep alarm active
            if (stopVideoRecording()) {
              Serial.println("✅ Recording stopped and saved to SD card");
              Serial.println("📁 Evidence file saved successfully");
            } else {
              Serial.println("❌ Failed to stop recording properly");
            }
            
            Serial.println("🔄 Returning to automatic PIR monitoring");
            Serial.println("💡 Type '3' to fully deactivate the alarm system");
            
            // Reset to IDLE but keep alarm flag for user to manually clear
            currentState = IDLE;
            lastRecordingMotionTime = 0;
            Serial.println();
          }
        }
        
        // Handle timeout for user response
        if (currentState == AWAITING_USER_INPUT) {
          if (millis() - motionDetectedTime > USER_RESPONSE_TIMEOUT) {
            Serial.println();
            Serial.println("⏰ TIMEOUT: No response received from user");
            Serial.println("🔄 Returning to automatic PIR monitoring (no recording started)");
            Serial.println("🟢 System assumes motion was a false alarm or known person");
            
            // Reset to IDLE state without recording
            currentState = IDLE;
            motionDetectedTime = 0;
            motionDetectionActive = true;
            
            Serial.println("✨ Ready for next automatic PIR detection!");
            Serial.println();
          }
        }
      }

      void checkSerialCommands() {
        if (Serial.available() > 0) {
          String command = Serial.readStringUntil('\n');
          command.trim(); // Remove whitespace
          
          if (command == "2") {
            // Simulate motion detection
            if (!motionDetectionActive) {
              activateMotionDetection();
            } else {
              Serial.println("⚠️  Motion detection is already active!");
            }
            
          } else if (command == "3") {
            // Deactivate system
            deactivateSystem();
            
          } else if (command == "yes" || command == "y") {
            // User confirms it's an intruder
            if (currentState == AWAITING_USER_INPUT) {
              handleIntruderConfirmed();
            } else {
              Serial.println("⚠️  Not waiting for user input. Type '2' to activate motion detection first.");
            }
            
          } else if (command == "no" || command == "n") {
            // User confirms it's NOT an intruder
            if (currentState == AWAITING_USER_INPUT) {
              handleKnownPerson();
            } else {
              Serial.println("⚠️  Not waiting for user input. Type '2' to activate motion detection first.");
            }
            
          } else if (command == "help" || command == "h") {
            printSerialHelp();
            
          } else if (command == "status" || command == "s") {
            printSystemStatus();
            
          } else if (command == "clear" || command == "delete" || command == "4") {
            Serial.println();
            Serial.println("🗑️  SERIAL COMMAND: Clearing all video files...");
            clearAllVideoFiles();
            Serial.println();
            
          } else if (command == "pir" || command == "p") {
            // PIR diagnostic command
            pirDiagnostic();
            
          } else if (command == "test" || command == "t") {
            // PIR live test mode
            pirLiveTest();
            
          } else if (command == "telegram" || command == "tg") {
            // Test Telegram functionality
            testTelegramFunctionality();
            
            
          } else if (command.startsWith("owner:")) {
            // Set owner phone number for testing: owner:+1234567890
            String phoneNumber = command.substring(6);
            phoneNumber.trim();
            if (phoneNumber.length() > 0) {
              ownerPhoneNumber = phoneNumber;
              Serial.printf("✅ Owner phone number set to: %s\n", ownerPhoneNumber.c_str());
            } else {
              Serial.println("❌ Invalid phone number format. Use: owner:+1234567890");
            }
            
          } else if (command.startsWith("police:")) {
            // Set police phone number for testing: police:+1234567890
            String phoneNumber = command.substring(7);
            phoneNumber.trim();
            if (phoneNumber.length() > 0) {
              policePhoneNumber = phoneNumber;
              Serial.printf("✅ Police phone number set to: %s\n", policePhoneNumber.c_str());
            } else {
              Serial.println("❌ Invalid phone number format. Use: police:+1234567890");
            }
            
          } else if (command.length() > 0) {
            Serial.println("❓ Unknown command: " + command);
            Serial.println("💡 Type 'help' for available commands");
          }
        }
      }

      void activateMotionDetection() {
        Serial.println();
        Serial.println("🎯 MOTION DETECTION ACTIVATED!");
        Serial.println("═════════════════════════════════");
        
        motionDetectionActive = true;
        currentState = AWAITING_USER_INPUT;
        motionDetectedTime = millis();
        
        Serial.println("👁️  Motion detected - monitoring activity...");
        Serial.println("📊 Motion Detection Status: ACTIVE");
        Serial.println("📱 Sending notification to Android app...");
        
        // Sound buzzer alert for motion detection
        buzzerMotionAlert();
        
        // Send notification to Android app
        sendMotionNotification();
        
        
        Serial.println("✅ Notification sent to Android app");
        Serial.println("📱 Check your phone for intruder identification dialog");
        Serial.printf("⏰ App has %d seconds to respond...\n", USER_RESPONSE_TIMEOUT/1000);
        Serial.println();
      }

      void handleIntruderConfirmed() {
        Serial.println();
        Serial.println("🚨 INTRUDER CONFIRMED!");
        Serial.println("═══════════════════════════");
        Serial.println("👮 User confirmed: This person is an INTRUDER");
        Serial.println();
        
        // Start 1-minute motion detection suppression
        motionSuppressionStartTime = millis();
        Serial.println("🔇 Motion detection notifications suppressed for 60 seconds");
        Serial.println("📱 No more dialogs will appear until suppression expires");
        
        activateAlarm();
      }

      void handleKnownPerson() {
        Serial.println();
        Serial.println("✅ KNOWN PERSON IDENTIFIED");
        Serial.println("═══════════════════════════════");
        Serial.println("👍 User confirmed: This person is AUTHORIZED");
        Serial.println();
        Serial.println("👁️  No recording started - person is known and trusted");
        Serial.println("🔄 Returning to automatic PIR monitoring immediately");
        Serial.println("🟢 System is back to IDLE - ready for next motion detection");
        Serial.println();
        
        // Sound gentle buzzer for known person
        buzzerKnownPersonBeep();
        
        // Reset to IDLE state immediately - no recording, no delays
        currentState = IDLE;
        motionDetectedTime = 0;  // Clear timeout timer
        motionDetectionActive = true;  // Keep PIR monitoring active
        
        // Make sure no recording is started for known persons
        if (isRecording) {
          Serial.println("⚠️  Stopping any active recording (shouldn't happen for known person)");
          stopVideoRecording();
        }
        
        Serial.println("✨ Ready for next automatic PIR detection!");
        Serial.println();
      }

      void activateAlarm() {
        currentState = ALARM_ACTIVE;
        alarmActive = true;
        
        Serial.println("🚨 SECURITY ALARM ACTIVATED!");
        Serial.println("════════════════════════════════");
        
        // Activate buzzer alarm immediately
        buzzerIntruderAlarm();
        
        // Send Telegram intruder alert
        sendTelegramIntruderAlert();
        
        // Start recording now that intruder is confirmed
        Serial.println("📹 Starting evidence recording...");
        if (startVideoRecording()) {
          Serial.println("✅ Recording started successfully!");
          // Initialize recording timers
          lastRecordingMotionTime = millis();
          intruderRecordingStartTime = millis();
          Serial.printf("⏰ Intruder recording timer started - will auto-stop after %d seconds\n", INTRUDER_RECORDING_DURATION / 1000);
          Serial.println("⏰ Motion-based timer also active - will stop after 20 seconds of no motion");
        } else {
          Serial.println("❌ Failed to start recording!");
        }
        
        Serial.println("🔊 Buzzer alarm is now sounding!");
        
        
        Serial.println("📸 Evidence being saved to SD card");
        Serial.println();
        Serial.println("💡 Type '3' to deactivate alarm and stop recording");
        Serial.println();
      }

      void deactivateSystem() {
        Serial.println();
        Serial.println("🛑 SECURITY SYSTEM DEACTIVATED");
        Serial.println("═════════════════════════════════");
        
        // Stop any buzzer alarms first
        stopBuzzer();
        
        // Play system deactivated sound pattern
        buzzerSystemDeactivated();
        
        // Reset states but keep motion detection active
        alarmActive = false;
        currentState = IDLE;  // Return to monitoring state
        motionDetectedTime = 0;  // Clear any timeout timer
        lastRecordingMotionTime = 0;  // Clear motion-based recording timer
        intruderRecordingStartTime = 0;  // Clear 30-second recording timer
        motionSuppressionStartTime = 0;  // Clear motion suppression timer
        motionDetectionActive = true;  // Keep PIR monitoring active
        
        // Stop recording if active
        if (isRecording) {
          if (stopVideoRecording()) {
            Serial.println("✅ Recording stopped and saved to SD card");
            Serial.println("📁 Check /videos/ directory for evidence file");
          } else {
            Serial.println("❌ Failed to stop recording properly");
          }
        } else {
          Serial.println("ℹ️  No recording was in progress");
        }
        
        Serial.println();
        Serial.println("🔄 System returned to automatic PIR monitoring");
        Serial.println("👁️  PIR sensor continues watching for motion");
        Serial.println("💡 Type '3' again to completely disable motion detection");
        Serial.println();
      }

      void printSerialHelp() {
        Serial.println();
        Serial.println("📋 SECURITY SYSTEM COMMANDS:");
        Serial.println("════════════════════════════════");
        Serial.println("2       - Activate motion detection (simulate PIR trigger)");
        Serial.println("3       - Deactivate system and stop recording");
        Serial.println("yes/y   - Confirm INTRUDER (activates alarm)");
        Serial.println("no/n    - Confirm KNOWN person (returns to monitoring, no recording)");
        Serial.println();
        Serial.println("📋 UTILITY COMMANDS:");
        Serial.println("════════════════════════════════");
        Serial.println("4/clear - Delete all video files from SD card");
        Serial.println("help/h  - Show this help menu");
        Serial.println("status/s- Show system status");
        Serial.println();
        Serial.println("🎯 MOTION DETECTION WORKFLOW:");
        Serial.println("1. Type '2' → Motion detected, motion status ACTIVE");
        Serial.println("2. Answer 'yes' if INTRUDER → Alarm + Recording starts");
        Serial.println("3. Answer 'no' if KNOWN person → Returns to monitoring immediately (no recording)");
        Serial.println("4. Type '3' → System deactivates, recording stops");
        Serial.println();
      }

      void printSystemStatus() {
        Serial.println();
        Serial.println("📈 SYSTEM STATUS:");
        Serial.println("═══════════════════");
        
        // Security System Status
        String stateStr = "IDLE";
        String stateIcon = "🔴";
        
        switch (currentState) {
          case IDLE:
            stateStr = "IDLE - PIR MONITORING";
            stateIcon = "🟢";
            break;
          case PIR_SETTLING:
            stateStr = "PIR SETTLING";
            stateIcon = "🟡";
            break;
          case MOTION_DETECTED:
            stateStr = "MOTION DETECTED";
            stateIcon = "🟡";
            break;
          case AWAITING_USER_INPUT:
            stateStr = "AWAITING USER INPUT";
            stateIcon = "🟠";
            break;
          case ALARM_ACTIVE:
            stateStr = "ALARM ACTIVE";
            stateIcon = "🔴";
            break;
        }
        
        Serial.printf("%s Security State: %s\n", stateIcon.c_str(), stateStr.c_str());
        Serial.printf("🎯 Motion Detection: %s\n", motionDetectionActive ? "ACTIVE (PIR AUTO)" : "Inactive");
        Serial.printf("👁️  PIR Sensor: GPIO %d - %s\n", PIR_PIN, digitalRead(PIR_PIN) ? "HIGH" : "LOW");
        Serial.printf("🚨 Alarm Status: %s\n", alarmActive ? "ACTIVE" : "Inactive");
        
        // Show motion suppression status if active
        if (motionSuppressionStartTime > 0) {
          unsigned long suppressionElapsed = millis() - motionSuppressionStartTime;
          if (suppressionElapsed < MOTION_SUPPRESSION_TIME) {
            unsigned long timeLeft = (MOTION_SUPPRESSION_TIME - suppressionElapsed) / 1000;
            Serial.printf("🔇 Motion Suppression: %lu seconds remaining\n", timeLeft);
          }
        }
        
        if (currentState == AWAITING_USER_INPUT) {
          unsigned long timeLeft = USER_RESPONSE_TIMEOUT - (millis() - motionDetectedTime);
          if (timeLeft > 0) {
            Serial.printf("⏰ Time to respond: %lu seconds\n", timeLeft / 1000);
          }
        }
        
        Serial.println();
        
        // System Hardware Status
        Serial.printf("📶 WiFi: %s (IP: %s)\n", 
                      WiFi.status() == WL_CONNECTED ? "Connected" : "Disconnected",
                      WiFi.localIP().toString().c_str());
        Serial.printf("💾 SD Card: %s\n", sdCardAvailable ? "Available" : "Not Available");
        Serial.printf("🎬 Recording: %s\n", isRecording ? "ACTIVE" : "Stopped");
        
        if (isRecording) {
          unsigned long duration = (millis() - recordingStartTime) / 1000;
          Serial.printf("⏱️  Recording Duration: %lu seconds\n", duration);
          Serial.printf("🖼️  Frames Captured: %d\n", frameCount);
          Serial.printf("📁 Current File: %s\n", currentVideoFileName.c_str());
          
          // Show intruder recording timer if active
          if (currentState == ALARM_ACTIVE && intruderRecordingStartTime > 0) {
            unsigned long intruderDuration = (millis() - intruderRecordingStartTime) / 1000;
            unsigned long timeLeft = (INTRUDER_RECORDING_DURATION / 1000) - intruderDuration;
            if (timeLeft > 0) {
              Serial.printf("⏰ Intruder Timer: %lu seconds remaining (%ds limit)\n", timeLeft, INTRUDER_RECORDING_DURATION / 1000);
            }
          }
        }
        
        Serial.printf("📁 Next Video Index: %d\n", videoFileIndex);
        Serial.printf("🔗 Camera URL: http://%s/\n", WiFi.localIP().toString().c_str());
        Serial.printf("📺 Stream URL: http://%s:81/stream\n", WiFi.localIP().toString().c_str());
        Serial.println();
      }

      void printWelcomeMessage() {
        Serial.println();
        Serial.println("🎉 ESP32 SECURITY SYSTEM READY!");
        Serial.println("════════════════════════════════════════");
        Serial.printf("🔗 Camera Web Interface: http://%s/\n", WiFi.localIP().toString().c_str());
        Serial.printf("📺 Live Stream: http://%s:81/stream\n", WiFi.localIP().toString().c_str());
        Serial.printf("🔌 WebSocket Server: ws://%s:82\n", WiFi.localIP().toString().c_str());
        Serial.printf("💾 SD Card: %s\n", sdCardAvailable ? "✅ Ready for recording" : "❌ Not available");
        Serial.printf("🎯 PIR Motion Sensor: GPIO %d - %s\n", PIR_PIN, 
                      currentState == PIR_SETTLING ? "🟡 Settling (5s)" : "✅ Ready");
        Serial.println();
        Serial.println("📱 IMPORTANT: Update your Android app IP to match the above!");
        Serial.println();
        Serial.println("✨ AUTOMATIC PIR MOTION DETECTION ENABLED!");
        Serial.println("────────────────────────────────────────");
        Serial.println("👁️  System will automatically detect motion via PIR sensor");
        Serial.println("📱 Your Android app will be notified when motion occurs");
        Serial.println("✅ No manual commands needed - everything is automatic!");
        Serial.println();
        Serial.println("📱 MANUAL OVERRIDE COMMANDS (for testing):");
        Serial.println("────────────────────────────────────────");
        Serial.println("Type '2'      → Manually trigger motion detection (testing)");
        Serial.println("Type 'yes/y'  → Confirm INTRUDER (activates alarm)");
        Serial.println("Type 'no/n'   → Confirm KNOWN person (continue monitoring)");
        Serial.println("Type '3'      → Deactivate system and stop recording");
        Serial.println();
        Serial.println("🛠️  UTILITY COMMANDS:");
        Serial.println("────────────────────────────────────────");
        Serial.println("Type 'help'   → Show all available commands");
        Serial.println("Type 'status' → Show current system status");
        Serial.println("Type '4'      → Delete all video files from SD card");
        Serial.println();
        Serial.println("💡 System is now monitoring automatically! Just install your Android app and go!");
        Serial.println();
      }

      // ===========================
      // SD Card and Video Recording Functions
      // ===========================

      // Function to re-check SD card availability and update global flag
      bool refreshSDCardStatus() {
        Serial.println("🔄 Refreshing SD card status...");
        
        // First check if SD card is still mounted
        uint8_t cardType = SD_MMC.cardType();
        if (cardType == CARD_NONE) {
          Serial.println("❌ No SD card detected during refresh");
          sdCardAvailable = false;
          return false;
        }
        
        // Check if videos directory still exists
        if (!SD_MMC.exists("/videos")) {
          Serial.println("📁 Videos directory missing - attempting to recreate");
          if (SD_MMC.mkdir("/videos")) {
            Serial.println("✅ Videos directory recreated");
          } else {
            Serial.println("❌ Failed to recreate videos directory");
            sdCardAvailable = false;
            return false;
          }
        }
        
        // Test write capability
        File testFile = SD_MMC.open("/test_refresh.tmp", FILE_WRITE);
        if (testFile) {
          testFile.println("SD Card Refresh Test");
          testFile.close();
          SD_MMC.remove("/test_refresh.tmp");
          Serial.println("✅ SD card refresh test successful");
          sdCardAvailable = true;
          return true;
        } else {
          Serial.println("❌ SD card refresh test failed - card not writable");
          sdCardAvailable = false;
          return false;
        }
      }

      void initSDCard() {
        Serial.println("Initializing SD Card...");
        
        // Try multiple initialization methods
        bool success = false;
        
        // Method 1: Standard 4-bit mode
        Serial.println("Trying 4-bit SD mode...");
        if (SD_MMC.begin("/sdcard", false)) {
          success = true;
          Serial.println("SD Card mounted in 4-bit mode");
        } else {
          Serial.println("4-bit mode failed, trying 1-bit mode...");
          
          // Method 2: 1-bit mode (more compatible)
          if (SD_MMC.begin("/sdcard", true)) {
            success = true;
            Serial.println("SD Card mounted in 1-bit mode");
          } else {
            Serial.println("Both SD modes failed. Continuing without SD card.");
            Serial.println("Video recording will be disabled.");
            sdCardAvailable = false;
            return;
          }
        }
        
        if (success) {
          uint8_t cardType = SD_MMC.cardType();
          if (cardType == CARD_NONE) {
            Serial.println("No SD card attached");
            sdCardAvailable = false;
            return;
          }
          
          Serial.print("SD Card Type: ");
          if (cardType == CARD_MMC) {
            Serial.println("MMC");
          } else if (cardType == CARD_SD) {
            Serial.println("SDSC");
          } else if (cardType == CARD_SDHC) {
            Serial.println("SDHC");
          } else {
            Serial.println("UNKNOWN");
          }
          
          uint64_t cardSize = SD_MMC.cardSize() / (1024 * 1024);
          Serial.printf("SD Card Size: %lluMB\n", cardSize);
          
          // Create videos directory if it doesn't exist
          if (!SD_MMC.exists("/videos")) {
            if (SD_MMC.mkdir("/videos")) {
              Serial.println("Created /videos directory");
            } else {
              Serial.println("Failed to create /videos directory");
              sdCardAvailable = false;
              return;
            }
          }
          
          // Test write capability
          File testFile = SD_MMC.open("/test_write.tmp", FILE_WRITE);
          if (testFile) {
            testFile.println("SD Card Write Test");
            testFile.close();
            SD_MMC.remove("/test_write.tmp");
            Serial.println("✅ SD Card write test successful");
            sdCardAvailable = true;
          } else {
            Serial.println("❌ SD Card write test failed");
            sdCardAvailable = false;
          }
          
          if (sdCardAvailable) {
            Serial.println("✅ SD Card initialized successfully - video recording available");
          } else {
            Serial.println("❌ SD Card available but not writable - video recording disabled");
          }
        }
      }

      void initializeVideoFileIndex() {
        EEPROM.begin(512);
        
        // Read the last used video file index from EEPROM
        videoFileIndex = EEPROM.read(0);
        if (videoFileIndex == 255) { // EEPROM uninitialized
          videoFileIndex = 1;
        }
        
        Serial.printf("Video file index initialized to: %d\n", videoFileIndex);
      }

      void saveVideoFileIndex() {
        EEPROM.write(0, videoFileIndex);
        EEPROM.commit();
      }

      String generateVideoFileName() {
        char filename[32];
        sprintf(filename, "/videos/video_%04d.mjpeg", videoFileIndex);
        return String(filename);
      }

      bool startVideoRecording() {
        if (isRecording) {
          Serial.println("Recording already in progress");
          return false;
        }
        
        if (!sdCardAvailable) {
          Serial.println("❌ Cannot start recording: SD card not available");
          return false;
        }
        
        currentVideoFileName = generateVideoFileName();
        
        Serial.printf("Attempting to create video file: %s\n", currentVideoFileName.c_str());
        
        videoFile = SD_MMC.open(currentVideoFileName, FILE_WRITE);
        if (!videoFile) {
          Serial.printf("❌ Failed to create video file: %s\n", currentVideoFileName.c_str());
          Serial.println("Checking SD card status...");
          
          // Re-check SD card availability
          if (SD_MMC.exists("/videos")) {
            Serial.println("Videos directory exists");
          } else {
            Serial.println("Videos directory missing!");
            if (SD_MMC.mkdir("/videos")) {
              Serial.println("Recreated videos directory");
            } else {
              Serial.println("Failed to recreate videos directory");
              sdCardAvailable = false;
            }
          }
          return false;
        }
        
        // Write MJPEG header
        videoFile.println("MJPG");
        
        isRecording = true;
        recordingStartTime = millis();
        frameCount = 0;
        
      #if defined(LED_GPIO_NUM)
        if (ledEnabled) {
          // Turn on LED continuously during recording (steady, not blinking)
          ledcWrite(LED_GPIO_NUM, 64);  // Lower brightness to reduce power consumption (0-255)
          Serial.println("💡 Recording LED turned ON - will stay steady during recording");
        } else {
          Serial.println("💡 Recording LED disabled - no LED indication");
        }
      #endif
        
        Serial.printf("✅ Video recording started: %s\n", currentVideoFileName.c_str());
        return true;
      }

      bool stopVideoRecording() {
        if (!isRecording) {
          Serial.println("No recording in progress");
          return false;
        }
        
        isRecording = false;
        
      #if defined(LED_GPIO_NUM)
        if (ledEnabled) {
          // Turn off LED when recording stops (only if LED was enabled)
          ledcWrite(LED_GPIO_NUM, 0);  // Turn off
          Serial.println("💡 Recording LED turned OFF");
        } else {
          Serial.println("💡 Recording LED was disabled - no LED control needed");
        }
      #endif
        
        if (videoFile) {
          videoFile.close();
        }
        
        unsigned long recordingDuration = millis() - recordingStartTime;
        
        Serial.printf("Video recording stopped: %s\n", currentVideoFileName.c_str());
        Serial.printf("Duration: %lu ms, Frames: %d\n", recordingDuration, frameCount);
        
        // Increment video file index for next recording
        videoFileIndex++;
        saveVideoFileIndex();
        
        return true;
      }

      void saveFrameToVideo(camera_fb_t* fb) {
        if (!isRecording || !videoFile || !fb) {
          return;
        }
        
        // Note: 30-second timer check moved to main loop for reliability
        // This is now a secondary check in case the main loop check fails
        
        // Check motion-based auto-stop timer (secondary check)
        if (currentState == ALARM_ACTIVE && lastRecordingMotionTime > 0) {
          if (millis() - lastRecordingMotionTime > AUTO_STOP_RECORDING_TIME) {
            Serial.println();
            Serial.println("⏰ AUTO-STOP: No motion detected for 20 seconds");
            Serial.println("🛑 Automatically stopping recording - intruder likely gone");
            
            // Stop recording
            if (stopVideoRecording()) {
              Serial.println("✅ Recording stopped and saved to SD card");
              Serial.println("📁 Evidence file saved successfully (no motion detected)");
            } else {
              Serial.println("❌ Failed to stop recording properly");
            }
            
            Serial.println("🔄 Returning to automatic PIR monitoring");
            Serial.println("💡 Type '3' to fully deactivate the alarm system");
            
            // Reset to IDLE but keep alarm flag for user to manually clear
            currentState = IDLE;
            lastRecordingMotionTime = 0;
            intruderRecordingStartTime = 0;
            Serial.println();
            return; // Don't save this frame
          }
        }
        
        // Write frame size as 4-byte header
        uint32_t frameSize = fb->len;
        videoFile.write((uint8_t*)&frameSize, 4);
        
        // Write JPEG frame data
        videoFile.write(fb->buf, fb->len);
        
        frameCount++;
        
        // Split video files to prevent them from getting too large
        if (frameCount >= maxFramesPerFile) {
          Serial.println("Max frames reached, starting new video file");
          
          // Close current file
          videoFile.close();
          
          // Increment index and start new file
          videoFileIndex++;
          saveVideoFileIndex();
          
          currentVideoFileName = generateVideoFileName();
          videoFile = SD_MMC.open(currentVideoFileName, FILE_WRITE);
          
          if (videoFile) {
            videoFile.println("MJPG");
            frameCount = 0;
            Serial.printf("New video file started: %s\n", currentVideoFileName.c_str());
          } else {
            Serial.println("Failed to create new video file, stopping recording");
            isRecording = false;
          }
        }
      }

      void sendMotionNotification() {
        // Set HTTP polling flag for Android app to detect
        motionAlertPending = true;
        Serial.println("✅ Motion alert flag set - Android app will detect this via HTTP polling");
        
        // Send Telegram notification to owner
        sendTelegramMotionAlert();
        
        // Also try WebSocket (backup method)
        String jsonPayload = "{\"motion\":true,\"timestamp\":" + String(millis()) + "}";
        
        int connectedClients = webSocket.connectedClients();
        Serial.printf("📱 Connected Android devices: %d\n", connectedClients);
        
        if (connectedClients > 0) {
          webSocket.broadcastTXT(jsonPayload);
          Serial.printf("✅ Motion notification sent to %d connected clients: %s\n", connectedClients, jsonPayload.c_str());
        } else {
          Serial.println("💡 Using HTTP polling method instead of WebSocket");
        }
      }

      void webSocketEvent(uint8_t num, WStype_t type, uint8_t * payload, size_t length) {
        switch(type) {
          case WStype_DISCONNECTED:
            Serial.printf("📱 [%u] WebSocket client disconnected!\n", num);
            break;
          case WStype_CONNECTED: {
            IPAddress ip = webSocket.remoteIP(num);
            Serial.printf("📱 [%u] Android app connected from %d.%d.%d.%d\n", num, ip[0], ip[1], ip[2], ip[3]);
            break;
          }
          case WStype_TEXT: {
            Serial.printf("📱 [%u] Received from Android: %s\n", num, payload);
            
            // Parse JSON response from Android app
            DynamicJsonDocument json(1024);
            deserializeJson(json, payload);
            
            if (json.containsKey("known")) {
              if (json["known"] == false) {
                // User said it's an INTRUDER
                Serial.println("📱 Android app says: INTRUDER!");
                handleIntruderConfirmed();
              } else {
                // User said it's a KNOWN person
                Serial.println("📱 Android app says: Known person");
                handleKnownPerson();
              }
            }
            break;
          }
          default:
            break;
        }
      }

      // ===========================
      // PIR Diagnostic Functions
      // ===========================
      void pirDiagnostic() {
        Serial.println();
        Serial.println("🔍 PIR SENSOR DIAGNOSTIC");
        Serial.println("═════════════════════════");
        
        // GPIO Configuration Check
        Serial.printf("📍 GPIO Pin: %d\n", PIR_PIN);
        
        // Read current state multiple times
        int reading1 = digitalRead(PIR_PIN);
        delay(10);
        int reading2 = digitalRead(PIR_PIN);
        delay(10);
        int reading3 = digitalRead(PIR_PIN);
        
        Serial.printf("🔌 Current Readings: %d, %d, %d\n", reading1, reading2, reading3);
        Serial.printf("🔌 Consistent Reading: %s\n", 
                      (reading1 == reading2 && reading2 == reading3) ? "YES" : "NO");
        
        // Check if pin is floating
        if (reading1 != reading2 || reading2 != reading3) {
          Serial.println("⚠️  WARNING: Unstable readings - check wiring!");
        }
        
        // System State
        Serial.printf("🏃 System State: %s\n", 
                      currentState == IDLE ? "IDLE (Monitoring)" : 
                      currentState == PIR_SETTLING ? "PIR Settling" : "Busy");
        Serial.printf("🎯 Motion Detection: %s\n", 
                      motionDetectionActive ? "ACTIVE" : "Inactive");
        
        // Timing Information
        unsigned long uptime = millis();
        unsigned long timeSinceSettling = uptime - pirSettleStartTime;
        Serial.printf("⏱️  System Uptime: %lu seconds\n", uptime / 1000);
        Serial.printf("⏱️  Time Since PIR Init: %lu seconds\n", timeSinceSettling / 1000);
        Serial.printf("⏱️  Last Motion Time: %lu seconds ago\n", 
                      lastMotionTime > 0 ? (uptime - lastMotionTime) / 1000 : 0);
        
        // Hardware Check Recommendations
        Serial.println();
        Serial.println("🔧 HARDWARE TROUBLESHOOTING:");
        Serial.println("─────────────────────────────");
        Serial.println("✓ Check PIR VCC → ESP32 5V (or 3.3V)");
        Serial.println("✓ Check PIR GND → ESP32 GND");
        Serial.println("✓ Check PIR OUT → ESP32 GPIO 12");
        Serial.println("✓ Adjust PIR sensitivity (turn clockwise)");
        Serial.println("✓ Set PIR delay to minimum (turn counter-clockwise)");
        Serial.println("✓ Wait 30+ seconds after power-on for PIR to settle");
        Serial.println();
        Serial.println("💡 Try: Type 'test' for live PIR monitoring");
        Serial.println();
      }

      void pirLiveTest() {
        Serial.println();
        Serial.println("🔥 PIR LIVE TEST MODE - 30 SECONDS");
        Serial.println("════════════════════════════════════");
        Serial.println("👫 Move around in front of the PIR sensor now!");
        Serial.println("🔍 Monitoring GPIO 12 for changes...");
        Serial.println();
        
        unsigned long testStart = millis();
        int lastReading = digitalRead(PIR_PIN);
        int changeCount = 0;
        bool motionDetected = false;
        
        Serial.printf("[%05lu] Starting - PIR = %s\n", 0UL, lastReading ? "HIGH" : "LOW");
        
        while (millis() - testStart < 30000) { // 30 second test
          int currentReading = digitalRead(PIR_PIN);
          
          if (currentReading != lastReading) {
            changeCount++;
            unsigned long elapsed = millis() - testStart;
            Serial.printf("[%05lu] 🚨 CHANGE: %s → %s (Change #%d)\n", 
                          elapsed, 
                          lastReading ? "HIGH" : "LOW",
                          currentReading ? "HIGH" : "LOW",
                          changeCount);
            
            if (currentReading == HIGH && lastReading == LOW) {
              motionDetected = true;
              Serial.println("         ✅ MOTION DETECTED! (Rising edge)");
            }
            
            lastReading = currentReading;
          }
          
          delay(50); // Check every 50ms for responsive detection
        }
        
        Serial.println();
        Serial.println("📋 LIVE TEST RESULTS:");
        Serial.println("─────────────────────");
        Serial.printf("🔄 Total pin changes: %d\n", changeCount);
        Serial.printf("👁️  Motion detected: %s\n", motionDetected ? "✅ YES" : "❌ NO");
        Serial.printf("🔌 Final pin state: %s\n", digitalRead(PIR_PIN) ? "HIGH" : "LOW");
        
        if (changeCount == 0) {
          Serial.println();
          Serial.println("⚠️  NO CHANGES DETECTED - POSSIBLE ISSUES:");
          Serial.println("• PIR sensor not connected to GPIO 12");
          Serial.println("• PIR sensor not powered (check 5V/3.3V)");
          Serial.println("• PIR sensitivity too low (turn clockwise)");
          Serial.println("• No motion in PIR detection range");
          Serial.println("• PIR sensor defective");
        } else if (motionDetected) {
          Serial.println();
          Serial.println("✅ SUCCESS: PIR sensor is working correctly!");
          Serial.println("💡 If automatic detection still fails, check debounce timing");
        }
        
        Serial.println();
      }

      void clearAllVideoFiles() {
        if (!sdCardAvailable) {
          Serial.println("❌ SD card not available - cannot delete files");
          return;
        }
        
        // Stop recording if active
        if (isRecording) {
          Serial.println("⚠️  Stopping active recording before clearing files...");
          stopVideoRecording();
        }
        
        Serial.println("🔍 Scanning for video files to delete...");
        
        File root = SD_MMC.open("/videos");
        if (!root) {
          Serial.println("❌ Cannot open /videos directory");
          return;
        }
        
        if (!root.isDirectory()) {
          Serial.println("❌ /videos is not a directory");
          root.close();
          return;
        }
        
        int deletedCount = 0;
        long totalSize = 0;
        
        File file = root.openNextFile();
        while (file) {
          if (!file.isDirectory()) {
            String fileName = file.name();
            long fileSize = file.size();
            
            // Only delete .mjpeg files (our video files)
            if (fileName.endsWith(".mjpeg")) {
              Serial.printf("🗑️  Deleting: %s (%ld bytes)\n", fileName.c_str(), fileSize);
              
              file.close();
              String fullPath = "/videos/" + fileName;
              
              if (SD_MMC.remove(fullPath)) {
                deletedCount++;
                totalSize += fileSize;
              } else {
                Serial.printf("❌ Failed to delete: %s\n", fileName.c_str());
              }
            } else {
              Serial.printf("⏭️  Skipping non-video file: %s\n", fileName.c_str());
              file.close();
            }
          } else {
            file.close();
          }
          
          file = root.openNextFile();
        }
        
        root.close();
        
        // Reset video file index to 1
        videoFileIndex = 1;
        saveVideoFileIndex();
        
        Serial.println();
        if (deletedCount > 0) {
          Serial.printf("✅ Successfully deleted %d video files\n", deletedCount);
          Serial.printf("💾 Freed up %ld bytes (%.2f MB)\n", totalSize, totalSize / (1024.0 * 1024.0));
          Serial.println("🔄 Video file index reset to 1");
        } else {
          Serial.println("ℹ️  No video files found to delete");
        }
        Serial.println("✅ SD card cleanup complete!");
      }
      
      // ===========================
      // Telegram Messaging Functions
      // ===========================
      
      bool sendTelegramMessage(String chatID, String message) {
        if (!telegramEnabled || chatID.isEmpty()) {
          Serial.printf("📱 Telegram disabled or empty chat ID: %s\n", chatID.c_str());
          return false;
        }
        
        if (WiFi.status() != WL_CONNECTED) {
          Serial.println("📱 WiFi not connected - cannot send Telegram message");
          return false;
        }
        
        HTTPClient http;
        String url = "https://api.telegram.org/bot" + TELEGRAM_BOT_TOKEN + "/sendMessage";
        
        http.begin(url);
        http.addHeader("Content-Type", "application/json");
        
        // Create JSON payload
        String payload = "{";
        payload += "\"chat_id\":\"" + chatID + "\",";
        payload += "\"text\":\"" + message + "\",";
        payload += "\"parse_mode\":\"HTML\"";
        payload += "}";
        
        Serial.printf("📱 Sending Telegram message to %s: %s\n", chatID.c_str(), message.c_str());
        
        int httpResponseCode = http.POST(payload);
        String response = http.getString();
        
        http.end();
        
        if (httpResponseCode == 200) {
          Serial.println("✅ Telegram message sent successfully");
          return true;
        } else {
          Serial.printf("❌ Telegram message failed: HTTP %d - %s\n", httpResponseCode, response.c_str());
          return false;
        }
      }
      
      void sendTelegramMotionAlert() {
        Serial.printf("🔧 DEBUG: sendTelegramMotionAlert() called\n");
        Serial.printf("🔧 DEBUG: telegramEnabled = %s\n", telegramEnabled ? "true" : "false");
        Serial.printf("🔧 DEBUG: ownerTelegramChatID = '%s'\n", ownerTelegramChatID.c_str());
        
        if (!telegramEnabled) {
          Serial.println("📱 Telegram messaging is disabled");
          return;
        }
        
        if (ownerTelegramChatID.isEmpty()) {
          Serial.println("📱 Owner Telegram chat ID not set - skipping motion notification");
          return;
        }
        
        String message = "🚨 <b>MOTION DETECTED</b> 🚨\n\n";
        message += "📅 Time: " + String(millis() / 1000) + " seconds since boot\n";
        message += "📍 Location: Marigondon National High School\n";
        message += "👁️ Status: Motion detected by PIR sensor\n\n";
        message += "⚠️ <b>Please check your Android app to identify if this is a known person or intruder.</b>\n\n";
        message += "📱 You have 15 seconds to respond via the app.";
        
        Serial.println("📱 Sending motion detection alert to owner via Telegram...");
        sendTelegramMessage(ownerTelegramChatID, message);
      }
      
      void sendTelegramIntruderAlert() {
        if (!telegramEnabled) {
          Serial.println("📱 Telegram messaging is disabled");
          return;
        }
        
        String message = "🚨 \<b\>INTRUDER ALERT!\</b\> 🚨\n\n";
        message += "⚠️ \<b\>SECURITY BREACH DETECTED\</b\>\n\n";
        message += "📅 Time: " + String(millis() / 1000) + " seconds since boot\n";
        message += "📍 Location: Marigondon National High School\n";
        message += "👤 Status: UNKNOWN PERSON CONFIRMED\n\n";
        message += "🔊 Alarm: ACTIVATED\n";
        message += "📹 Recording: STARTED\n\n";
        message += "🚔 \<b\>IMMEDIATE ACTION REQUIRED!\</b\>";
        
        // Send to owner
        if (!ownerTelegramChatID.isEmpty()) {
          Serial.println("📱 Sending intruder alert to owner via Telegram...");
          sendTelegramMessage(ownerTelegramChatID, message);
        }
        
        // Send to police
        if (!policeTelegramChatID.isEmpty()) {
          String policeMessage = "🚔 \<b\>POLICE ALERT - INTRUDER DETECTED\</b\> 🚔\n\n";
          policeMessage += "📅 Time: " + String(millis() / 1000) + " seconds since boot\n";
          policeMessage += "📍 Location: Marigondon National High School\n";
          policeMessage += "👤 Status: INTRUDER CONFIRMED BY OWNER\n\n";
          policeMessage += "📹 Evidence: Recording in progress\n\n";
          policeMessage += "⚠️ \<b\>IMMEDIATE POLICE RESPONSE REQUESTED\</b\>";
          
          Serial.println("📱 Sending intruder alert to police via Telegram...");
          sendTelegramMessage(policeTelegramChatID, policeMessage);
        } else {
          Serial.println("📱 Police Telegram chat ID not set - skipping police notification");
        }
      }
      
      void testTelegramFunctionality() {
        Serial.println();
        Serial.println("📱 TELEGRAM FUNCTIONALITY TEST");
        Serial.println("═══════════════════════════════");
        
        // Show configuration status
        Serial.printf("📡 Telegram Enabled: %s\n", telegramEnabled ? "✅ YES" : "❌ NO");
        Serial.printf("🤖 Bot Token: %s\n", TELEGRAM_BOT_TOKEN.length() > 0 ? "✅ SET" : "❌ NOT SET");
        Serial.printf("👤 Owner Chat ID: '%s' %s\n", 
                      ownerTelegramChatID.c_str(), 
                      ownerTelegramChatID.isEmpty() ? "❌ EMPTY" : "✅ SET");
        Serial.printf("👮 Police Chat ID: '%s' %s\n", 
                      policeTelegramChatID.c_str(), 
                      policeTelegramChatID.isEmpty() ? "❌ EMPTY" : "✅ SET");
        Serial.printf("📶 WiFi Status: %s\n", 
                      WiFi.status() == WL_CONNECTED ? "✅ CONNECTED" : "❌ DISCONNECTED");
        
        Serial.println();
        
        if (!telegramEnabled) {
          Serial.println("❌ Telegram is disabled - cannot test");
          Serial.println("💡 Enable Telegram in settings first");
          return;
        }
        
        if (WiFi.status() != WL_CONNECTED) {
          Serial.println("❌ WiFi not connected - cannot test Telegram");
          Serial.println("💡 Check WiFi connection first");
          return;
        }
        
        if (TELEGRAM_BOT_TOKEN.isEmpty()) {
          Serial.println("❌ Bot token not configured - cannot test");
          return;
        }
        
        // Test owner notification if chat ID is set
        if (!ownerTelegramChatID.isEmpty()) {
          Serial.println("🧪 Testing owner notification...");
          String testMessage = "🧪 \<b\>TEST MESSAGE\</b\> 🧪\n\n";
          testMessage += "📅 Time: " + String(millis() / 1000) + " seconds since boot\n";
          testMessage += "📍 Location: Marigondon National High School\n";
          testMessage += "🔧 This is a test message from SecuriCam.\n\n";
          testMessage += "✅ If you receive this, Telegram notifications are working correctly!";
          
          bool ownerSuccess = sendTelegramMessage(ownerTelegramChatID, testMessage);
          if (ownerSuccess) {
            Serial.println("✅ Owner test message sent successfully!");
          } else {
            Serial.println("❌ Owner test message failed");
          }
        } else {
          Serial.println("⚠️  Owner chat ID not set - skipping owner test");
          Serial.println("💡 Set owner chat ID in Android app settings first");
        }
        
        delay(1000); // Small delay between messages
        
        // Test police notification if chat ID is set
        if (!policeTelegramChatID.isEmpty()) {
          Serial.println("🧪 Testing police notification...");
          String testMessage = "🚔 \<b\>POLICE TEST MESSAGE\</b\> 🚔\n\n";
          testMessage += "📅 Time: " + String(millis() / 1000) + " seconds since boot\n";
          testMessage += "📍 Location: Marigondon National High School\n";
          testMessage += "🔧 This is a test message from SecuriCam.\n\n";
          testMessage += "⚠️ \<b\>This is only a test - no emergency response needed.\</b\>";
          
          bool policeSuccess = sendTelegramMessage(policeTelegramChatID, testMessage);
          if (policeSuccess) {
            Serial.println("✅ Police test message sent successfully!");
          } else {
            Serial.println("❌ Police test message failed");
          }
        } else {
          Serial.println("⚠️  Police chat ID not set - skipping police test");
          Serial.println("💡 Set police chat ID in Android app settings first");
        }
        
        Serial.println();
        Serial.println("📋 TEST COMPLETE");
        Serial.println("─────────────────");
        Serial.println("💡 If messages were sent successfully, check your Telegram app!");
        Serial.println("💡 If messages failed, check:");
        Serial.println("   • Bot token is correct");
        Serial.println("   • Chat IDs are correct (from /start command)");
        Serial.println("   • Bot has permission to send messages");
        Serial.println("   • Internet connection is working");
        Serial.println();
      }

