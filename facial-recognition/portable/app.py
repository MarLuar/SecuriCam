"""
ESP32-CAM Facial Recognition Server
Main Flask application for receiving images and serving web interface
"""

import os
import logging
import time
from datetime import datetime
from pathlib import Path
from functools import wraps
import json

from flask import Flask, request, jsonify, render_template, redirect, url_for, flash, session, send_file
from werkzeug.utils import secure_filename
from werkzeug.security import check_password_hash, generate_password_hash
import cv2

from config import (
    SERVER_HOST, SERVER_PORT, DEBUG_MODE, API_KEY, UPLOAD_FOLDER, 
    MAX_IMAGE_SIZE, ALLOWED_EXTENSIONS, WEB_PASSWORD, SESSION_TIMEOUT,
    REQUIRE_API_KEY, print_config_summary, validate_config, KNOWN_FACES_FOLDER,
    ENABLE_TELEGRAM_NOTIFICATIONS
)
from database import db
from facial_recognition import face_engine

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.urandom(24)
app.config['MAX_CONTENT_LENGTH'] = MAX_IMAGE_SIZE
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Setup logging
logging.basicConfig(
    level=logging.INFO if not DEBUG_MODE else logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('face_recognition.log')
    ]
)
logger = logging.getLogger(__name__)

def require_api_key(f):
    """Decorator to require API key for ESP32-CAM endpoints"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not REQUIRE_API_KEY:
            return f(*args, **kwargs)
        
        api_key = request.headers.get('X-API-Key')
        if not api_key or api_key != API_KEY:
            logger.warning(f"Invalid API key attempt from {request.remote_addr}")
            return jsonify({'error': 'Invalid API key'}), 401
        return f(*args, **kwargs)
    return decorated_function

def require_login(f):
    """Decorator to require login for web interface"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def allowed_file(filename):
    """Check if file has allowed extension"""
    return Path(filename).suffix.lower() in ALLOWED_EXTENSIONS

