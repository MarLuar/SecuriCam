#!/usr/bin/env python3
"""
Test face matching specifically against Mar
"""

import sys
import face_recognition
import numpy as np
from database import db

def test_mar_match(image_path):
    """Test if the face in image matches Mar specifically"""
    
    print(f"🎯 Testing Mar recognition for: {image_path}")
    print("=" * 50)
    
    # Get Mar's face encoding from database
    faces = db.get_known_faces()
    mar_face = None
    for face in faces:
        if face['name'].lower() == 'mar':
            mar_face = face
            break
    
    if not mar_face:
        print("❌ Mar not found in database")
        return
    
    print(f"✅ Mar found in database (ID: {mar_face['id']})")
    
    try:
        # Load test image and get face encoding
        image = face_recognition.load_image_file(image_path)
        print(f"📷 Image loaded: {image.shape}")
        
        # Use CNN for more accurate face detection
        face_locations = face_recognition.face_locations(image, model='cnn')
        print(f"👤 Faces detected: {len(face_locations)}")
        
        if len(face_locations) == 0:
            print("❌ No faces detected in image")
            return
        
        # Get face encoding for first face
        face_encodings = face_recognition.face_encodings(image, face_locations)
        if len(face_encodings) == 0:
            print("❌ Could not generate face encoding")
            return
        
        test_encoding = face_encodings[0]
        mar_encoding = np.array(mar_face['encoding'])
        
        print(f"🧮 Test encoding shape: {test_encoding.shape}")
        print(f"🧮 Mar encoding shape: {mar_encoding.shape}")
        
        # Test with multiple tolerance levels
        tolerance_levels = [0.4, 0.5, 0.6, 0.7, 0.8]
        
        print(f"\\n🎯 Testing recognition with different tolerance levels:")
        print("=" * 60)
        
        distance = face_recognition.face_distance([mar_encoding], test_encoding)[0]
        confidence = 1.0 - distance
        
        print(f"📊 Raw similarity distance: {distance:.4f}")
        print(f"📊 Confidence score: {confidence:.4f} ({confidence*100:.1f}%)")
        print()
        
        for tolerance in tolerance_levels:
            matches = face_recognition.compare_faces([mar_encoding], test_encoding, tolerance=tolerance)
            match_result = "✅ MATCH" if matches[0] else "❌ NO MATCH"
            print(f"   Tolerance {tolerance}: {match_result}")
        
        print(f"\\n💡 Current system tolerance: 0.6")
        if distance <= 0.6:
            print("✅ Should be recognized with current settings")
        else:
            print("❌ Not recognized with current settings")
            print(f"💡 Would need tolerance ≥ {distance:.2f} to match")
            
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 test_mar_match.py <image_path>")
        sys.exit(1)
    
    test_mar_match(sys.argv[1])
