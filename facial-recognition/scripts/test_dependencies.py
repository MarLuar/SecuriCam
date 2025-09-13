#!/usr/bin/env python3
"""
Quick test to verify all dependencies are installed correctly
Run this before the webcam test to make sure everything is working
"""

import sys
from pathlib import Path

print("🔍 Testing ESP32-CAM Facial Recognition Dependencies")
print("=" * 55)

def test_import(module_name, description=""):
    """Test importing a module"""
    try:
        __import__(module_name)
        print(f"✅ {module_name:<20} {description}")
        return True
    except ImportError as e:
        print(f"❌ {module_name:<20} FAILED - {e}")
        return False

def test_opencv():
    """Test OpenCV specifically"""
    try:
        import cv2
        version = cv2.__version__
        print(f"✅ {'opencv-python':<20} Version: {version}")
        
        # Test camera backends
        backends = []
        if cv2.CAP_V4L2:
            backends.append("V4L2")
        if cv2.CAP_GSTREAMER:
            backends.append("GStreamer") 
        
        print(f"   Available backends: {', '.join(backends) if backends else 'None'}")
        return True
    except ImportError as e:
        print(f"❌ {'opencv-python':<20} FAILED - {e}")
        return False

def test_face_recognition():
    """Test face_recognition library"""
    try:
        import face_recognition
        import dlib
        
        dlib_version = dlib.version() if hasattr(dlib, 'version') else "unknown"
        print(f"✅ {'face_recognition':<20} Available")
        print(f"✅ {'dlib':<20} Version: {dlib_version}")
        
        # Test basic functionality
        import numpy as np
        test_image = np.zeros((100, 100, 3), dtype=np.uint8)
        locations = face_recognition.face_locations(test_image)
        print(f"   Face detection test: OK (found {len(locations)} faces in test image)")
        
        return True
    except ImportError as e:
        print(f"❌ {'face_recognition':<20} FAILED - {e}")
        return False
    except Exception as e:
        print(f"❌ {'face_recognition':<20} Runtime error - {e}")
        return False

def test_camera_access():
    """Test camera access"""
    try:
        import cv2
        
        print("\n🎥 Testing camera access...")
        
        # Try to open camera
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("❌ Could not open camera (device 0)")
            
            # Try alternative camera IDs
            for cam_id in [1, 2]:
                cap = cv2.VideoCapture(cam_id)
                if cap.isOpened():
                    print(f"✅ Camera found at device {cam_id}")
                    break
                cap.release()
            else:
                print("❌ No camera found on devices 0, 1, or 2")
                return False
        else:
            print("✅ Camera accessible (device 0)")
        
        # Test frame capture
        ret, frame = cap.read()
        if ret and frame is not None:
            height, width = frame.shape[:2]
            print(f"✅ Frame capture working: {width}x{height}")
        else:
            print("❌ Could not capture frame from camera")
            cap.release()
            return False
        
        cap.release()
        return True
        
    except Exception as e:
        print(f"❌ Camera test failed: {e}")
        return False

def main():
    """Run all dependency tests"""
    
    print("\n📦 Testing Python Modules:")
    print("-" * 30)
    
    modules_to_test = [
        ("numpy", "Numerical computing"),
        ("PIL", "Image processing"),
        ("flask", "Web framework"),
        ("sqlite3", "Database (built-in)"),
        ("pathlib", "File paths (built-in)"),
        ("json", "JSON handling (built-in)"),
        ("time", "Time utilities (built-in)"),
        ("threading", "Threading support (built-in)"),
    ]
    
    all_passed = True
    
    for module, desc in modules_to_test:
        if not test_import(module, desc):
            all_passed = False
    
    print("\n🎨 Testing Computer Vision:")
    print("-" * 30)
    
    if not test_opencv():
        all_passed = False
    
    if not test_face_recognition():
        all_passed = False
    
    # Test camera (optional)
    print("\n📹 Testing Hardware:")
    print("-" * 30)
    camera_works = test_camera_access()
    
    # Summary
    print("\n" + "=" * 55)
    if all_passed:
        print("🎉 All dependencies are working correctly!")
        
        if camera_works:
            print("✅ Camera access is working")
            print("\n🚀 Ready to run webcam test:")
            print("   python scripts/test_webcam.py")
        else:
            print("⚠️  Camera access issues detected")
            print("   - Make sure camera is connected")
            print("   - Close other applications using camera")
            print("   - Try different camera ID: --camera 1")
        
    else:
        print("❌ Some dependencies are missing or not working")
        print("\n🔧 To fix issues:")
        print("   cd esp32-cam-facial-recognition")
        print("   ./scripts/install_dependencies.sh")
        print("   # Or install manually:")
        print("   pip install opencv-python face-recognition flask pillow numpy")
    
    print("\n💡 System Information:")
    print(f"   Python version: {sys.version}")
    print(f"   Platform: {sys.platform}")
    
    return all_passed and camera_works

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
