#!/usr/bin/env python3
"""
Enhanced debug script to compare image processing methods
"""

import sys
import face_recognition
import cv2
import numpy as np
from pathlib import Path
from facial_recognition import face_engine
from database import db

def detailed_debug(image_path):
    """Detailed debugging of image processing"""
    
    print(f"🔍 Detailed debug for: {Path(image_path).name}")
    print("=" * 60)
    
    # Method 1: Direct face_recognition library
    print("\n1️⃣ Testing with direct face_recognition library:")
    try:
        image1 = face_recognition.load_image_file(image_path)
        print(f"   Image loaded: {image1.shape}")
        
        face_locations1 = face_recognition.face_locations(image1, model='hog')
        print(f"   HOG faces detected: {len(face_locations1)}")
        
        if len(face_locations1) == 0:
            face_locations1 = face_recognition.face_locations(image1, model='cnn')
            print(f"   CNN faces detected: {len(face_locations1)}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        face_locations1 = []
    
    # Method 2: Through face_engine preprocessing
    print("\n2️⃣ Testing with face_engine preprocessing:")
    try:
        processed_image = face_engine._load_and_preprocess_image(image_path)
        if processed_image is not None:
            print(f"   Preprocessed image: {processed_image.shape}")
            
            face_locations2 = face_recognition.face_locations(processed_image, model='hog')
            print(f"   HOG faces detected: {len(face_locations2)}")
            
            if len(face_locations2) == 0:
                face_locations2 = face_recognition.face_locations(processed_image, model='cnn')
                print(f"   CNN faces detected: {len(face_locations2)}")
        else:
            print("   ❌ Preprocessing failed")
            face_locations2 = []
    except Exception as e:
        print(f"   ❌ Error: {e}")
        face_locations2 = []
    
    # Method 3: OpenCV backup
    print("\n3️⃣ Testing with OpenCV backup method:")
    try:
        image3 = cv2.imread(image_path)
        if image3 is not None:
            print(f"   OpenCV image loaded: {image3.shape}")
            
            gray = cv2.cvtColor(image3, cv2.COLOR_BGR2GRAY)
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            faces3 = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
            print(f"   OpenCV faces detected: {len(faces3)}")
        else:
            print("   ❌ OpenCV image load failed")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Method 4: Full face_engine process
    print("\n4️⃣ Testing with full face_engine.process_image:")
    try:
        result = face_engine.process_image(image_path)
        print(f"   Success: {result.get('success', False)}")
        print(f"   Faces detected: {result.get('faces_detected', 0)}")
        print(f"   Processing time: {result.get('processing_time_ms', 0)}ms")
        
        if result.get('recognized_faces'):
            for face in result['recognized_faces']:
                print(f"   ✅ Recognized: {face['name']} (confidence: {face['confidence']:.3f})")
        
        if result.get('unknown_faces', 0) > 0:
            print(f"   ❓ Unknown faces: {result['unknown_faces']}")
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Check Mar's encoding in database
    print("\n5️⃣ Checking Mar's database encoding:")
    try:
        faces = db.get_known_faces()
        for face in faces:
            if face['name'].lower() == 'mar':
                encoding = np.array(face['encoding'])
                print(f"   Encoding shape: {encoding.shape}")
                print(f"   Encoding type: {type(encoding)}")
                print(f"   Encoding sample: {encoding[:5]}...")
                break
    except Exception as e:
        print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 detailed_debug.py <image_path>")
        sys.exit(1)
    
    detailed_debug(sys.argv[1])
