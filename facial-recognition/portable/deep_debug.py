#!/usr/bin/env python3
"""
Deep debug script to trace the exact recognition process
"""

import sys
import face_recognition
import numpy as np
from facial_recognition import face_engine
from database import db

def deep_debug(image_path):
    """Deep debug of the recognition process"""
    
    print(f"🔬 Deep debugging: {image_path}")
    print("=" * 60)
    
    # Step 1: Load and preprocess image (same as face_engine)
    print("1️⃣ Loading and preprocessing image...")
    processed_image = face_engine._load_and_preprocess_image(image_path)
    if processed_image is None:
        print("❌ Failed to preprocess image")
        return
    
    print(f"   ✅ Preprocessed image shape: {processed_image.shape}")
    
    # Step 2: Find face locations (same as face_engine)
    print("\\n2️⃣ Finding face locations...")
    face_locations = face_engine._find_face_locations(processed_image)
    print(f"   ✅ Face locations found: {len(face_locations)}")
    
    if len(face_locations) == 0:
        print("❌ No faces detected")
        return
    
    print(f"   Face location: {face_locations[0]}")
    
    # Step 3: Get face encodings
    print("\\n3️⃣ Getting face encodings...")
    face_encodings = face_recognition.face_encodings(
        processed_image, 
        face_locations, 
        model='small'  # Using same model as config
    )
    
    if len(face_encodings) == 0:
        print("❌ Could not generate face encodings")
        return
    
    print(f"   ✅ Face encoding generated: {face_encodings[0].shape}")
    
    # Step 4: Get known faces from face_engine (exactly as it does)
    print("\\n4️⃣ Checking face_engine known faces...")
    with face_engine.face_lock:
        known_encodings = face_engine.known_face_encodings
        known_names = face_engine.known_face_names
        known_ids = face_engine.known_face_ids
    
    print(f"   Known faces loaded: {len(known_encodings)}")
    print(f"   Known names: {known_names}")
    print(f"   Known IDs: {known_ids}")
    
    if len(known_encodings) == 0:
        print("❌ No known faces in face_engine!")
        return
    
    # Step 5: Manual comparison (exactly as face_engine does)
    print("\\n5️⃣ Manual face comparison...")
    test_encoding = face_encodings[0]
    
    matches = face_recognition.compare_faces(
        known_encodings, 
        test_encoding, 
        tolerance=0.6
    )
    
    distances = face_recognition.face_distance(
        known_encodings, 
        test_encoding
    )
    
    print(f"   Matches: {matches}")
    print(f"   Distances: {[f'{d:.4f}' for d in distances]}")
    print(f"   Names: {known_names}")
    
    # Step 6: Find best match (as face_engine does)
    print("\\n6️⃣ Finding best match...")
    if any(matches):
        best_match_index = np.argmin(distances)
        print(f"   Best match index: {best_match_index}")
        print(f"   Best match name: {known_names[best_match_index]}")
        print(f"   Best match distance: {distances[best_match_index]:.4f}")
        print(f"   Best match confidence: {1.0 - distances[best_match_index]:.4f}")
        print(f"   Is match valid: {matches[best_match_index]}")
        
        if matches[best_match_index]:
            print(f"   ✅ SHOULD BE RECOGNIZED AS: {known_names[best_match_index]}")
        else:
            print(f"   ❌ Best match failed tolerance check")
    else:
        print("   ❌ No matches found")
    
    # Step 7: Test what _recognize_single_face returns
    print("\\n7️⃣ Testing _recognize_single_face directly...")
    try:
        recognition_result = face_engine._recognize_single_face(
            test_encoding, 
            face_locations[0], 
            0
        )
        print(f"   Result: {recognition_result}")
    except Exception as e:
        print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 deep_debug.py <image_path>")
        sys.exit(1)
    
    deep_debug(sys.argv[1])
