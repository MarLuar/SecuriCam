#!/usr/bin/env python3
"""
ESP32 Security System - Face Recognition Stream Bridge
Captures frames from ESP32 camera stream and processes them through the face recognition server
"""

import cv2
import requests
import time
import json
import logging
from datetime import datetime
from pathlib import Path
import threading
import queue
import numpy as np
from io import BytesIO

# Configuration
ESP32_CONFIG = {
    'ip': '10.210.171.192',  # Updated ESP32 IP
    'stream_port': 81,
    'api_port': 80,
}

FACE_RECOGNITION_CONFIG = {
    'server_url': 'http://127.0.0.1:5003',  # Face recognition server on localhost
    'api_key': 'test-laptop-key-123'
}

TELEGRAM_CONFIG = {
    'bot_token': '8465944909:AAHg7ml4qZ6oWX6NfVoo0jZvbrC1b6sV5Vg',
    'chat_id': '8331916929'
}

class ESP32StreamBridge:
    def __init__(self):
        self.logger = self._setup_logging()
        self.frame_queue = queue.Queue(maxsize=10)
        self.motion_detected = False
        self.processing = False
        self.last_recognition_time = 0
        self.recognition_cooldown = 30  # 30 seconds cooldown between recognitions
        
        self.logger.info("ESP32 Stream Bridge initialized")
        
    def _setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('esp32_bridge.log')
            ]
        )
        return logging.getLogger(__name__)

    def check_esp32_connection(self):
        """Check if ESP32 is reachable"""
        try:
            response = requests.get(
                f"http://{ESP32_CONFIG['ip']}:{ESP32_CONFIG['api_port']}/", 
                timeout=5
            )
            self.logger.info(f"ESP32 connection check: HTTP {response.status_code}")
            return response.status_code == 200
        except Exception as e:
            self.logger.error(f"ESP32 connection failed: {e}")
            return False

    def set_flash_led(self, state):
        """Control ESP32 flash LED (on/off)"""
        try:
            flash_value = 255 if state else 0  # 255 = on, 0 = off
            response = requests.get(
                f"http://{ESP32_CONFIG['ip']}:{ESP32_CONFIG['api_port']}/control?var=flash&val={flash_value}",
                timeout=5
            )
            
            if response.status_code == 200:
                self.logger.info(f"Flash LED {'ON' if state else 'OFF'}: Success")
                return True
            else:
                self.logger.warning(f"Flash LED control failed: HTTP {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"Error controlling flash LED: {e}")
            return False

    def turn_on_flash(self):
        """Turn on ESP32 flash LED"""
        return self.set_flash_led(True)

    def turn_off_flash(self):
        """Turn off ESP32 flash LED"""
        return self.set_flash_led(False)

    def check_face_recognition_server(self):
        """Check if face recognition server is reachable"""
        try:
            response = requests.get(
                f"{FACE_RECOGNITION_CONFIG['server_url']}/health",
                headers={'X-API-Key': FACE_RECOGNITION_CONFIG['api_key']},
                timeout=5
            )
            self.logger.info(f"Face recognition server check: HTTP {response.status_code}")
            return response.status_code == 200
        except Exception as e:
            self.logger.error(f"Face recognition server connection failed: {e}")
            return False

    def capture_frame_from_esp32(self):
        """Capture a single frame from ESP32 camera"""
        try:
            response = requests.get(
                f"http://{ESP32_CONFIG['ip']}:{ESP32_CONFIG['api_port']}/capture",
                timeout=10
            )
            
            if response.status_code == 200:
                # Convert response content to OpenCV image
                image_array = np.asarray(bytearray(response.content), dtype=np.uint8)
                frame = cv2.imdecode(image_array, cv2.IMREAD_COLOR)
                
                if frame is not None:
                    self.logger.info("Successfully captured frame from ESP32")
                    return frame
                else:
                    self.logger.error("Failed to decode captured frame")
                    return None
            else:
                self.logger.error(f"Failed to capture frame: HTTP {response.status_code}")
                return None
                
        except Exception as e:
            self.logger.error(f"Error capturing frame from ESP32: {e}")
            return None

    def send_frame_for_recognition(self, frame):
        """Send captured frame to face recognition server"""
        try:
            # Encode frame as JPEG
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            
            # Prepare multipart form data
            files = {
                'image': ('frame.jpg', buffer.tobytes(), 'image/jpeg')
            }
            
            headers = {
                'X-API-Key': FACE_RECOGNITION_CONFIG['api_key']
            }
            
            response = requests.post(
                f"{FACE_RECOGNITION_CONFIG['server_url']}/upload",
                files=files,
                headers=headers,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                self.logger.info(f"Face recognition response: {result}")
                return result
            else:
                self.logger.error(f"Face recognition failed: HTTP {response.status_code}")
                return None
                
        except Exception as e:
            self.logger.error(f"Error sending frame for recognition: {e}")
            return None

    def send_telegram_notification(self, person_name, confidence=None, is_unknown=False):
        """Send Telegram notification when person is recognized"""
        try:
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Load configuration from the config file
            config_path = Path(__file__).parent / 'config.json'
            if config_path.exists():
                with open(config_path, 'r') as f:
                    config = json.load(f)
                    telegram_config = config.get('telegram', {})
            else:
                telegram_config = {}
            
            # Determine message format and recipients
            if is_unknown and person_name in ["Unknown Person", "Unknown"]:
                # Unknown person detected - send to both regular chat and police
                message = telegram_config.get('message_format', {}).get('unknown_person', 
                    f"🚨 *ESP32 Security Alert*\\n\\n⚠️ **Unknown Person** detected\\n🕐 Time: {current_time}\\n🏠 Location: ESP32 Security Camera\\n🔴 Alert Level: HIGH")
                police_message = telegram_config.get('message_format', {}).get('police_alert', 
                    f"🚨 **POLICE ALERT** 🚨\\n\\n⚠️ **UNKNOWN INTRUDER DETECTED**\\n🕐 Time: {current_time}\\n📍 Location: ESP32 Security Camera System\\n🔴 Threat Level: HIGH\\n\\n⚡ Immediate response may be required\\n📱 Contact property owner if needed")
                
                message = message.format(time=current_time)
                police_message = police_message.format(time=current_time)
                
                # Send to regular chat
                success_regular = self._send_telegram_message(TELEGRAM_CONFIG['chat_id'], message, "regular user")
                
                # Send to police if enabled
                success_police = True
                if telegram_config.get('notify_police_on_unknown', True) and telegram_config.get('police_chat_id'):
                    success_police = self._send_telegram_message(telegram_config['police_chat_id'], police_message, "police officer")
                
                return success_regular and success_police
            else:
                # Known person detected - send only to regular chat
                message = telegram_config.get('message_format', {}).get('known_person', 
                    f"🚨 *ESP32 Security Alert*\\n\\n👤 **{person_name}** has arrived\\n🕐 Time: {current_time}\\n🏠 Location: ESP32 Security Camera\\n🎯 Confidence: {confidence:.2%}")
                
                message = message.format(name=person_name, time=current_time, confidence=confidence if confidence else 0)
                
                return self._send_telegram_message(TELEGRAM_CONFIG['chat_id'], message, "regular user")
                
        except Exception as e:
            self.logger.error(f"Error sending Telegram notification: {e}")
            return False
    
    def _send_telegram_message(self, chat_id, message, recipient_type):
        """Send a single Telegram message to specified chat ID"""
        try:
            url = f"https://api.telegram.org/bot{TELEGRAM_CONFIG['bot_token']}/sendMessage"
            
            payload = {
                'chat_id': chat_id,
                'text': message,
                'parse_mode': 'Markdown'
            }
            
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code == 200:
                self.logger.info(f"✅ Telegram notification sent to {recipient_type} (ID: {chat_id})")
                return True
            else:
                self.logger.error(f"❌ Telegram notification failed for {recipient_type}: HTTP {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.error(f"❌ Error sending Telegram message to {recipient_type}: {e}")
            return False

    def check_esp32_motion_status(self):
        """Check if ESP32 has detected motion"""
        try:
            response = requests.get(
                f"http://{ESP32_CONFIG['ip']}:{ESP32_CONFIG['api_port']}/motion_alert",
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get('motion_alert', False)
            else:
                return False
                
        except Exception as e:
            self.logger.debug(f"Motion check failed: {e}")
            return False

    def send_motion_response_to_esp32(self, known_person=True):
        """Send response back to ESP32 about whether person is known or unknown"""
        try:
            payload = {
                'known': known_person
            }
            
            response = requests.post(
                f"http://{ESP32_CONFIG['ip']}:{ESP32_CONFIG['api_port']}/motion_response",
                json=payload,
                timeout=5
            )
            
            if response.status_code == 200:
                self.logger.info(f"✅ Motion response sent to ESP32: known_person={known_person}")
                return True
            elif response.status_code == 500:
                # ESP32 might not be expecting a response (autonomous mode)
                self.logger.debug(f"📡 ESP32 not awaiting response (HTTP 500) - system running autonomously")
                return True  # Don't treat this as an error
            else:
                self.logger.warning(f"⚠️ Motion response failed: HTTP {response.status_code}")
                return False
                
        except Exception as e:
            self.logger.warning(f"⚠️ Motion response error (ESP32 may be autonomous): {e}")
            return False

    def process_motion_detection(self):
        """Main process for handling motion detection and face recognition"""
        current_time = time.time()
        
        # Check cooldown period
        if current_time - self.last_recognition_time < self.recognition_cooldown:
            self.logger.debug("Recognition in cooldown period, skipping")
            return False
            
        self.logger.info("🚨 Motion detected! Starting face recognition process...")
        
        # Capture frame from ESP32
        frame = self.capture_frame_from_esp32()
        if frame is None:
            self.logger.error("Failed to capture frame from ESP32")
            return False
        
        # Send frame for face recognition
        recognition_result = self.send_frame_for_recognition(frame)
        if recognition_result is None:
            self.logger.error("Face recognition failed")
            # Send unknown person response to ESP32
            self.send_motion_response_to_esp32(known_person=False)
            return False
        
        # Process recognition results
        recognized_faces = recognition_result.get('recognized_faces', [])
        
        if recognized_faces:
            # Known person detected
            for face in recognized_faces:
                person_name = face.get('name', 'Unknown')
                confidence = face.get('confidence', 0)
                
                self.logger.info(f"✅ Known person recognized: {person_name} ({confidence:.2%})")
                
                # Send Telegram notification
                self.send_telegram_notification(person_name, confidence)
            
            # Tell ESP32 it's a known person (no alarm)
            self.send_motion_response_to_esp32(known_person=True)
            self.last_recognition_time = current_time
            
        else:
            # Unknown person detected
            unknown_faces = recognition_result.get('unknown_faces', 0)
            
            if unknown_faces > 0:
                self.logger.info(f"⚠️ Unknown person detected ({unknown_faces} face(s))")
                
                # Send notification about unknown person
                self.send_telegram_notification("Unknown Person", is_unknown=True)
                
                # Tell ESP32 it's an unknown person (trigger alarm)
                self.send_motion_response_to_esp32(known_person=False)
                
            else:
                # No faces detected
                self.logger.info("ℹ️ No faces detected in motion")
                
                # Assume it's environmental motion (no person)
                self.send_motion_response_to_esp32(known_person=True)
        
        return True

    def start_monitoring(self):
        """Start the main monitoring loop"""
        self.logger.info("🚀 Starting ESP32 Security System - Face Recognition Integration")
        
        # Check connections
        if not self.check_esp32_connection():
            self.logger.error("❌ ESP32 not reachable! Check IP address and network connection.")
            return
            
        if not self.check_face_recognition_server():
            self.logger.error("❌ Face recognition server not reachable! Check server URL and API key.")
            return
        
        self.logger.info("✅ All systems connected successfully!")
        self.logger.info(f"📡 Monitoring ESP32 at {ESP32_CONFIG['ip']}")
        self.logger.info(f"🧠 Face recognition server: {FACE_RECOGNITION_CONFIG['server_url']}")
        self.logger.info(f"💬 Telegram notifications enabled")
        
        # Turn on flash LED for better lighting
        self.logger.info("💡 Turning on flash LED for better lighting...")
        if self.turn_on_flash():
            self.logger.info("✅ Flash LED is now ON continuously")
        else:
            self.logger.warning("⚠️ Flash LED control failed, continuing without flash")
        
        self.logger.info("🔄 Starting motion detection monitoring...")
        
        # Main monitoring loop
        try:
            while True:
                try:
                    # Check for motion detection from ESP32
                    if self.check_esp32_motion_status():
                        if not self.processing:
                            self.processing = True
                            self.process_motion_detection()
                            self.processing = False
                    
                    # Wait before next check
                    time.sleep(2)  # Check every 2 seconds
                    
                except KeyboardInterrupt:
                    self.logger.info("🛑 Stopping ESP32 bridge service...")
                    break
                except Exception as e:
                    self.logger.error(f"Error in main loop: {e}")
                    time.sleep(5)  # Wait 5 seconds before retrying
        
        finally:
            # Turn off flash when stopping
            self.logger.info("💡 Turning off flash LED...")
            self.turn_off_flash()

    def test_integration(self):
        """Test the integration components"""
        self.logger.info("🧪 Testing ESP32 Security System Integration")
        self.logger.info("=" * 50)
        
        # Test ESP32 connection
        self.logger.info("1. Testing ESP32 connection...")
        esp32_ok = self.check_esp32_connection()
        self.logger.info(f"   ESP32: {'✅ Connected' if esp32_ok else '❌ Failed'}")
        
        # Test face recognition server
        self.logger.info("2. Testing face recognition server...")
        face_ok = self.check_face_recognition_server()
        self.logger.info(f"   Face Recognition: {'✅ Connected' if face_ok else '❌ Failed'}")
        
        # Test frame capture
        if esp32_ok:
            self.logger.info("3. Testing frame capture...")
            frame = self.capture_frame_from_esp32()
            capture_ok = frame is not None
            self.logger.info(f"   Frame Capture: {'✅ Success' if capture_ok else '❌ Failed'}")
            
            if capture_ok:
                self.logger.info(f"   Frame size: {frame.shape}")
        
        # Test Telegram
        self.logger.info("4. Testing Telegram notification...")
        telegram_ok = self.send_telegram_notification("Test User", 0.95)
        self.logger.info(f"   Telegram: {'✅ Sent' if telegram_ok else '❌ Failed'}")
        
        self.logger.info("=" * 50)
        
        if esp32_ok and face_ok:
            self.logger.info("🎉 Integration test successful! Ready to start monitoring.")
            return True
        else:
            self.logger.info("❌ Integration test failed. Please fix configuration issues.")
            return False

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='ESP32 Security System - Face Recognition Bridge')
    parser.add_argument('--test', action='store_true', help='Run integration tests')
    parser.add_argument('--esp32-ip', default=ESP32_CONFIG['ip'], help='ESP32 IP address')
    parser.add_argument('--face-server', default=FACE_RECOGNITION_CONFIG['server_url'], help='Face recognition server URL')
    
    args = parser.parse_args()
    
    # Update configuration with command line arguments
    ESP32_CONFIG['ip'] = args.esp32_ip
    FACE_RECOGNITION_CONFIG['server_url'] = args.face_server
    
    # Create bridge instance
    bridge = ESP32StreamBridge()
    
    if args.test:
        # Run integration tests
        bridge.test_integration()
    else:
        # Start monitoring
        bridge.start_monitoring()

if __name__ == '__main__':
    main()
