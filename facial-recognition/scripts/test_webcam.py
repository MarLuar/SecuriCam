#!/usr/bin/env python3
"""
ESP32-CAM Facial Recognition System - Webcam Test
Test the facial recognition system using laptop webcam before ESP32 integration
"""

import cv2
import numpy as np
import os
import sys
import time
from pathlib import Path
import argparse

# Add the portable_face_recognition directory to Python path
script_dir = Path(__file__).parent
project_root = script_dir.parent
server_dir = project_root / 'portable_face_recognition'
sys.path.insert(0, str(server_dir))

print("🎥 ESP32-CAM Facial Recognition - Webcam Test")
print("=" * 55)

# Import our modules
try:
    from config import *
    from database import db
    from facial_recognition import face_engine
    print("✅ Successfully imported recognition modules")
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please make sure you've installed dependencies:")
    print("   cd esp32-cam-facial-recognition")
    print("   ./scripts/install_dependencies.sh")
    sys.exit(1)

class WebcamFaceRecognitionTest:
    def __init__(self):
        self.cap = None
        self.known_faces_added = 0
        self.temp_images_dir = server_dir / 'temp_webcam_images'
        self.temp_images_dir.mkdir(exist_ok=True)
        
    def initialize_camera(self, camera_id=0):
        """Initialize webcam"""
        print(f"🎥 Initializing webcam (camera {camera_id})...")
        
        # Try different camera backends
        backends = [cv2.CAP_V4L2, cv2.CAP_GSTREAMER, cv2.CAP_ANY]
        
        for backend in backends:
            try:
                self.cap = cv2.VideoCapture(camera_id, backend)
                if self.cap.isOpened():
                    # Set camera properties
                    self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    self.cap.set(cv2.CAP_PROP_FPS, 30)
                    
                    # Test capture
                    ret, frame = self.cap.read()
                    if ret and frame is not None:
                        print(f"✅ Camera initialized successfully using backend {backend}")
                        print(f"   Resolution: {int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))}x{int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))}")
                        return True
                    else:
                        self.cap.release()
            except Exception as e:
                print(f"⚠️  Backend {backend} failed: {e}")
                continue
        
        print("❌ Could not initialize camera")
        return False
    
    def capture_reference_images(self):
        """Interactive mode to capture reference images of known faces"""
        print("\n📸 Reference Image Capture Mode")
        print("=" * 40)
        print("Instructions:")
        print("- Position your face clearly in the camera view")
        print("- Press 'c' to capture a reference image")
        print("- Press 'q' to quit and proceed to recognition test")
        print("- Press 'r' to reset and clear all captured images")
        print()
        
        if not self.cap:
            print("❌ Camera not initialized")
            return False
        
        captured_images = []
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("❌ Failed to read from camera")
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Add instructions overlay
            cv2.putText(frame, "Reference Capture Mode", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, f"Captured: {len(captured_images)} images", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, "Press 'c' to capture, 'q' to continue", (10, 90), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            cv2.imshow('Webcam Face Recognition Test - Reference Capture', frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('c'):
                # Capture reference image
                timestamp = int(time.time())
                image_path = self.temp_images_dir / f"reference_{timestamp}.jpg"
                cv2.imwrite(str(image_path), frame)
                captured_images.append(str(image_path))
                
                print(f"📸 Captured reference image {len(captured_images)}: {image_path.name}")
                
                # Add to face recognition system
                success = face_engine.add_known_face_from_image(
                    str(image_path), 
                    f"TestUser_{len(captured_images)}", 
                    f"Reference image captured at {time.strftime('%Y-%m-%d %H:%M:%S')}"
                )
                
                if success:
                    print(f"✅ Added to recognition system as TestUser_{len(captured_images)}")
                    self.known_faces_added += 1
                else:
                    print("❌ Failed to add to recognition system (no face detected?)")
                
                # Brief pause for visual feedback
                time.sleep(0.5)
            
            elif key == ord('r'):
                # Reset captured images
                print("🗑️  Clearing captured images...")
                for img_path in captured_images:
                    try:
                        os.remove(img_path)
                    except:
                        pass
                captured_images.clear()
                self.known_faces_added = 0
                
                # Reload face engine to clear known faces
                face_engine.load_known_faces()
                print("✅ Images cleared and system reset")
            
            elif key == ord('q'):
                break
        
        cv2.destroyAllWindows()
        
        if len(captured_images) == 0:
            print("⚠️  No reference images captured")
            return False
        
        print(f"✅ Captured {len(captured_images)} reference images")
        return True
    
    def run_recognition_test(self):
        """Real-time face recognition test"""
        print("\n🔍 Real-time Face Recognition Test")
        print("=" * 40)
        print("Instructions:")
        print("- Your face should be recognized if you captured reference images")
        print("- Recognition results will be displayed on screen")
        print("- Press 's' to save a test image")
        print("- Press 'q' to quit")
        print()
        
        if not self.cap:
            print("❌ Camera not initialized")
            return
        
        frame_count = 0
        process_every_n_frames = 5  # Process every 5th frame for better performance
        last_recognition_result = None
        
        while True:
            ret, frame = self.cap.read()
            if not ret:
                print("❌ Failed to read from camera")
                break
            
            # Flip frame horizontally for mirror effect
            frame = cv2.flip(frame, 1)
            frame_count += 1
            
            # Process face recognition every N frames
            if frame_count % process_every_n_frames == 0:
                # Save current frame for processing
                temp_image_path = self.temp_images_dir / "current_frame.jpg"
                cv2.imwrite(str(temp_image_path), frame)
                
                # Process with face recognition
                start_time = time.time()
                result = face_engine.process_image(str(temp_image_path), save_annotated=False)
                processing_time = int((time.time() - start_time) * 1000)
                
                last_recognition_result = result
                last_recognition_result['processing_time'] = processing_time
            
            # Draw recognition results on frame
            if last_recognition_result and last_recognition_result.get('success'):
                self.draw_recognition_results(frame, last_recognition_result)
            
            # Add status overlay
            cv2.putText(frame, "Real-time Recognition", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, f"Known faces in system: {self.known_faces_added}", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
            
            if last_recognition_result:
                cv2.putText(frame, f"Processing time: {last_recognition_result.get('processing_time', 0)}ms", 
                           (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            cv2.imshow('Webcam Face Recognition Test - Recognition', frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('s'):
                # Save test image
                timestamp = int(time.time())
                save_path = self.temp_images_dir / f"test_capture_{timestamp}.jpg"
                cv2.imwrite(str(save_path), frame)
                print(f"💾 Saved test image: {save_path.name}")
                
                # Process and display detailed results
                if last_recognition_result:
                    self.print_recognition_details(last_recognition_result)
            
            elif key == ord('q'):
                break
        
        cv2.destroyAllWindows()
    
    def draw_recognition_results(self, frame, result):
        """Draw recognition results on the frame"""
        if not result.get('success'):
            return
        
        faces_detected = result.get('faces_detected', 0)
        recognized_faces = result.get('recognized_faces', [])
        
        # Note: We don't have bounding box info from our simplified processing
        # So we'll just display text results
        y_offset = 120
        
        for i, face_info in enumerate(recognized_faces):
            name = face_info.get('name', 'Unknown')
            confidence = face_info.get('confidence', 0.0)
            
            color = (0, 255, 0) if name != 'Unknown' else (0, 0, 255)
            text = f"{name} ({confidence:.2f})"
            
            cv2.putText(frame, text, (10, y_offset + i * 25), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        if faces_detected > len(recognized_faces):
            unknown_count = faces_detected - len(recognized_faces)
            cv2.putText(frame, f"Unknown faces: {unknown_count}", 
                       (10, y_offset + len(recognized_faces) * 25), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    
    def print_recognition_details(self, result):
        """Print detailed recognition results"""
        print("\n" + "=" * 50)
        print("📊 Recognition Results:")
        print(f"✅ Success: {result.get('success', False)}")
        print(f"👥 Faces detected: {result.get('faces_detected', 0)}")
        print(f"⏱️  Processing time: {result.get('processing_time', 0)}ms")
        
        recognized_faces = result.get('recognized_faces', [])
        unknown_faces = result.get('unknown_faces', 0)
        
        if recognized_faces:
            print("🎯 Recognized faces:")
            for face in recognized_faces:
                print(f"   - {face.get('name', 'Unknown')}: {face.get('confidence', 0):.3f} confidence")
        
        if unknown_faces > 0:
            print(f"❓ Unknown faces: {unknown_faces}")
        
        if not recognized_faces and unknown_faces == 0 and result.get('faces_detected', 0) == 0:
            print("😐 No faces detected in image")
        
        print("=" * 50)
    
    def cleanup(self):
        """Clean up resources"""
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        
        # Clean up temporary images
        try:
            import shutil
            if self.temp_images_dir.exists():
                shutil.rmtree(self.temp_images_dir)
        except Exception as e:
            print(f"⚠️  Could not clean up temporary files: {e}")

def main():
    parser = argparse.ArgumentParser(description='Test facial recognition using webcam')
    parser.add_argument('--camera', type=int, default=0, help='Camera device ID (default: 0)')
    parser.add_argument('--skip-capture', action='store_true', help='Skip reference image capture')
    args = parser.parse_args()
    
    # Check if we have existing known faces
    known_faces = face_engine.get_known_faces_summary()
    if known_faces:
        print(f"📋 Found {len(known_faces)} existing known faces in system:")
        for face in known_faces:
            print(f"   - {face['name']}")
        print()
    
    test = WebcamFaceRecognitionTest()
    
    try:
        # Initialize camera
        if not test.initialize_camera(args.camera):
            print("❌ Could not initialize camera. Check if:")
            print("   - Camera is connected and working")
            print("   - No other applications are using the camera")
            print("   - Try different camera ID: --camera 1")
            return
        
        # Capture reference images (unless skipped)
        if not args.skip_capture:
            if not test.capture_reference_images():
                print("⚠️  No reference images captured. Recognition may not work well.")
                proceed = input("Continue with recognition test anyway? (y/N): ").lower().strip()
                if proceed != 'y':
                    return
        
        # Run recognition test
        test.run_recognition_test()
        
        print("\n🎉 Webcam test completed!")
        print("If recognition worked well, your system is ready for ESP32-CAM integration.")
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Test interrupted by user")
    except Exception as e:
        print(f"\n❌ Error during test: {e}")
    finally:
        test.cleanup()

if __name__ == '__main__':
    main()
