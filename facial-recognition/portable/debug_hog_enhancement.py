#!/usr/bin/env python3
"""
Test enhanced preprocessing to help HOG detect faces
"""

import face_recognition
import cv2
import numpy as np
from PIL import Image, ImageEnhance
import sys
from pathlib import Path

def test_enhanced_hog(image_path):
    """Test HOG with various preprocessing enhancements"""
    print(f"Testing enhanced HOG on: {image_path}")
    
    try:
        # Load image
        image = face_recognition.load_image_file(image_path)
        print(f"Original image shape: {image.shape}, mean brightness: {np.mean(image):.2f}")
        
        # Convert to PIL for enhancement
        pil_image = Image.fromarray(image)
        
        # Test different enhancement combinations
        enhancements = [
            ("Original", 1.0, 1.0),
            ("Bright+", 1.5, 1.0),
            ("Bright++", 2.0, 1.0),
            ("Contrast+", 1.0, 1.5),
            ("Contrast++", 1.0, 2.0),
            ("Balanced", 1.4, 1.3),
            ("Aggressive", 1.8, 1.6),
        ]
        
        best_result = 0
        best_enhancement = None
        
        for name, brightness, contrast in enhancements:
            # Apply enhancements
            enhanced = pil_image
            if brightness != 1.0:
                enhancer = ImageEnhance.Brightness(enhanced)
                enhanced = enhancer.enhance(brightness)
            if contrast != 1.0:
                enhancer = ImageEnhance.Contrast(enhanced)
                enhanced = enhancer.enhance(contrast)
            
            # Convert back to numpy
            enhanced_array = np.array(enhanced)
            
            # Test face detection
            faces = face_recognition.face_locations(enhanced_array, model='hog')
            print(f"{name:12} (B:{brightness}, C:{contrast}): {len(faces)} faces, brightness: {np.mean(enhanced_array):.2f}")
            
            if len(faces) > best_result:
                best_result = len(faces)
                best_enhancement = (name, brightness, contrast)
                # Save the best result
                cv2.imwrite(f"debug_best_{name.lower().replace('+', 'plus')}.jpg", 
                           cv2.cvtColor(enhanced_array, cv2.COLOR_RGB2BGR))
        
        # Test histogram equalization
        print("\n=== Testing histogram equalization ===")
        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        equalized = cv2.equalizeHist(gray)
        equalized_rgb = cv2.cvtColor(equalized, cv2.COLOR_GRAY2RGB)
        
        faces_eq = face_recognition.face_locations(equalized_rgb, model='hog')
        print(f"Histogram equalized: {len(faces_eq)} faces")
        cv2.imwrite("debug_histogram_eq.jpg", cv2.cvtColor(equalized_rgb, cv2.COLOR_RGB2BGR))
        
        if len(faces_eq) > best_result:
            best_result = len(faces_eq)
            best_enhancement = ("Histogram EQ", None, None)
        
        # Test CLAHE (Contrast Limited Adaptive Histogram Equalization)
        print("\n=== Testing CLAHE ===")
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        clahe_gray = clahe.apply(gray)
        clahe_rgb = cv2.cvtColor(clahe_gray, cv2.COLOR_GRAY2RGB)
        
        faces_clahe = face_recognition.face_locations(clahe_rgb, model='hog')
        print(f"CLAHE enhanced: {len(faces_clahe)} faces")
        cv2.imwrite("debug_clahe.jpg", cv2.cvtColor(clahe_rgb, cv2.COLOR_RGB2BGR))
        
        if len(faces_clahe) > best_result:
            best_result = len(faces_clahe)
            best_enhancement = ("CLAHE", None, None)
        
        print(f"\\n=== Best Result ===")
        if best_enhancement:
            print(f"Best method: {best_enhancement[0]} with {best_result} faces detected")
        else:
            print("No faces detected with any method")
            
        return best_result, best_enhancement
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return 0, None

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python debug_hog_enhancement.py <image_path>")
        sys.exit(1)
    
    image_path = sys.argv[1]
    faces_found, best_method = test_enhanced_hog(image_path)
    print(f"\\nResult: {faces_found} faces found using {best_method}")
