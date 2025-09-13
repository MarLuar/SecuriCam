#!/usr/bin/env python3
"""
ESP32 Security System Integration Test Script
Tests the complete integration between ESP32, Android app, and attendance server
"""

import requests
import json
import time
from datetime import datetime
import argparse

# Configuration
ESP32_IP = "10.210.171.192"  # Default ESP32 IP
ATTENDANCE_SERVER_URL = "http://127.0.0.1:5003"
API_KEY = "test-laptop-key-123"

class IntegrationTester:
    def __init__(self, esp32_ip, attendance_url, api_key):
        self.esp32_ip = esp32_ip
        self.attendance_url = attendance_url
        self.api_key = api_key
        self.headers = {"X-API-Key": api_key}
        
    def test_esp32_endpoints(self):
        """Test ESP32 security system endpoints"""
        print("=" * 60)
        print("TESTING ESP32 SECURITY SYSTEM ENDPOINTS")
        print("=" * 60)
        
        # Test basic connectivity
        print(f"\n1. Testing basic connectivity to ESP32 at {self.esp32_ip}...")
        try:
            response = requests.get(f"http://{self.esp32_ip}/", timeout=5)
            print(f"   ✅ ESP32 web interface: {response.status_code}")
        except Exception as e:
            print(f"   ❌ ESP32 web interface failed: {e}")
        
        # Test motion alert endpoint
        print("\n2. Testing /motion_alert endpoint...")
        try:
            response = requests.get(f"http://{self.esp32_ip}/motion_alert", timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Motion alert endpoint: {data}")
            else:
                print(f"   ⚠️  Motion alert status: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Motion alert failed: {e}")
        
        # Test debug status endpoint
        print("\n3. Testing /debug_status endpoint...")
        try:
            response = requests.get(f"http://{self.esp32_ip}/debug_status", timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Debug status: {json.dumps(data, indent=2)}")
            else:
                print(f"   ⚠️  Debug status code: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Debug status failed: {e}")
        
        # Test capture endpoint
        print("\n4. Testing /capture endpoint...")
        try:
            response = requests.get(f"http://{self.esp32_ip}/capture", timeout=10)
            if response.status_code == 200 and response.headers.get('content-type', '').startswith('image'):
                print(f"   ✅ Image capture: {len(response.content)} bytes")
            else:
                print(f"   ⚠️  Capture status: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Image capture failed: {e}")
        
        # Test motion response endpoint (POST)
        print("\n5. Testing /motion_response endpoint...")
        try:
            test_payload = {"known": True}
            response = requests.post(f"http://{self.esp32_ip}/motion_response", 
                                   json=test_payload, timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Motion response: {data}")
            else:
                print(f"   ⚠️  Motion response status: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Motion response failed: {e}")
    
    def test_attendance_server_endpoints(self):
        """Test attendance server integration endpoints"""
        print("\n" + "=" * 60)
        print("TESTING ATTENDANCE SERVER INTEGRATION ENDPOINTS")
        print("=" * 60)
        
        # Test health check
        print(f"\n1. Testing attendance server connectivity at {self.attendance_url}...")
        try:
            response = requests.get(f"{self.attendance_url}/health", headers=self.headers, timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Health check: {data}")
            else:
                print(f"   ⚠️  Health check status: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Health check failed: {e}")
        
        # Test check_recognition endpoint
        print("\n2. Testing /api/security/check_recognition endpoint...")
        try:
            response = requests.get(f"{self.attendance_url}/api/security/check_recognition?window_seconds=30", 
                                  headers=self.headers, timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Check recognition: {json.dumps(data, indent=2)}")
            else:
                print(f"   ⚠️  Check recognition status: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Check recognition failed: {e}")
        
        # Test identify_current endpoint (would need actual image for full test)
        print("\n3. Testing /api/security/identify_current endpoint structure...")
        try:
            # This would normally include actual image data
            print("   ℹ️  This endpoint requires image data for full testing")
            print("   ℹ️  Expected: POST with multipart/form-data containing 'image' field")
            response = requests.post(f"{self.attendance_url}/api/security/identify_current", 
                                   headers=self.headers, timeout=5)
            # Expected to fail without image, but should give proper error
            if response.status_code == 400:
                print("   ✅ Endpoint properly validates input (400 error expected)")
            else:
                print(f"   ⚠️  Unexpected response: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Identify current failed: {e}")
        
        # Test integration stats
        print("\n4. Testing /api/security/stats endpoint...")
        try:
            response = requests.get(f"{self.attendance_url}/api/security/stats", 
                                  headers=self.headers, timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Integration stats: {json.dumps(data, indent=2)}")
            else:
                print(f"   ⚠️  Stats status: {response.status_code}")
        except Exception as e:
            print(f"   ❌ Stats failed: {e}")
    
    def test_integration_flow(self):
        """Test the complete integration flow"""
        print("\n" + "=" * 60)
        print("TESTING COMPLETE INTEGRATION FLOW")
        print("=" * 60)
        
        print("\n1. Simulating motion detection flow...")
        
        # Step 1: Check if ESP32 has motion alert
        try:
            response = requests.get(f"http://{self.esp32_ip}/motion_alert", timeout=5)
            motion_status = response.json() if response.status_code == 200 else {}
            print(f"   📡 ESP32 motion status: {motion_status}")
        except Exception as e:
            print(f"   ❌ Motion check failed: {e}")
            return
        
        # Step 2: Check attendance server for recent recognitions
        try:
            response = requests.get(f"{self.attendance_url}/api/security/check_recognition?window_seconds=30", 
                                  headers=self.headers, timeout=5)
            recognition_status = response.json() if response.status_code == 200 else {}
            print(f"   🎓 Attendance check: {recognition_status}")
        except Exception as e:
            print(f"   ❌ Attendance check failed: {e}")
        
        # Step 3: Simulate capture and identification
        print("\n2. Simulating image capture and identification...")
        try:
            # Get image from ESP32
            image_response = requests.get(f"http://{self.esp32_ip}/capture", timeout=10)
            if image_response.status_code == 200:
                print(f"   📸 Captured image: {len(image_response.content)} bytes")
                
                # Send to attendance server for identification
                files = {'image': ('snapshot.jpg', image_response.content, 'image/jpeg')}
                identify_response = requests.post(f"{self.attendance_url}/api/security/identify_current",
                                                files=files, headers=self.headers, timeout=10)
                if identify_response.status_code == 200:
                    identification = identify_response.json()
                    print(f"   🔍 Identification result: {identification}")
                    
                    # Simulate sending result back to ESP32
                    if identification.get('is_known_person', False):
                        esp32_response = {"known": True}
                    else:
                        esp32_response = {"known": False}
                    
                    motion_response = requests.post(f"http://{self.esp32_ip}/motion_response",
                                                  json=esp32_response, timeout=5)
                    print(f"   📤 Sent decision to ESP32: {esp32_response}")
                    print(f"   📥 ESP32 response: {motion_response.status_code}")
                else:
                    print(f"   ❌ Identification failed: {identify_response.status_code}")
            else:
                print(f"   ❌ Image capture failed: {image_response.status_code}")
        except Exception as e:
            print(f"   ❌ Integration flow failed: {e}")
    
    def run_all_tests(self):
        """Run all integration tests"""
        print("ESP32 SECURITY SYSTEM INTEGRATION TEST")
        print("=" * 60)
        print(f"ESP32 IP: {self.esp32_ip}")
        print(f"Attendance Server: {self.attendance_url}")
        print(f"Test Time: {datetime.now().isoformat()}")
        
        self.test_esp32_endpoints()
        self.test_attendance_server_endpoints()
        self.test_integration_flow()
        
        print("\n" + "=" * 60)
        print("INTEGRATION TEST COMPLETE")
        print("=" * 60)
        print("\nFor manual testing:")
        print("1. Start attendance server: cd portable_face_recognition && python app.py")
        print("2. Start stream bridge: python stream_bridge.py")
        print("3. Power on ESP32 security camera")
        print("4. Install and configure Android SecuriCam app")
        print("5. Trigger motion detection on ESP32 (wave in front of PIR sensor)")
        print("6. Verify Android app receives motion alert")
        print("7. Test 'Identify (Attendance)' menu option in Android app")

def main():
    parser = argparse.ArgumentParser(description='Test ESP32 security system integration')
    parser.add_argument('--esp32-ip', default=ESP32_IP, help='ESP32 camera IP address')
    parser.add_argument('--attendance-url', default=ATTENDANCE_SERVER_URL, help='Attendance server URL')
    parser.add_argument('--api-key', default=API_KEY, help='API key for attendance server')
    
    args = parser.parse_args()
    
    tester = IntegrationTester(args.esp32_ip, args.attendance_url, args.api_key)
    tester.run_all_tests()

if __name__ == "__main__":
    main()