@app.route('/health', methods=['GET'])
@require_api_key
def health_check():
    """Health check endpoint for ESP32-CAM"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0'
    })

@app.route('/upload', methods=['POST'])
@require_api_key
def upload_image():
    """Receive and process image from ESP32-CAM"""
    try:
        start_time = time.time()
        
        # Check if image file is present
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        # Generate unique filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        filename = f"esp32cam_{timestamp}.jpg"
        file_path = UPLOAD_FOLDER / filename
        
        # Save file
        file.save(str(file_path))
        logger.info(f"Received image from ESP32-CAM: {filename}")
        
        # Process image for facial recognition
        recognition_result = face_engine.process_image(str(file_path))
        
        # Prepare response
        response_data = {
            'status': 'success',
            'filename': filename,
            'timestamp': datetime.now().isoformat(),
            'processing_time_ms': recognition_result.get('processing_time_ms', 0),
            'faces_detected': recognition_result.get('faces_detected', 0),
            'recognized_faces': [
                {
                    'name': face['name'],
                    'confidence': face['confidence']
                }
                for face in recognition_result.get('recognized_faces', [])
            ],
            'unknown_faces': recognition_result.get('unknown_faces', 0)
        }
        
        # Log recognition results
        if recognition_result.get('success', False):
            if recognition_result['faces_detected'] > 0:
                logger.info(f"Processed image {filename}: "
                          f"{recognition_result['faces_detected']} faces detected, "
                          f"{len(recognition_result['recognized_faces'])} recognized, "
                          f"{recognition_result['unknown_faces']} unknown")
            else:
                logger.info(f"Processed image {filename}: No faces detected")
        else:
            logger.error(f"Failed to process image {filename}: {recognition_result.get('error', 'Unknown error')}")
        
        upload_time = int((time.time() - start_time) * 1000)
        response_data['total_time_ms'] = upload_time
        
        return jsonify(response_data), 200
        
    except Exception as e:
        logger.error(f"Image upload failed: {e}")
        return jsonify({
            'error': 'Internal server error',
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page for web interface"""
    if request.method == 'POST':
        password = request.form['password']
        if password == WEB_PASSWORD:
            session['logged_in'] = True
            session['login_time'] = time.time()
            flash('Successfully logged in!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid password!', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Logout and clear session"""
    session.clear()
    flash('Successfully logged out!', 'info')
    return redirect(url_for('login'))

@app.route('/')
@require_login
def dashboard():
    """Main dashboard page"""
    # Get recent recognition results
    recent_results = db.get_recognition_results(limit=20)
    
    # Get face statistics
    stats = db.get_face_statistics(days=7)
    
    # Get known faces summary
    known_faces = face_engine.get_known_faces_summary()
    
    return render_template('dashboard.html', 
                         recent_results=recent_results,
                         stats=stats,
                         known_faces=known_faces)

@app.route('/api/stats')
@require_login
def api_stats():
    """Get system statistics"""
    stats = db.get_face_statistics(days=30)
    return jsonify(stats)

@app.route('/api/recent_results')
@require_login
def api_recent_results():
    """Get recent recognition results"""
    limit = request.args.get('limit', 50, type=int)
    offset = request.args.get('offset', 0, type=int)
    
    results = db.get_recognition_results(limit=limit, offset=offset)
    return jsonify({'results': results})

@app.route('/faces')
@require_login
def manage_faces():
    """Face management page"""
    known_faces = face_engine.get_known_faces_summary()
    return render_template('manage_faces.html', known_faces=known_faces)

@app.route('/faces/add', methods=['GET', 'POST'])
@require_login
def add_face():
    """Add new known face"""
    if request.method == 'POST':
        name = request.form['name']
        description = request.form.get('description', '')
        
        if 'image' not in request.files:
            flash('No image file provided!', 'error')
            return redirect(url_for('add_face'))
        
        file = request.files['image']
        if file.filename == '' or not allowed_file(file.filename):
            flash('Invalid file!', 'error')
            return redirect(url_for('add_face'))
        
        # Save image
        filename = secure_filename(f"{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg")
        file_path = KNOWN_FACES_FOLDER / filename
        file.save(str(file_path))
        
        # Add face to system
        success = face_engine.add_known_face_from_image(str(file_path), name, description)
        
        if success:
            flash(f'Successfully added face: {name}', 'success')
            return redirect(url_for('manage_faces'))
        else:
            flash(f'Failed to add face: {name}', 'error')
            file_path.unlink(missing_ok=True)  # Remove failed image
    
    return render_template('add_face.html')

@app.route('/faces/remove/<int:face_id>')
@require_login
def remove_face(face_id):
    """Remove known face"""
    success = face_engine.remove_known_face(face_id=face_id)
    
    if success:
        flash('Face removed successfully!', 'success')
    else:
        flash('Failed to remove face!', 'error')
    
    return redirect(url_for('manage_faces'))

@app.route('/images/<filename>')
@require_login
def serve_image(filename):
    """Serve uploaded images"""
    file_path = UPLOAD_FOLDER / filename
    if file_path.exists():
        return send_file(str(file_path))
    else:
        return "Image not found", 404

@app.route('/api/system_info')
@require_login
def system_info():
    """Get system information"""
    import psutil
    import platform
    
    info = {
        'system': platform.system(),
        'python_version': platform.python_version(),
        'cpu_usage': psutil.cpu_percent(),
        'memory_usage': psutil.virtual_memory().percent,
        'disk_usage': psutil.disk_usage('/').percent,
        'known_faces_count': len(face_engine.known_faces),
        'uptime': time.time() - app.start_time if hasattr(app, 'start_time') else 0
    }
    
    return jsonify(info)

@app.route('/settings')
@require_login
def settings():
    """Settings page"""
    return render_template('settings.html')

@app.route('/api/reload_faces', methods=['POST'])
@require_login
def reload_faces():
    """Reload known faces from database"""
    try:
        face_engine.reload_known_faces()
        return jsonify({'status': 'success', 'message': 'Known faces reloaded'})
    except Exception as e:
        logger.error(f'Failed to reload faces: {e}')
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/test_telegram', methods=['POST'])
@require_login
def test_telegram():
    """Test Telegram bot connection"""
    try:
        if not ENABLE_TELEGRAM_NOTIFICATIONS:
            return jsonify({'status': 'error', 'message': 'Telegram notifications are disabled'}), 400
        
        from telegram_notifier import telegram_notifier
        success = telegram_notifier.test_connection()
        
        if success:
            return jsonify({'status': 'success', 'message': 'Telegram test message sent successfully'})
        else:
            return jsonify({'status': 'error', 'message': 'Failed to send test message'}), 500
            
    except Exception as e:
        logger.error(f'Telegram test failed: {e}')
        return jsonify({'status': 'error', 'message': str(e)}), 500

# ESP32 Security System Integration Endpoints
@app.route('/api/security/identify_esp32', methods=['POST'])
@require_api_key
def identify_esp32_person():
    """Identify person from ESP32 security system image"""
    try:
        # Check if image file is present
        if 'image' not in request.files:
            return jsonify({'error': 'No image file provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Generate unique filename
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        filename = f"esp32_security_{timestamp}.jpg"
        file_path = UPLOAD_FOLDER / filename
        
        # Save file
        file.save(str(file_path))
        logger.info(f"Received ESP32 security image: {filename}")
        
        # Process image for facial recognition
        recognition_result = face_engine.process_image(str(file_path))
        
        # Enhanced response for ESP32 security system
        response_data = {
            'success': recognition_result.get('success', False),
            'timestamp': datetime.now().isoformat(),
            'faces_detected': recognition_result.get('faces_detected', 0),
            'unknown_faces': recognition_result.get('unknown_faces', 0),
            'processing_time_ms': recognition_result.get('processing_time_ms', 0),
            'is_known_person': len(recognition_result.get('recognized_faces', [])) > 0,
            'recognized_faces': [],
            'security_level': 'unknown'
        }
        
        # Process recognized faces with enhanced security information
        recognized_faces = recognition_result.get('recognized_faces', [])
        if recognized_faces:
            response_data['security_level'] = 'authorized'
            
            for face in recognized_faces:
                face_info = {
                    'name': face['name'],
                    'confidence': face['confidence'],
                    'security_status': 'authorized',
                    'alert_level': 'low',  # Known person = low alert
                }
                response_data['recognized_faces'].append(face_info)
                
        elif recognition_result.get('unknown_faces', 0) > 0:
            response_data['security_level'] = 'intruder'
            response_data['alert_level'] = 'high'  # Unknown person = high alert
        else:
            response_data['security_level'] = 'no_person'
            response_data['alert_level'] = 'none'  # No person detected
        
        # Log security event
        logger.info(f"ESP32 Security Recognition - Faces: {recognition_result['faces_detected']}, "
                   f"Known: {len(recognized_faces)}, Unknown: {recognition_result['unknown_faces']}, "
                   f"Security Level: {response_data['security_level']}")
        
        return jsonify(response_data), 200
        
    except Exception as e:
        logger.error(f"ESP32 security recognition failed: {e}")
        return jsonify({
            'success': False,
            'error': 'Security system recognition failed',
            'timestamp': datetime.now().isoformat(),
            'faces_detected': 0,
            'unknown_faces': 0,
            'is_known_person': False,
            'security_level': 'error'
        }), 500

@app.route('/api/security/status', methods=['GET'])
@require_api_key
def security_system_status():
    """Get security system status and statistics"""
    try:
        # Get recent recognition results (last 24 hours)
        recent_results = db.get_recognition_results(limit=100)
        
        # Calculate security statistics
        total_detections = len(recent_results)
        known_persons = sum(1 for result in recent_results if len(result.get('recognized_faces', [])) > 0)
        unknown_persons = sum(1 for result in recent_results if result.get('unknown_faces', 0) > 0)
        
        # Get system health information
        status_info = {
            'system_status': 'online',
            'timestamp': datetime.now().isoformat(),
            'known_faces_count': len(face_engine.known_faces),
            'security_stats': {
                'total_detections_24h': total_detections,
                'known_persons_24h': known_persons,
                'unknown_persons_24h': unknown_persons,
                'alert_rate': (unknown_persons / max(total_detections, 1)) * 100
            },
            'telegram_enabled': ENABLE_TELEGRAM_NOTIFICATIONS,
            'version': '1.0.0'
        }
        
        return jsonify(status_info), 200
        
    except Exception as e:
        logger.error(f"Security status request failed: {e}")
        return jsonify({
            'system_status': 'error',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/security/alerts', methods=['GET'])
@require_api_key
def security_alerts():
    """Get recent security alerts"""
    try:
        # Get recent results with unknown faces (security alerts)
        all_results = db.get_recognition_results(limit=50)
        
        alerts = []
        for result in all_results:
            if result.get('unknown_faces', 0) > 0:
                alert = {
                    'timestamp': result.get('timestamp', ''),
                    'alert_type': 'unknown_person',
                    'faces_detected': result.get('faces_detected', 0),
                    'unknown_faces': result.get('unknown_faces', 0),
                    'confidence_scores': result.get('confidence_scores', []),
                    'image_path': result.get('image_path', ''),
                    'alert_level': 'high'
                }
                alerts.append(alert)
        
        return jsonify({
            'success': True,
            'alert_count': len(alerts),
            'alerts': alerts[:20],  # Return last 20 alerts
            'timestamp': datetime.now().isoformat()
        }), 200
        
    except Exception as e:
        logger.error(f"Security alerts request failed: {e}")
        return jsonify({
            'success': False,
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(413)
def file_too_large(error):
    return jsonify({'error': 'File too large'}), 413

@app.errorhandler(500)
def internal_error(error):
    logger.error(f'Internal server error: {error}')
    return render_template('500.html'), 500

@app.before_request
def check_session_timeout():
    """Check if session has timed out"""
    if 'logged_in' in session:
        if time.time() - session.get('login_time', 0) > SESSION_TIMEOUT:
            session.clear()
            flash('Session timed out. Please log in again.', 'warning')
            return redirect(url_for('login'))
        else:
            session['login_time'] = time.time()  # Refresh session time

@app.context_processor
def inject_globals():
    """Inject global variables into templates"""
    return {
        'current_time': datetime.now(),
        'debug_mode': DEBUG_MODE
    }

def main():
    """Main entry point"""
    # Validate configuration
    config_errors = validate_config()
    if config_errors:
        logger.error('Configuration errors found:')
        for error in config_errors:
            logger.error(f'  - {error}')
        return
    
    # Print configuration summary
    if DEBUG_MODE:
        print_config_summary()
    
    # Create upload directory if it doesn't exist
    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    
    # Set start time for uptime calculation
    app.start_time = time.time()
    
    logger.info(f'Starting ESP32-CAM Facial Recognition Server')
    logger.info(f'Known faces loaded: {len(face_engine.known_faces)}')
    logger.info(f'Server will listen on {SERVER_HOST}:{SERVER_PORT}')
    
    # Initialize Telegram notifications if enabled
    if ENABLE_TELEGRAM_NOTIFICATIONS:
        try:
            from telegram_notifier import telegram_notifier
            logger.info('Telegram notifications initialized')
            # Send startup notification
            telegram_notifier.send_system_status(
                "System Started", 
                f"ESP32-CAM Face Recognition Server is now running on {SERVER_HOST}:{SERVER_PORT}"
            )
        except Exception as e:
            logger.error(f'Failed to initialize Telegram notifications: {e}')
    
    # Start Flask server
    app.run(
        host=SERVER_HOST,
        port=SERVER_PORT,
        debug=DEBUG_MODE,
        threaded=True
    )

if __name__ == '__main__':
    main()
