#!/usr/bin/env python3
"""
ESP32 Security System with Face Recognition - Startup Script
This script starts all necessary components for the integrated system
"""

import os
import sys
import json
import time
import logging
import subprocess
import threading
import signal
from pathlib import Path
from datetime import datetime

# Add parent directories to path
sys.path.append('/home/koogs/Documents/esp32-cam-facial-recognition/portable_face_recognition')
sys.path.append('/home/koogs/Documents/esp32-security-system/integration')

class IntegratedSystemManager:
    def __init__(self):
        self.logger = self._setup_logging()
        self.config = self._load_config()
        self.processes = {}
        self.running = False
        self.bridge_thread = None
        
        # Set up signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
    def _setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(),
                logging.FileHandler('integrated_system.log')
            ]
        )
        return logging.getLogger(__name__)
        
    def _load_config(self):
        """Load configuration from config.json"""
        try:
            config_path = Path(__file__).parent / 'config.json'
            with open(config_path, 'r') as f:
                config = json.load(f)
            self.logger.info("Configuration loaded successfully")
            return config
        except Exception as e:
            self.logger.error(f"Failed to load configuration: {e}")
            sys.exit(1)
            
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        self.logger.info(f"Received signal {signum}, shutting down...")
        self.stop_system()
        
    def check_dependencies(self):
        """Check if all dependencies are available"""
        self.logger.info("Checking system dependencies...")
        
        dependencies = {
            'face_recognition_server': '/home/koogs/Documents/esp32-cam-facial-recognition/portable_face_recognition',
            'bridge_service': '/home/koogs/Documents/esp32-security-system/integration',
        }
        
        for name, path in dependencies.items():
            if not Path(path).exists():
                self.logger.error(f"Dependency missing: {name} at {path}")
                return False
            self.logger.info(f"✓ {name}: Available")
            
        return True
        
    def start_face_recognition_server(self):
        """Start the face recognition server"""
        self.logger.info("Starting face recognition server...")
        
        try:
            face_server_path = '/home/koogs/Documents/esp32-cam-facial-recognition/portable_face_recognition'
            
            # Change to face recognition server directory
            os.chdir(face_server_path)
            
            # Start the server process
            process = subprocess.Popen([
                'python3', 'app.py'
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            
            self.processes['face_recognition_server'] = process
            self.logger.info(f"Face recognition server started (PID: {process.pid})")
            
            # Give the server time to start
            time.sleep(5)
            
            # Check if process is still running
            if process.poll() is None:
                self.logger.info("✓ Face recognition server is running")
                return True
            else:
                stdout, stderr = process.communicate()
                self.logger.error(f"Face recognition server failed to start: {stderr}")
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to start face recognition server: {e}")
            return False
            
    def start_bridge_service(self):
        """Start the ESP32 bridge service in a thread"""
        self.logger.info("Starting ESP32 bridge service...")
        
        try:
            # Import and run the bridge service
            from esp32_stream_bridge import ESP32StreamBridge
            
            # Update bridge configuration from our config file
            import esp32_stream_bridge
            esp32_stream_bridge.ESP32_CONFIG['ip'] = self.config['esp32']['ip_address']
            esp32_stream_bridge.ESP32_CONFIG['api_port'] = self.config['esp32']['api_port']
            esp32_stream_bridge.ESP32_CONFIG['stream_port'] = self.config['esp32']['stream_port']
            
            esp32_stream_bridge.FACE_RECOGNITION_CONFIG['server_url'] = self.config['face_recognition_server']['url']
            esp32_stream_bridge.FACE_RECOGNITION_CONFIG['api_key'] = self.config['face_recognition_server']['api_key']
            
            esp32_stream_bridge.TELEGRAM_CONFIG['bot_token'] = self.config['telegram']['bot_token']
            esp32_stream_bridge.TELEGRAM_CONFIG['chat_id'] = self.config['telegram']['chat_id']
            
            # Create bridge instance
            self.bridge = ESP32StreamBridge()
            
            # Test the integration first
            if not self.bridge.test_integration():
                self.logger.error("Bridge integration test failed")
                return False
            
            # Start bridge in a separate thread
            def run_bridge():
                try:
                    self.bridge.start_monitoring()
                except Exception as e:
                    self.logger.error(f"Bridge service error: {e}")
            
            self.bridge_thread = threading.Thread(target=run_bridge, daemon=True)
            self.bridge_thread.start()
            
            self.logger.info("✓ ESP32 bridge service started")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to start bridge service: {e}")
            return False
            
    def check_system_health(self):
        """Check health of all system components"""
        self.logger.info("Checking system health...")
        
        health_status = {
            'face_recognition_server': False,
            'esp32_device': False,
            'telegram': False,
            'overall': False
        }
        
        try:
            # Check face recognition server
            import requests
            response = requests.get(
                f"{self.config['face_recognition_server']['url']}/health",
                headers={'X-API-Key': self.config['face_recognition_server']['api_key']},
                timeout=5
            )
            health_status['face_recognition_server'] = response.status_code == 200
            
            # Check ESP32 device
            response = requests.get(
                f"http://{self.config['esp32']['ip_address']}:{self.config['esp32']['api_port']}/",
                timeout=5
            )
            health_status['esp32_device'] = response.status_code == 200
            
            # Check Telegram (simplified check)
            health_status['telegram'] = bool(self.config['telegram']['bot_token'] and 
                                           self.config['telegram']['chat_id'])
            
            health_status['overall'] = all([
                health_status['face_recognition_server'],
                health_status['esp32_device'],
                health_status['telegram']
            ])
            
        except Exception as e:
            self.logger.error(f"Health check error: {e}")
            
        # Report status
        for component, status in health_status.items():
            status_icon = "✓" if status else "✗"
            self.logger.info(f"  {status_icon} {component}: {'Healthy' if status else 'Failed'}")
            
        return health_status['overall']
        
    def send_startup_notification(self):
        """Send Telegram notification about system startup"""
        try:
            import requests
            
            message = (
                f"🚀 *ESP32 Security System Started*\\n\\n"
                f"🕐 Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\\n"
                f"🏠 ESP32 Device: {self.config['esp32']['ip_address']}\\n"
                f"🧠 Face Recognition Server: Online\\n"
                f"💬 Telegram Integration: Active\\n\\n"
                f"✅ System ready for security monitoring!"
            )
            
            url = f"https://api.telegram.org/bot{self.config['telegram']['bot_token']}/sendMessage"
            payload = {
                'chat_id': self.config['telegram']['chat_id'],
                'text': message,
                'parse_mode': 'Markdown'
            }
            
            response = requests.post(url, json=payload, timeout=10)
            
            if response.status_code == 200:
                self.logger.info("Startup notification sent via Telegram")
            else:
                self.logger.warning("Failed to send startup notification")
                
        except Exception as e:
            self.logger.warning(f"Failed to send startup notification: {e}")
            
    def start_system(self):
        """Start the complete integrated system"""
        self.logger.info("🚀 Starting ESP32 Security System with Face Recognition")
        self.logger.info("=" * 60)
        
        # Check dependencies
        if not self.check_dependencies():
            self.logger.error("Dependency check failed. Cannot start system.")
            return False
            
        # Start face recognition server
        if not self.start_face_recognition_server():
            self.logger.error("Failed to start face recognition server")
            return False
            
        # Wait for server to fully initialize
        self.logger.info("Waiting for face recognition server to initialize...")
        time.sleep(10)
        
        # Start bridge service
        if not self.start_bridge_service():
            self.logger.error("Failed to start bridge service")
            self.stop_system()
            return False
            
        # Perform health check
        if not self.check_system_health():
            self.logger.warning("Some system components are not healthy")
            
        # Send startup notification
        self.send_startup_notification()
        
        self.running = True
        self.logger.info("✅ Integrated system started successfully!")
        self.logger.info("🔄 System is now monitoring for security events...")
        
        return True
        
    def stop_system(self):
        """Stop all system components"""
        self.logger.info("🛑 Stopping ESP32 Security System...")
        
        self.running = False
        
        # Stop bridge service
        if hasattr(self, 'bridge') and self.bridge:
            self.logger.info("Stopping bridge service...")
            # The bridge monitoring loop will exit when KeyboardInterrupt is raised
            
        # Stop face recognition server
        if 'face_recognition_server' in self.processes:
            process = self.processes['face_recognition_server']
            if process.poll() is None:  # Process is still running
                self.logger.info("Stopping face recognition server...")
                process.terminate()
                
                # Wait for graceful shutdown
                try:
                    process.wait(timeout=10)
                    self.logger.info("Face recognition server stopped gracefully")
                except subprocess.TimeoutExpired:
                    self.logger.warning("Force killing face recognition server...")
                    process.kill()
                    
        self.logger.info("✅ System shutdown complete")
        
    def run(self):
        """Main run loop"""
        if not self.start_system():
            self.logger.error("Failed to start system")
            return 1
            
        try:
            # Keep the main thread alive
            while self.running:
                time.sleep(1)
                
                # Check if face recognition server is still running
                if 'face_recognition_server' in self.processes:
                    process = self.processes['face_recognition_server']
                    if process.poll() is not None:
                        self.logger.error("Face recognition server has stopped unexpectedly")
                        break
                        
        except KeyboardInterrupt:
            self.logger.info("Received interrupt signal")
        finally:
            self.stop_system()
            
        return 0

def main():
    """Main function"""
    print("ESP32 Security System with Face Recognition Integration")
    print("=" * 60)
    print("This will start:")
    print("1. Face Recognition Server (Flask)")
    print("2. ESP32 Bridge Service (Python)")
    print("3. Telegram Integration")
    print()
    
    # Ask for confirmation
    try:
        response = input("Start integrated system? (y/N): ").strip().lower()
        if response not in ['y', 'yes']:
            print("Startup cancelled.")
            return 0
    except KeyboardInterrupt:
        print("\\nStartup cancelled.")
        return 0
    
    # Create and run system manager
    manager = IntegratedSystemManager()
    return manager.run()

if __name__ == '__main__':
    sys.exit(main())
