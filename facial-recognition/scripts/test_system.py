#!/usr/bin/env python3
"""
ESP32-CAM Facial Recognition System - Test Script
Tests the complete system functionality including server, database, and face recognition
"""

import os
import sys
import time
import requests
import json
import sqlite3
import cv2
import numpy as np
from pathlib import Path
import tempfile
import unittest
from io import BytesIO

# Add the laptop-server directory to Python path
script_dir = Path(__file__).parent
project_root = script_dir.parent
server_dir = project_root / 'laptop-server'
sys.path.insert(0, str(server_dir))

# Import our modules
try:
    from config import *
    from database import db
    from facial_recognition import face_engine
    import app
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure you're running this from the correct directory and dependencies are installed")
    sys.exit(1)

class ESP32CAMSystemTest(unittest.TestCase):
    """Test suite for the ESP32-CAM facial recognition system"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment"""
        print("🧪 Setting up ESP32-CAM system tests...")
        
        # Create test directories
        cls.test_dir = Path(tempfile.mkdtemp(prefix='esp32cam_test_'))
        cls.test_images_dir = cls.test_dir / 'test_images'
        cls.test_images_dir.mkdir()
        
        # Create test database
        cls.test_db_path = cls.test_dir / 'test.db'
        
        print(f"📁 Test directory: {cls.test_dir}")
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test environment"""
        print("🧹 Cleaning up test environment...")
        import shutil
        shutil.rmtree(cls.test_dir, ignore_errors=True)
    
    def test_01_database_operations(self):
        """Test database functionality"""
        print("\n📊 Testing database operations...")
        
        # Test database initialization
        from database import FaceDatabase
        test_db = FaceDatabase(self.test_db_path)
        
        # Test adding a known face
        face_encoding = np.random.rand(128)  # Mock face encoding
        face_id = test_db.add_known_face("test_person", face_encoding, "test.jpg", "Test person")
        
        self.assertIsInstance(face_id, int)
        self.assertGreater(face_id, 0)
        
        # Test retrieving known faces
        known_faces = test_db.get_known_faces()
        self.assertEqual(len(known_faces), 1)
        self.assertEqual(known_faces[0]['name'], "test_person")
        
        # Test saving recognition result
        result_id = test_db.save_recognition_result(
            image_path="test_image.jpg",
            faces_detected=1,
            recognized_faces=[{"name": "test_person", "confidence": 0.95}],
            unknown_faces=0,
            processing_time_ms=1500,
            confidence_scores=[0.95]
        )
        
        self.assertIsInstance(result_id, int)
        self.assertGreater(result_id, 0)
        
        # Test getting recognition results
        results = test_db.get_recognition_results(limit=10)
        self.assertEqual(len(results), 1)
        
        print("✅ Database operations test passed")
    
    def test_02_face_recognition_engine(self):
        """Test face recognition functionality"""
        print("\n👤 Testing face recognition engine...")
        
        # Create a simple test image (solid color)
        test_image = np.zeros((300, 300, 3), dtype=np.uint8)
        test_image[:] = (128, 128, 128)  # Gray image
        
        test_image_path = self.test_images_dir / "test_image.jpg"
        cv2.imwrite(str(test_image_path), test_image)
        
        # Test image processing (will find no faces, but shouldn't crash)
        result = face_engine.process_image(str(test_image_path))
        
        self.assertIsInstance(result, dict)
        self.assertIn('success', result)
        self.assertIn('faces_detected', result)
        self.assertIn('processing_time_ms', result)
        
        # Should detect 0 faces in a gray image
        self.assertEqual(result['faces_detected'], 0)
        
        print("✅ Face recognition engine test passed")
    
    def test_03_configuration_validation(self):
        """Test configuration validation"""
        print("\n⚙️  Testing configuration...")
        
        # Test configuration validation
        from config import validate_config
        errors = validate_config()
        
        # Print any configuration warnings
        if errors:
            print("⚠️  Configuration warnings:")
            for error in errors:
                print(f"   - {error}")
        
        # Essential components should be importable
        self.assertTrue(hasattr(sys.modules['config'], 'SERVER_HOST'))
        self.assertTrue(hasattr(sys.modules['config'], 'SERVER_PORT'))
        self.assertTrue(hasattr(sys.modules['config'], 'API_KEY'))
        
        print("✅ Configuration test passed")
    
    def test_04_flask_app_creation(self):
        """Test Flask application creation"""
        print("\n🌐 Testing Flask application...")
        
        # Test that the Flask app can be created
        test_app = app.app
        
        self.assertIsNotNone(test_app)
        self.assertEqual(test_app.name, 'app')
        
        # Test app configuration
        self.assertIn('MAX_CONTENT_LENGTH', test_app.config)
        self.assertIn('UPLOAD_FOLDER', test_app.config)
        
        print("✅ Flask application test passed")
    
    def test_05_api_endpoints_structure(self):
        """Test API endpoints structure (without running server)"""
        print("\n🔌 Testing API endpoints structure...")
        
        # Test that key routes are defined
        test_app = app.app
        
        route_names = [rule.rule for rule in test_app.url_map.iter_rules()]
        
        expected_routes = [
            '/health',
            '/upload',
            '/login',
            '/',
            '/api/stats',
            '/faces',
            '/api/reload_faces'
        ]
        
        for expected_route in expected_routes:
            self.assertIn(expected_route, route_names, f"Route {expected_route} not found")
        
        print("✅ API endpoints structure test passed")

def create_test_image_with_face():
    """Create a test image with a simple face-like pattern"""
    # Create a 400x400 image
    img = np.zeros((400, 400, 3), dtype=np.uint8)
    img[:] = (240, 240, 240)  # Light gray background
    
    # Draw a simple face-like pattern
    center = (200, 200)
    
    # Face outline (circle)
    cv2.circle(img, center, 80, (200, 180, 160), -1)
    
    # Eyes
    cv2.circle(img, (170, 170), 8, (0, 0, 0), -1)
    cv2.circle(img, (230, 170), 8, (0, 0, 0), -1)
    
    # Nose
    cv2.line(img, (200, 180), (200, 210), (0, 0, 0), 2)
    
    # Mouth
    cv2.ellipse(img, (200, 230), (20, 10), 0, 0, 180, (0, 0, 0), 2)
    
    return img

def run_integration_tests():
    """Run integration tests that require server to be running"""
    print("\n🔗 Running integration tests...")
    
    server_url = f"http://localhost:{SERVER_PORT}"
    api_key = API_KEY
    
    print(f"Testing server at: {server_url}")
    
    try:
        # Test health endpoint
        print("Testing health endpoint...")
        response = requests.get(
            f"{server_url}/health",
            headers={'X-API-Key': api_key},
            timeout=5
        )
        
        if response.status_code == 200:
            print("✅ Health endpoint test passed")
            health_data = response.json()
            print(f"   Server status: {health_data.get('status')}")
            print(f"   Version: {health_data.get('version')}")
        else:
            print(f"❌ Health endpoint test failed: {response.status_code}")
            return False
        
        # Test image upload endpoint
        print("Testing image upload...")
        
        # Create test image
        test_img = create_test_image_with_face()
        
        # Convert to JPEG bytes
        _, buffer = cv2.imencode('.jpg', test_img)
        image_bytes = BytesIO(buffer.tobytes())
        
        files = {'image': ('test.jpg', image_bytes, 'image/jpeg')}
        
        response = requests.post(
            f"{server_url}/upload",
            files=files,
            headers={'X-API-Key': api_key},
            timeout=30
        )
        
        if response.status_code == 200:
            print("✅ Image upload test passed")
            upload_data = response.json()
            print(f"   Status: {upload_data.get('status')}")
            print(f"   Faces detected: {upload_data.get('faces_detected')}")
            print(f"   Processing time: {upload_data.get('processing_time_ms')}ms")
        else:
            print(f"❌ Image upload test failed: {response.status_code}")
            if response.text:
                print(f"   Error: {response.text}")
            return False
        
        print("✅ Integration tests passed")
        return True
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Integration test failed - Server not accessible: {e}")
        print("   Make sure the server is running with: python app.py")
        return False

def main():
    """Main test runner"""
    print("🚀 ESP32-CAM Facial Recognition System - Test Suite")
    print("=" * 60)
    
    # Check if we're in the correct directory
    if not (server_dir / 'app.py').exists():
        print("❌ Error: Please run this script from the project root directory")
        print("   Expected structure: esp32-cam-facial-recognition/scripts/test_system.py")
        sys.exit(1)
    
    # Change to server directory for imports
    os.chdir(str(server_dir))
    
    # Run unit tests
    print("\n🧪 Running unit tests...")
    suite = unittest.TestLoader().loadTestsFromTestCase(ESP32CAMSystemTest)
    runner = unittest.TextTestRunner(verbosity=0)
    result = runner.run(suite)
    
    if result.wasSuccessful():
        print("✅ All unit tests passed!")
    else:
        print("❌ Some unit tests failed!")
        for failure in result.failures + result.errors:
            print(f"   - {failure[0]}: {failure[1]}")
    
    # Ask if user wants to run integration tests
    print("\n" + "=" * 60)
    print("🔗 Integration tests require the server to be running")
    print("   To run integration tests:")
    print("   1. Open another terminal")
    print("   2. cd laptop-server")
    print("   3. source venv/bin/activate")
    print("   4. python app.py")
    print("   5. Wait for server to start")
    print("")
    
    run_integration = input("Run integration tests now? (y/N): ").lower().strip()
    
    if run_integration == 'y':
        integration_success = run_integration_tests()
        if not integration_success:
            result.wasSuccessful = lambda: False
    
    # Summary
    print("\n" + "=" * 60)
    if result.wasSuccessful():
        print("🎉 All tests completed successfully!")
        print("\nYour ESP32-CAM system is ready to use:")
        print("1. ✅ Database operations working")
        print("2. ✅ Face recognition engine working") 
        print("3. ✅ Configuration valid")
        print("4. ✅ Flask application working")
        print("5. ✅ API endpoints defined")
        
        if run_integration == 'y':
            print("6. ✅ Server integration working")
        
        print("\nNext steps:")
        print("- Configure your ESP32-CAM (esp32-cam/config.h)")
        print("- Add known faces to the system")
        print("- Start capturing and recognizing faces!")
        
    else:
        print("❌ Some tests failed. Please check the errors above.")
        print("\nCommon issues:")
        print("- Missing dependencies (run install_dependencies.sh)")
        print("- Incorrect directory structure")
        print("- Configuration errors")
        
        sys.exit(1)

if __name__ == '__main__':
    main()
