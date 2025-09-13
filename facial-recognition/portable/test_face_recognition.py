#!/usr/bin/env python3
"""
Command-Line Face Recognition Test Tool
Test face recognition without needing a web browser
"""

import cv2
import os
import sys
from pathlib import Path
from facial_recognition import face_engine
from database import db
import time

def capture_photo():
    """Capture a photo using webcam"""
    print("📷 Opening webcam to capture your photo...")
    
    # Try to open webcam
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("❌ Cannot access webcam")
        return None
    
    print("📸 Webcam opened successfully!")
    print("🎯 Position yourself in front of the camera")
    print("⏰ Taking photo in 3 seconds...")
    
    # Give time to position
    for i in range(3, 0, -1):
        print(f"   {i}...")
        time.sleep(1)
    
    # Capture frame
    ret, frame = cap.read()
    cap.release()
    
    if not ret:
        print("❌ Failed to capture image")
        return None
    
    # Save the captured image
    timestamp = int(time.time())
    filename = f"test_photo_{timestamp}.jpg"
    filepath = os.path.join("uploads", filename)
    
    cv2.imwrite(filepath, frame)
    print(f"✅ Photo saved as: {filename}")
    
    return filepath

def test_recognition(image_path):
    """Test face recognition on an image"""
    if not os.path.exists(image_path):
        print(f"❌ Image not found: {image_path}")
        return
    
    print(f"🔍 Testing face recognition on: {os.path.basename(image_path)}")
    print("⏳ Processing...")
    
    try:
        result = face_engine.process_image(image_path)
        
        print("✅ Processing complete!")
        print("=" * 50)
        print(f"📊 RECOGNITION RESULTS:")
        print(f"   Faces detected: {result.get('faces_detected', 0)}")
        print(f"   Processing time: {result.get('processing_time_ms', 0)}ms")
        
        recognized_faces = result.get('recognized_faces', [])
        unknown_faces = result.get('unknown_faces', 0)
        
        if recognized_faces:
            print(f"✅ RECOGNIZED FACES ({len(recognized_faces)}):")
            for i, face in enumerate(recognized_faces, 1):
                confidence = face.get('confidence', 0) * 100
                print(f"   {i}. Name: {face.get('name')}")
                print(f"      Confidence: {confidence:.1f}%")
                print(f"      Match: {'✅ HIGH' if confidence > 80 else '⚠️ MEDIUM' if confidence > 60 else '❌ LOW'}")
        
        if unknown_faces > 0:
            print(f"❓ UNKNOWN FACES: {unknown_faces}")
            print("   These faces are not in the database")
        
        if result.get('faces_detected', 0) == 0:
            print("👤 NO FACES DETECTED")
            print("   Try taking a clearer photo with better lighting")
        
        print("=" * 50)
        
    except Exception as e:
        print(f"❌ Error during recognition: {e}")

def list_known_faces():
    """List all known faces in database"""
    faces = db.get_known_faces()
    print(f"🗄️  KNOWN FACES DATABASE ({len(faces)} faces):")
    
    if not faces:
        print("   No known faces in database")
        return
    
    for face in faces:
        print(f"   • ID {face['id']}: {face['name']}")
        if face.get('description'):
            print(f"     Description: {face['description']}")
        print(f"     Added: {face.get('created_at', 'Unknown')}")

def list_test_images():
    """List available test images"""
    uploads_dir = Path("uploads")
    image_files = []
    
    for ext in ['.jpg', '.jpeg', '.png', '.gif']:
        image_files.extend(uploads_dir.glob(f"*{ext}"))
        image_files.extend(uploads_dir.glob(f"*{ext.upper()}"))
    
    print(f"📁 AVAILABLE TEST IMAGES ({len(image_files)}):")
    
    if not image_files:
        print("   No images found in uploads folder")
        return []
    
    for i, img in enumerate(image_files, 1):
        size_mb = img.stat().st_size / (1024 * 1024)
        print(f"   {i}. {img.name} ({size_mb:.1f}MB)")
    
    return image_files

def main():
    """Main interactive menu"""
    print("🎯 COMMAND-LINE FACE RECOGNITION TESTER")
    print("=" * 45)
    
    while True:
        print("\n🎮 What would you like to do?")
        print("1. 📷 Capture photo with webcam")
        print("2. 🔍 Test recognition on existing image")
        print("3. 📁 List available test images")
        print("4. 🗄️  Show known faces database")
        print("5. 🚪 Exit")
        
        choice = input("\nEnter choice (1-5): ").strip()
        
        if choice == '1':
            photo_path = capture_photo()
            if photo_path:
                test_recognition(photo_path)
        
        elif choice == '2':
            images = list_test_images()
            if images:
                try:
                    img_num = int(input(f"\nSelect image (1-{len(images)}): "))
                    if 1 <= img_num <= len(images):
                        test_recognition(str(images[img_num - 1]))
                    else:
                        print("❌ Invalid selection")
                except ValueError:
                    print("❌ Please enter a number")
            
        elif choice == '3':
            list_test_images()
        
        elif choice == '4':
            list_known_faces()
        
        elif choice == '5':
            print("👋 Goodbye!")
            break
        
        else:
            print("❌ Invalid choice")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🛑 Test interrupted")
    except Exception as e:
        print(f"\n❌ Error: {e}")
