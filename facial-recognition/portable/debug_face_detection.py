#!/usr/bin/env python3
"""
Debug script to test face detection on a specific image
"""

import face_recognition
import cv2
import numpy as np
from PIL import Image, ImageEnhance
import sys
from pathlib import Path

def test_face_detection(image_path):
    """Test different face detection methods on an image"""
    print(f"Testing face detection on: {image_path}")
    
    try:
        # Load image
        image = face_recognition.load_image_file(image_path)
        print(f"Image loaded successfully. Shape: {image.shape}")
        
        # Save original for debugging
        cv2.imwrite("debug_original.jpg", cv2.cvtColor(image, cv2.COLOR_RGB2BGR))
        
        # Test 1: HOG model (current setting)
        print("\n=== Testing HOG model ===")
        hog_faces = face_recognition.face_locations(image, model='hog')
        print(f"HOG faces found: {len(hog_faces)}")
        
        # Test 2: CNN model 
        print("\n=== Testing CNN model ===")
        try:
            cnn_faces = face_recognition.face_locations(image, model='cnn')
            print(f"CNN faces found: {len(cnn_faces)}")
        except Exception as e:
            print(f"CNN failed: {e}")
            cnn_faces = []
        
        # Test 3: Different upsampling
        print("\n=== Testing different upsampling values ===")
        for upsample in [0, 1, 2]:
            try:
                faces = face_recognition.face_locations(image, model='hog', number_of_times_to_upsample=upsample)
                print(f"Upsample {upsample}: {len(faces)} faces")
            except Exception as e:
                print(f"Upsample {upsample} failed: {e}")
        
        # Test 4: OpenCV face detection
        print("\n=== Testing OpenCV face detection ===")
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        # Try different scale factors
        for scale in [1.05, 1.1, 1.3]:
            faces = face_cascade.detectMultiScale(gray, scaleFactor=scale, minNeighbors=3, minSize=(20, 20))
            print(f"OpenCV scale {scale}: {len(faces)} faces")
            if len(faces) > 0:
                print(f"  Face locations: {faces}")
        
        # Test 5: Image preprocessing variations
        print("\n=== Testing with image preprocessing ===")
        
        # Convert to PIL
        pil_image = Image.fromarray(image)
        
        # Resize
        if pil_image.width > 640:
            aspect_ratio = pil_image.height / pil_image.width
            new_height = int(640 * aspect_ratio)
            pil_image_resized = pil_image.resize((640, new_height), Image.Resampling.LANCZOS)
        else:
            pil_image_resized = pil_image
        
        # Test resized image
        resized_array = np.array(pil_image_resized)
        cv2.imwrite("debug_resized.jpg", cv2.cvtColor(resized_array, cv2.COLOR_RGB2BGR))
        
        faces_resized = face_recognition.face_locations(resized_array, model='hog')
        print(f"Resized image faces: {len(faces_resized)}")
        
        # Test with contrast enhancement
        enhancer = ImageEnhance.Contrast(pil_image_resized)
        contrast_image = enhancer.enhance(1.5)
        contrast_array = np.array(contrast_image)
        cv2.imwrite("debug_contrast.jpg", cv2.cvtColor(contrast_array, cv2.COLOR_RGB2BGR))
        
        faces_contrast = face_recognition.face_locations(contrast_array, model='hog')
        print(f"Contrast enhanced faces: {len(faces_contrast)}")
        
        # Test with brightness enhancement
        enhancer = ImageEnhance.Brightness(pil_image_resized)
        bright_image = enhancer.enhance(1.3)
        bright_array = np.array(bright_image)
        cv2.imwrite("debug_brightness.jpg", cv2.cvtColor(bright_array, cv2.COLOR_RGB2BGR))
        
        faces_bright = face_recognition.face_locations(bright_array, model='hog')
        print(f"Brightness enhanced faces: {len(faces_bright)}")
        
        # Test with both enhancements
        enhancer = ImageEnhance.Contrast(bright_image)
        enhanced_image = enhancer.enhance(1.2)
        enhanced_array = np.array(enhanced_image)
        cv2.imwrite("debug_enhanced.jpg", cv2.cvtColor(enhanced_array, cv2.COLOR_RGB2BGR))
        
        faces_enhanced = face_recognition.face_locations(enhanced_array, model='hog')
        print(f"Fully enhanced faces: {len(faces_enhanced)}")
        
        # Image statistics
        print(f"\n=== Image Statistics ===")
        print(f"Original size: {image.shape}")
        print(f"Resized size: {resized_array.shape}")
        print(f"Mean brightness: {np.mean(image):.2f}")
        print(f"Image dtype: {image.dtype}")
        print(f"Min/Max values: {np.min(image)} / {np.max(image)}")
        
        return max(len(hog_faces), len(cnn_faces))
        
    except Exception as e:
        print(f"Error processing image: {e}")
        import traceback
        traceback.print_exc()
        return 0

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python debug_face_detection.py <image_path>")
        sys.exit(1)
    
    image_path = sys.argv[1]
    if not Path(image_path).exists():
        print(f"Image not found: {image_path}")
        sys.exit(1)
    
    faces_found = test_face_detection(image_path)
    print(f"\n=== Summary ===")
    print(f"Total faces found with best method: {faces_found}")
