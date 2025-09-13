"""
Database module for ESP32-CAM Facial Recognition System
Handles SQLite operations for face encodings and recognition results
"""

import sqlite3
import json
import numpy as np
from datetime import datetime, timedelta
from pathlib import Path
import logging
from typing import List, Dict, Optional, Tuple
import pickle
import hashlib

from config import DATABASE_PATH, BACKUP_DATABASE, MAX_BACKUP_FILES

class FaceDatabase:
    def __init__(self, db_path: Path = DATABASE_PATH):
        self.db_path = db_path
        self.logger = logging.getLogger(__name__)
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.execute('PRAGMA foreign_keys = ON')
                
                # Known faces table
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS known_faces (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT UNIQUE NOT NULL,
                        encoding BLOB NOT NULL,
                        image_path TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        is_active BOOLEAN DEFAULT 1,
                        description TEXT
                    )
                ''')
                
                # Recognition results table
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS recognition_results (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        image_path TEXT NOT NULL,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        faces_detected INTEGER DEFAULT 0,
                        recognized_faces TEXT,  -- JSON array of recognized face data
                        unknown_faces INTEGER DEFAULT 0,
                        processing_time_ms INTEGER,
                        confidence_scores TEXT,  -- JSON array of confidence scores
                        image_hash TEXT,
                        metadata TEXT  -- JSON for additional data
                    )
                ''')
                
                # System events table
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS system_events (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        event_type TEXT NOT NULL,
                        event_data TEXT,  -- JSON data
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        severity TEXT DEFAULT 'INFO'
                    )
                ''')
                
                # Face appearance tracking
                conn.execute('''
                    CREATE TABLE IF NOT EXISTS face_appearances (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        known_face_id INTEGER,
                        recognition_result_id INTEGER,
                        confidence REAL,
                        bounding_box TEXT,  -- JSON: {x, y, width, height}
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (known_face_id) REFERENCES known_faces (id),
                        FOREIGN KEY (recognition_result_id) REFERENCES recognition_results (id)
                    )
                ''')
                
                # Create indexes for better performance
                conn.execute('CREATE INDEX IF NOT EXISTS idx_recognition_timestamp ON recognition_results(timestamp)')
                conn.execute('CREATE INDEX IF NOT EXISTS idx_face_appearances_timestamp ON face_appearances(timestamp)')
                conn.execute('CREATE INDEX IF NOT EXISTS idx_known_faces_active ON known_faces(is_active)')
                conn.execute('CREATE INDEX IF NOT EXISTS idx_system_events_timestamp ON system_events(timestamp)')
                
                conn.commit()
                self.logger.info("Database initialized successfully")
                
        except Exception as e:
            self.logger.error(f"Database initialization failed: {e}")
            raise
    
    def add_known_face(self, name: str, encoding: np.ndarray, image_path: str = None, description: str = None) -> int:
        """Add a known face to the database"""
        try:
            encoding_blob = pickle.dumps(encoding.tolist())
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO known_faces 
                    (name, encoding, image_path, description, updated_at)
                    VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                ''', (name, encoding_blob, image_path, description))
                
                face_id = cursor.lastrowid
                conn.commit()
                
                self.log_system_event('FACE_ADDED', {
                    'face_id': face_id,
                    'name': name,
                    'image_path': image_path
                })
                
                self.logger.info(f"Added known face: {name} (ID: {face_id})")
                return face_id
                
        except Exception as e:
            self.logger.error(f"Failed to add known face {name}: {e}")
            raise
    
    def get_known_faces(self, active_only: bool = True) -> List[Dict]:
        """Get all known faces from database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                query = '''
                    SELECT id, name, encoding, image_path, created_at, updated_at, description
                    FROM known_faces
                '''
                
                if active_only:
                    query += ' WHERE is_active = 1'
                
                query += ' ORDER BY name'
                
                cursor.execute(query)
                rows = cursor.fetchall()
                
                faces = []
                for row in rows:
                    encoding = pickle.loads(row['encoding'])
                    faces.append({
                        'id': row['id'],
                        'name': row['name'],
                        'encoding': np.array(encoding),
                        'image_path': row['image_path'],
                        'created_at': row['created_at'],
                        'updated_at': row['updated_at'],
                        'description': row['description']
                    })
                
                return faces
                
        except Exception as e:
            self.logger.error(f"Failed to get known faces: {e}")
            return []
    
    def remove_known_face(self, face_id: int = None, name: str = None) -> bool:
        """Remove a known face (soft delete)"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                if face_id:
                    cursor.execute('UPDATE known_faces SET is_active = 0 WHERE id = ?', (face_id,))
                elif name:
                    cursor.execute('UPDATE known_faces SET is_active = 0 WHERE name = ?', (name,))
                else:
                    raise ValueError("Either face_id or name must be provided")
                
                if cursor.rowcount > 0:
                    conn.commit()
                    self.log_system_event('FACE_REMOVED', {
                        'face_id': face_id,
                        'name': name
                    })
                    self.logger.info(f"Removed known face: ID={face_id}, name={name}")
                    return True
                else:
                    self.logger.warning(f"Face not found: ID={face_id}, name={name}")
                    return False
                    
        except Exception as e:
            self.logger.error(f"Failed to remove known face: {e}")
            return False
    
    def save_recognition_result(self, image_path: str, faces_detected: int, 
                              recognized_faces: List[Dict], unknown_faces: int,
                              processing_time_ms: int, confidence_scores: List[float],
                              metadata: Dict = None) -> int:
        """Save recognition result to database"""
        try:
            # Calculate image hash
            image_hash = self._calculate_image_hash(image_path)
            
            # Convert data to JSON
            recognized_faces_json = json.dumps(recognized_faces) if recognized_faces else None
            confidence_scores_json = json.dumps(confidence_scores) if confidence_scores else None
            metadata_json = json.dumps(metadata) if metadata else None
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO recognition_results 
                    (image_path, faces_detected, recognized_faces, unknown_faces,
                     processing_time_ms, confidence_scores, image_hash, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (image_path, faces_detected, recognized_faces_json, unknown_faces,
                      processing_time_ms, confidence_scores_json, image_hash, metadata_json))
                
                result_id = cursor.lastrowid
                
                # Save individual face appearances
                for i, face_data in enumerate(recognized_faces or []):
                    if 'known_face_id' in face_data:
                        confidence = confidence_scores[i] if i < len(confidence_scores) else 0.0
                        bounding_box_json = json.dumps(face_data.get('bounding_box', {}))
                        
                        cursor.execute('''
                            INSERT INTO face_appearances 
                            (known_face_id, recognition_result_id, confidence, bounding_box)
                            VALUES (?, ?, ?, ?)
                        ''', (face_data['known_face_id'], result_id, confidence, bounding_box_json))
                
                conn.commit()
                
                self.logger.info(f"Saved recognition result: {result_id}")
                return result_id
                
        except Exception as e:
            self.logger.error(f"Failed to save recognition result: {e}")
            return -1
    
    def get_recognition_results(self, limit: int = 100, offset: int = 0,
                               start_date: datetime = None, end_date: datetime = None) -> List[Dict]:
        """Get recognition results from database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                query = '''
                    SELECT * FROM recognition_results
                    WHERE 1=1
                '''
                params = []
                
                if start_date:
                    query += ' AND timestamp >= ?'
                    params.append(start_date.isoformat())
                
                if end_date:
                    query += ' AND timestamp <= ?'
                    params.append(end_date.isoformat())
                
                query += ' ORDER BY timestamp DESC LIMIT ? OFFSET ?'
                params.extend([limit, offset])
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                results = []
                for row in rows:
                    result = {
                        'id': row['id'],
                        'image_path': row['image_path'],
                        'timestamp': row['timestamp'],
                        'faces_detected': row['faces_detected'],
                        'recognized_faces': json.loads(row['recognized_faces']) if row['recognized_faces'] else [],
                        'unknown_faces': row['unknown_faces'],
                        'processing_time_ms': row['processing_time_ms'],
                        'confidence_scores': json.loads(row['confidence_scores']) if row['confidence_scores'] else [],
                        'image_hash': row['image_hash'],
                        'metadata': json.loads(row['metadata']) if row['metadata'] else {}
                    }
                    results.append(result)
                
                return results
                
        except Exception as e:
            self.logger.error(f"Failed to get recognition results: {e}")
            return []
    
    def get_face_statistics(self, days: int = 30) -> Dict:
        """Get face recognition statistics"""
        try:
            start_date = datetime.now() - timedelta(days=days)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Total detections
                cursor.execute('''
                    SELECT COUNT(*) as total_detections,
                           SUM(faces_detected) as total_faces,
                           SUM(unknown_faces) as total_unknown,
                           AVG(processing_time_ms) as avg_processing_time
                    FROM recognition_results
                    WHERE timestamp >= ?
                ''', (start_date.isoformat(),))
                
                stats = cursor.fetchone()
                
                # Most frequently detected faces
                cursor.execute('''
                    SELECT kf.name, COUNT(*) as appearances
                    FROM face_appearances fa
                    JOIN known_faces kf ON fa.known_face_id = kf.id
                    JOIN recognition_results rr ON fa.recognition_result_id = rr.id
                    WHERE rr.timestamp >= ?
                    GROUP BY kf.name
                    ORDER BY appearances DESC
                    LIMIT 10
                ''', (start_date.isoformat(),))
                
                frequent_faces = cursor.fetchall()
                
                # Daily activity
                cursor.execute('''
                    SELECT DATE(timestamp) as date, COUNT(*) as detections
                    FROM recognition_results
                    WHERE timestamp >= ?
                    GROUP BY DATE(timestamp)
                    ORDER BY date
                ''', (start_date.isoformat(),))
                
                daily_activity = cursor.fetchall()
                
                return {
                    'total_detections': stats[0] or 0,
                    'total_faces': stats[1] or 0,
                    'total_unknown': stats[2] or 0,
                    'avg_processing_time': stats[3] or 0,
                    'frequent_faces': [{'name': row[0], 'count': row[1]} for row in frequent_faces],
                    'daily_activity': [{'date': row[0], 'count': row[1]} for row in daily_activity]
                }
                
        except Exception as e:
            self.logger.error(f"Failed to get face statistics: {e}")
            return {}
    
    def log_system_event(self, event_type: str, event_data: Dict = None, severity: str = 'INFO'):
        """Log system events"""
        try:
            event_data_json = json.dumps(event_data) if event_data else None
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO system_events (event_type, event_data, severity)
                    VALUES (?, ?, ?)
                ''', (event_type, event_data_json, severity))
                conn.commit()
                
        except Exception as e:
            self.logger.error(f"Failed to log system event: {e}")
    
    def cleanup_old_data(self, days: int = 30):
        """Remove old recognition results and events"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Remove old recognition results
                cursor.execute('DELETE FROM recognition_results WHERE timestamp < ?', 
                              (cutoff_date.isoformat(),))
                results_deleted = cursor.rowcount
                
                # Remove old system events
                cursor.execute('DELETE FROM system_events WHERE timestamp < ?',
                              (cutoff_date.isoformat(),))
                events_deleted = cursor.rowcount
                
                conn.commit()
                
                self.logger.info(f"Cleanup completed: {results_deleted} results, {events_deleted} events deleted")
                
        except Exception as e:
            self.logger.error(f"Cleanup failed: {e}")
    
    def backup_database(self, backup_path: Path = None):
        """Create database backup"""
        if not BACKUP_DATABASE:
            return
            
        try:
            if backup_path is None:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                backup_path = self.db_path.parent / f"backup_{timestamp}.db"
            
            # Create backup
            with sqlite3.connect(self.db_path) as source:
                with sqlite3.connect(backup_path) as backup:
                    source.backup(backup)
            
            # Remove old backups
            self._cleanup_old_backups()
            
            self.logger.info(f"Database backup created: {backup_path}")
            
        except Exception as e:
            self.logger.error(f"Database backup failed: {e}")
    
    def _cleanup_old_backups(self):
        """Remove old backup files"""
        try:
            backup_files = list(self.db_path.parent.glob("backup_*.db"))
            backup_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            
            # Keep only the most recent backups
            for backup_file in backup_files[MAX_BACKUP_FILES:]:
                backup_file.unlink()
                self.logger.info(f"Removed old backup: {backup_file}")
                
        except Exception as e:
            self.logger.error(f"Backup cleanup failed: {e}")
    
    def _calculate_image_hash(self, image_path: str) -> str:
        """Calculate hash of image file"""
        try:
            if Path(image_path).exists():
                with open(image_path, 'rb') as f:
                    return hashlib.md5(f.read()).hexdigest()
            return ""
        except Exception:
            return ""
    
    def close(self):
        """Close database connection"""
        # SQLite connections are closed automatically with context managers
        pass

# Global database instance
db = FaceDatabase()
