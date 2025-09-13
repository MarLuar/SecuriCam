#!/usr/bin/env python3
"""
Debug script to test Mar recognition with different tolerance levels
"""

import sys
from facial_recognition import face_engine
from database import db
import face_recognition
import numpy as np

def debug_recognition(image_path, tolerance_levels=[0.6, 0.7, 0.8]):
    """Test recognition with different tolerance levels"""
    
    print(f"🔍 Debug testing: {image_path}")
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
    
    # Load the test image
    try:
        image = face_recognition.load_image_file(image_path)
        face_locations = face_recognition.face_locations(image, model='hog')
        
        if len(face_locations) == 0:
            print("❌ No faces detected in test image")
            return
        
        print(f"✅ {len(face_locations)} face(s) detected")
        
        # Get face encoding for the first face
        face_encodings = face_recognition.face_encodings(image, face_locations)
        if len(face_encodings) == 0:
            print("❌ Could not encode faces")
            return
        
        test_face_encoding = face_encodings[0]
        mar_face_encoding = np.array(mar_face['encoding'])
        
        print("\n🎯 Testing different tolerance levels:")
        
        for tolerance in tolerance_levels:
            # Test with this tolerance
            matches = face_recognition.compare_faces([mar_face_encoding], test_face_encoding, tolerance=tolerance)
            distance = face_recognition.face_distance([mar_face_encoding], test_face_encoding)[0]
            confidence = 1.0 - distance
            
            match_result = "✅ MATCH" if matches[0] else "❌ NO MATCH"
            print(f"   Tolerance {tolerance}: {match_result} (distance: {distance:.3f}, confidence: {confidence:.3f})")
        
        print(f"\n📊 Raw distance: {distance:.3f}")
        print(f"📊 Confidence: {confidence:.3f} ({confidence*100:.1f}%)")
        print(f"📊 Current system tolerance: 0.6")
        
    except Exception as e:
        print(f"❌ Error during debug: {e}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 debug_mar_recognition.py <image_path>")
        sys.exit(1)
    
    debug_recognition(sys.argv[1])
