#!/usr/bin/env python3
"""
Live Face Recognition GUI
Real-time face recognition with webcam display and overlays
"""

import cv2
import numpy as np
import face_recognition
from facial_recognition import face_engine
from database import db
import time
from datetime import datetime

class LiveFaceRecognition:
    def __init__(self):
        self.cap = None
        self.running = False
        self.last_recognition_time = {}
        self.recognition_cooldown = 2.0  # seconds
        
        # Colors for drawing
        self.colors = {
            'recognized': (0, 255, 0),    # Green
            'unknown': (0, 0, 255),       # Red  
            'processing': (255, 255, 0),  # Yellow
            'text': (255, 255, 255),      # White
            'background': (0, 0, 0)       # Black
        }
        
        print("🎥 Live Face Recognition initialized")
        print(f"📊 Known faces loaded: {len(face_engine.known_faces)}")
    
    def start_camera(self, camera_id=0):
        """Start the camera capture"""
        print(f"📷 Starting camera {camera_id}...")
        
        self.cap = cv2.VideoCapture(camera_id)
        
        if not self.cap.isOpened():
            print("❌ Error: Could not open camera")
            return False
        
        # Set camera properties
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        print("✅ Camera started successfully")
        return True
    
    def process_frame(self, frame):
        """Process a single frame for face recognition"""
        # Convert BGR to RGB for face_recognition library
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Find face locations and encodings
        face_locations = face_recognition.face_locations(rgb_frame, model='hog')
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
        
        results = []
        
        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            # Check against known faces
            matches = face_recognition.compare_faces(face_engine.known_face_encodings, face_encoding, tolerance=0.6)
            distances = face_recognition.face_distance(face_engine.known_face_encodings, face_encoding)
            
            name = "Unknown"
            confidence = 0.0
            
            if len(distances) > 0:
                best_match_index = np.argmin(distances)
                if matches[best_match_index]:
                    name = face_engine.known_face_names[best_match_index]
                    confidence = 1 - distances[best_match_index]
            
            results.append({
                'location': (left, top, right, bottom),
                'name': name,
                'confidence': confidence,
                'is_known': name != "Unknown"
            })
        
        return results
    
    def draw_results(self, frame, results):
        """Draw recognition results on the frame"""
        for result in results:
            left, top, right, bottom = result['location']
            name = result['name']
            confidence = result['confidence']
            is_known = result['is_known']
            
            # Choose color based on recognition result
            if is_known:
                color = self.colors['recognized']
                label = f"{name} ({confidence*100:.1f}%)"
            else:
                color = self.colors['unknown']
                label = "Unknown Person"
            
            # Draw rectangle around face
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            
            # Draw label background
            label_height = 25
            cv2.rectangle(frame, (left, bottom), (right, bottom + label_height), color, -1)
            
            # Draw label text
            font = cv2.FONT_HERSHEY_DUPLEX
            font_scale = 0.5
            cv2.putText(frame, label, (left + 3, bottom + 18), font, font_scale, self.colors['text'], 1)
        
        return frame
    
    def draw_info_panel(self, frame):
        """Draw information panel on the frame"""
        height, width = frame.shape[:2]
        
        # Draw info background
        info_height = 100
        cv2.rectangle(frame, (0, 0), (width, info_height), (0, 0, 0), -1)
        
        # Draw title
        font = cv2.FONT_HERSHEY_SIMPLEX
        title = "🎥 Live Face Recognition"
        cv2.putText(frame, title, (10, 25), font, 0.7, self.colors['text'], 2)
        
        # Draw statistics
        stats_text = f"Known faces: {len(face_engine.known_faces)}"
        cv2.putText(frame, stats_text, (10, 50), font, 0.5, self.colors['text'], 1)
        
        # Draw timestamp
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cv2.putText(frame, timestamp, (10, 75), font, 0.4, self.colors['text'], 1)
        
        # Draw controls
        controls = "Press 'q' to quit, 'r' to refresh faces, 's' to save screenshot"
        cv2.putText(frame, controls, (10, height - 10), font, 0.4, self.colors['text'], 1)
        
        return frame
    
    def save_screenshot(self, frame):
        """Save a screenshot of the current frame"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.jpg"
        filepath = f"uploads/{filename}"
        
        cv2.imwrite(filepath, frame)
        print(f"📸 Screenshot saved: {filename}")
    
    def run_live_recognition(self):
        """Main loop for live face recognition"""
        if not self.start_camera():
            return
        
        self.running = True
        frame_count = 0
        process_every_n_frames = 3  # Process every 3rd frame for performance
        last_results = []
        
        print("\n🎥 Live Face Recognition Started!")
        print("🎮 Controls:")
        print("   'q' - Quit")
        print("   'r' - Refresh known faces")
        print("   's' - Save screenshot")
        print("   ESC - Exit")
        print("\n👀 Look at the camera to test face recognition!")
        
        try:
            while self.running:
                ret, frame = self.cap.read()
                if not ret:
                    print("❌ Failed to read frame")
                    break
                
                # Process face recognition every N frames for performance
                if frame_count % process_every_n_frames == 0:
                    last_results = self.process_frame(frame)
                
                # Draw results on frame
                frame = self.draw_results(frame, last_results)
                frame = self.draw_info_panel(frame)
                
                # Display the frame
                cv2.imshow('Live Face Recognition', frame)
                
                # Handle key presses
                key = cv2.waitKey(1) & 0xFF
                
                if key == ord('q') or key == 27:  # 'q' or ESC
                    print("🛑 Stopping live recognition...")
                    break
                elif key == ord('r'):
                    print("🔄 Refreshing known faces...")
                    face_engine.load_known_faces()
                    print(f"✅ Refreshed! Known faces: {len(face_engine.known_faces)}")
                elif key == ord('s'):
                    self.save_screenshot(frame)
                
                frame_count += 1
        
        except KeyboardInterrupt:
            print("\n🛑 Interrupted by user")
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Clean up resources"""
        self.running = False
        
        if self.cap:
            self.cap.release()
        
        cv2.destroyAllWindows()
        print("✅ Cleanup complete")

def main():
    """Main function"""
    print("🎥 LIVE FACE RECOGNITION GUI")
    print("=" * 35)
    
    # Check if we have known faces
    faces = db.get_known_faces()
    if not faces:
        print("⚠️  No known faces in database!")
        print("   Add some known faces first using the face manager")
        return
    
    print(f"✅ Found {len(faces)} known faces:")
    for face in faces:
        print(f"   • {face['name']}")
    
    print("\n🚀 Starting live face recognition...")
    
    # Create and run the live recognition
    live_recognition = LiveFaceRecognition()
    live_recognition.run_live_recognition()

if __name__ == "__main__":
    main()
