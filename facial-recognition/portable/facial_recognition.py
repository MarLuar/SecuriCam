"""
Facial Recognition Module for ESP32-CAM System
Handles face detection, encoding, and recognition using face_recognition library
"""

import cv2
import face_recognition
import numpy as np
from pathlib import Path
import logging
from typing import List, Dict, Tuple, Optional
import time
from PIL import Image, ImageEnhance
import concurrent.futures
import threading

from config import (
    FACE_DETECTION_MODEL, FACE_RECOGNITION_TOLERANCE, MAX_FACES_PER_IMAGE,
    FACE_ENCODING_MODEL, RESIZE_IMAGE_WIDTH, ENHANCE_CONTRAST, ENHANCE_BRIGHTNESS,
    BRIGHTNESS_FACTOR, CONTRAST_FACTOR, KNOWN_FACES_FOLDER, DEBUG_IMAGE_FOLDER,
    SAVE_DEBUG_IMAGES, MAX_CONCURRENT_RECOGNITIONS, USE_PARALLEL_PROCESSING,
    OPTIMIZE_FOR_SPEED, ENABLE_TELEGRAM_NOTIFICATIONS
)
from database import db

class FaceRecognitionEngine:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.known_faces = []
        self.known_face_encodings = []
        self.known_face_ids = []
        self.known_face_names = []
        self.face_lock = threading.RLock()
        self.recognition_semaphore = threading.Semaphore(MAX_CONCURRENT_RECOGNITIONS)
        
        # Load known faces from database
        self.load_known_faces()
        
        # Initialize OpenCV face detector (backup method)
        self.cv_face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        self.logger.info(f"Face Recognition Engine initialized with {len(self.known_faces)} known faces")
    
    def load_known_faces(self):
        """Load known faces from database"""
        try:
            with self.face_lock:
                faces = db.get_known_faces(active_only=True)
                
                self.known_faces = []
                self.known_face_encodings = []
                self.known_face_ids = []
                self.known_face_names = []
                
                for face in faces:
                    self.known_faces.append(face)
                    self.known_face_encodings.append(face['encoding'])
                    self.known_face_ids.append(face['id'])
                    self.known_face_names.append(face['name'])
                
                self.logger.info(f"Loaded {len(self.known_faces)} known faces from database")
                
        except Exception as e:
            self.logger.error(f"Failed to load known faces: {e}")
    
    def add_known_face_from_image(self, image_path: str, name: str, description: str = None) -> bool:
        """Add a new known face from an image file"""
        try:
            # Load and preprocess image
            image = self._load_and_preprocess_image(image_path)
            if image is None:
                self.logger.error(f"Failed to load image: {image_path}")
                return False
            
            # Get face encodings
            face_encodings = face_recognition.face_encodings(image, model=FACE_ENCODING_MODEL)
            
            if len(face_encodings) == 0:
                self.logger.error(f"No faces found in image: {image_path}")
                return False
            
            if len(face_encodings) > 1:
                self.logger.warning(f"Multiple faces found in {image_path}, using the first one")
            
            # Use the first face encoding
            face_encoding = face_encodings[0]
            
            # Save to database
            face_id = db.add_known_face(name, face_encoding, image_path, description)
            
            # Reload known faces
            self.load_known_faces()
            
            self.logger.info(f"Successfully added known face: {name}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to add known face {name}: {e}")
            return False
    
    def remove_known_face(self, name: str = None, face_id: int = None) -> bool:
        """Remove a known face"""
        try:
            success = db.remove_known_face(face_id=face_id, name=name)
            if success:
                self.load_known_faces()
                self.logger.info(f"Successfully removed known face: {name or face_id}")
            return success
            
        except Exception as e:
            self.logger.error(f"Failed to remove known face: {e}")
            return False
    
    def process_image(self, image_path: str, save_annotated: bool = True) -> Dict:
        """Process an image for face recognition"""
        start_time = time.time()
        
        try:
            with self.recognition_semaphore:
                # Load and preprocess image
                image = self._load_and_preprocess_image(image_path)
                if image is None:
                    return self._create_error_result("Failed to load image")
                
                # Find face locations
                face_locations = self._find_face_locations(image)
                
                if len(face_locations) == 0:
                    processing_time = int((time.time() - start_time) * 1000)
                    return {
                        'success': True,
                        'faces_detected': 0,
                        'recognized_faces': [],
                        'unknown_faces': 0,
                        'confidence_scores': [],
                        'processing_time_ms': processing_time,
                        'image_path': image_path
                    }
                
                # Limit number of faces processed
                if len(face_locations) > MAX_FACES_PER_IMAGE:
                    face_locations = face_locations[:MAX_FACES_PER_IMAGE]
                    self.logger.warning(f"Too many faces detected, processing only first {MAX_FACES_PER_IMAGE}")
                
                # Get face encodings
                face_encodings = face_recognition.face_encodings(
                    image, 
                    face_locations, 
                    model=FACE_ENCODING_MODEL
                )
                
                # Recognize faces
                recognized_faces = []
                unknown_faces = 0
                confidence_scores = []
                
                if USE_PARALLEL_PROCESSING and len(face_encodings) > 1:
                    # Parallel processing for multiple faces
                    results = self._recognize_faces_parallel(face_encodings, face_locations)
                else:
                    # Sequential processing
                    results = self._recognize_faces_sequential(face_encodings, face_locations)
                
                for result in results:
                    if result['recognized']:
                        recognized_faces.append(result)
                        confidence_scores.append(result['confidence'])
                    else:
                        unknown_faces += 1
                        confidence_scores.append(0.0)
                
                processing_time = int((time.time() - start_time) * 1000)
                
                # Save annotated image if requested
                if save_annotated:
                    self._save_annotated_image(image, results, image_path)
                
                # Create result
                result = {
                    'success': True,
                    'faces_detected': len(face_locations),
                    'recognized_faces': recognized_faces,
                    'unknown_faces': unknown_faces,
                    'confidence_scores': confidence_scores,
                    'processing_time_ms': processing_time,
                    'image_path': image_path
                }
                
                # Save to database
                db.save_recognition_result(
                    image_path=image_path,
                    faces_detected=len(face_locations),
                    recognized_faces=recognized_faces,
                    unknown_faces=unknown_faces,
                    processing_time_ms=processing_time,
                    confidence_scores=confidence_scores
                )
                
                # Send Telegram notifications for recognized faces
                if ENABLE_TELEGRAM_NOTIFICATIONS and recognized_faces:
                    try:
                        from telegram_notifier import telegram_notifier
                        telegram_notifier.send_multiple_recognitions(recognized_faces)
                    except Exception as e:
                        self.logger.error(f"Failed to send Telegram notification: {e}")
                
                return result
                
        except Exception as e:
            processing_time = int((time.time() - start_time) * 1000)
            self.logger.error(f"Face recognition processing failed: {e}")
            return self._create_error_result(str(e), processing_time)
    
    def _load_and_preprocess_image(self, image_path: str) -> Optional[np.ndarray]:
        """Load and preprocess image for face recognition"""
        try:
            # Load image
            if isinstance(image_path, (str, Path)):
                image = face_recognition.load_image_file(image_path)
            else:
                # Assume it's already a numpy array
                image = image_path
            
            # Convert to PIL for preprocessing
            pil_image = Image.fromarray(image)
            
            # Resize if too large
            if pil_image.width > RESIZE_IMAGE_WIDTH:
                aspect_ratio = pil_image.height / pil_image.width
                new_height = int(RESIZE_IMAGE_WIDTH * aspect_ratio)
                pil_image = pil_image.resize((RESIZE_IMAGE_WIDTH, new_height), Image.Resampling.LANCZOS)
            
            # Enhance contrast
            if ENHANCE_CONTRAST:
                enhancer = ImageEnhance.Contrast(pil_image)
                pil_image = enhancer.enhance(CONTRAST_FACTOR)
            
            # Enhance brightness
            if ENHANCE_BRIGHTNESS:
                enhancer = ImageEnhance.Brightness(pil_image)
                pil_image = enhancer.enhance(BRIGHTNESS_FACTOR)
            
            # Convert back to numpy array
            return np.array(pil_image)
            
        except Exception as e:
            self.logger.error(f"Image preprocessing failed: {e}")
            return None
    
    def _find_face_locations(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Find face locations in image"""
        try:
            # First try HOG model (fast)
            face_locations = face_recognition.face_locations(
                image, 
                model='hog',
                number_of_times_to_upsample=1
            )
            
            # If no faces found with HOG, try CNN (slower but more accurate)
            if len(face_locations) == 0:
                self.logger.debug("No faces found with HOG, trying CNN model")
                try:
                    face_locations = face_recognition.face_locations(
                        image, 
                        model='cnn',
                        number_of_times_to_upsample=1
                    )
                    if len(face_locations) > 0:
                        self.logger.info(f"CNN fallback detected {len(face_locations)} faces")
                except Exception as cnn_error:
                    self.logger.warning(f"CNN fallback failed: {cnn_error}")
            
            # If still no faces, try OpenCV as final backup
            if len(face_locations) == 0:
                face_locations = self._find_faces_opencv_backup(image)
            
            return face_locations
            
        except Exception as e:
            self.logger.error(f"Face detection failed: {e}")
            return []
    
    def _find_faces_opencv_backup(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Backup face detection using OpenCV"""
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
            
            # Detect faces
            faces = self.cv_face_cascade.detectMultiScale(
                gray, 
                scaleFactor=1.1, 
                minNeighbors=5, 
                minSize=(30, 30)
            )
            
            # Convert to face_recognition format (top, right, bottom, left)
            face_locations = []
            for (x, y, w, h) in faces:
                face_locations.append((y, x + w, y + h, x))
            
            return face_locations
            
        except Exception as e:
            self.logger.error(f"OpenCV face detection failed: {e}")
            return []
    
    def _recognize_faces_sequential(self, face_encodings: List[np.ndarray], 
                                  face_locations: List[Tuple]) -> List[Dict]:
        """Recognize faces sequentially"""
        results = []
        
        for i, face_encoding in enumerate(face_encodings):
            result = self._recognize_single_face(face_encoding, face_locations[i], i)
            results.append(result)
        
        return results
    
    def _recognize_faces_parallel(self, face_encodings: List[np.ndarray], 
                                face_locations: List[Tuple]) -> List[Dict]:
        """Recognize faces in parallel"""
        results = [None] * len(face_encodings)
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_CONCURRENT_RECOGNITIONS) as executor:
            future_to_index = {
                executor.submit(self._recognize_single_face, encoding, location, i): i
                for i, (encoding, location) in enumerate(zip(face_encodings, face_locations))
            }
            
            for future in concurrent.futures.as_completed(future_to_index):
                index = future_to_index[future]
                try:
                    results[index] = future.result()
                except Exception as e:
                    self.logger.error(f"Parallel face recognition failed for face {index}: {e}")
                    results[index] = self._create_unknown_face_result(face_locations[index], index)
        
        return results
    
    def _recognize_single_face(self, face_encoding: np.ndarray, 
                             face_location: Tuple, face_index: int) -> Dict:
        """Recognize a single face"""
        try:
            with self.face_lock:
                if len(self.known_face_encodings) == 0:
                    return self._create_unknown_face_result(face_location, face_index)
                
                # Compare face encoding with known faces
                matches = face_recognition.compare_faces(
                    self.known_face_encodings, 
                    face_encoding, 
                    tolerance=FACE_RECOGNITION_TOLERANCE
                )
                
                # Calculate distances
                face_distances = face_recognition.face_distance(
                    self.known_face_encodings, 
                    face_encoding
                )
                
                if not any(matches):
                    return self._create_unknown_face_result(face_location, face_index)
                
                # Find best match
                best_match_index = np.argmin(face_distances)
                
                if matches[best_match_index]:
                    confidence = 1.0 - face_distances[best_match_index]
                    
                    return {
                        'recognized': True,
                        'known_face_id': self.known_face_ids[best_match_index],
                        'name': self.known_face_names[best_match_index],
                        'confidence': float(confidence),
                        'distance': float(face_distances[best_match_index]),
                        'bounding_box': {
                            'top': face_location[0],
                            'right': face_location[1],
                            'bottom': face_location[2],
                            'left': face_location[3]
                        },
                        'face_index': face_index
                    }
                
            return self._create_unknown_face_result(face_location, face_index)
            
        except Exception as e:
            self.logger.error(f"Single face recognition failed: {e}")
            return self._create_unknown_face_result(face_location, face_index)
    
    def _create_unknown_face_result(self, face_location: Tuple, face_index: int) -> Dict:
        """Create result for unknown face"""
        return {
            'recognized': False,
            'name': 'Unknown',
            'confidence': 0.0,
            'bounding_box': {
                'top': face_location[0],
                'right': face_location[1],
                'bottom': face_location[2],
                'left': face_location[3]
            },
            'face_index': face_index
        }
    
    def _create_error_result(self, error_message: str, processing_time: int = 0) -> Dict:
        """Create error result"""
        return {
            'success': False,
            'error': error_message,
            'faces_detected': 0,
            'recognized_faces': [],
            'unknown_faces': 0,
            'confidence_scores': [],
            'processing_time_ms': processing_time
        }
    
    def _save_annotated_image(self, image: np.ndarray, recognition_results: List[Dict], 
                            original_path: str):
        """Save image with face recognition annotations"""
        try:
            if not SAVE_DEBUG_IMAGES:
                return
            
            # Create annotated image
            annotated_image = image.copy()
            
            for result in recognition_results:
                bbox = result['bounding_box']
                top, right, bottom, left = bbox['top'], bbox['right'], bbox['bottom'], bbox['left']
                
                # Draw rectangle
                color = (0, 255, 0) if result['recognized'] else (255, 0, 0)  # Green for known, red for unknown
                cv2.rectangle(annotated_image, (left, top), (right, bottom), color, 2)
                
                # Add label
                label = result['name']
                if result['recognized']:
                    label += f" ({result['confidence']:.2f})"
                
                cv2.putText(annotated_image, label, (left, top - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.75, color, 2)
            
            # Save annotated image
            if DEBUG_IMAGE_FOLDER:
                output_path = DEBUG_IMAGE_FOLDER / f"annotated_{Path(original_path).name}"
                cv2.imwrite(str(output_path), cv2.cvtColor(annotated_image, cv2.COLOR_RGB2BGR))
            
        except Exception as e:
            self.logger.error(f"Failed to save annotated image: {e}")
    
    def get_known_faces_summary(self) -> List[Dict]:
        """Get summary of known faces"""
        with self.face_lock:
            return [
                {
                    'id': face['id'],
                    'name': face['name'],
                    'description': face['description'],
                    'image_path': face['image_path'],
                    'created_at': face['created_at']
                }
                for face in self.known_faces
            ]
    
    def reload_known_faces(self):
        """Reload known faces from database"""
        self.load_known_faces()

# Global face recognition engine instance
face_engine = FaceRecognitionEngine()
