"""
Configuration settings for ESP32-CAM Facial Recognition Server
Modify these settings according to your environment
"""

import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent.absolute()

# Server Configuration
SERVER_HOST = '0.0.0.0'  # Listen on all interfaces
SERVER_PORT = 5003
DEBUG_MODE = False
API_KEY = 'test-laptop-key-123'  # Test API key for laptop

# Database Configuration
DATABASE_PATH = BASE_DIR / 'face_recognition.db'
BACKUP_DATABASE = True

# Image Storage
UPLOAD_FOLDER = BASE_DIR / 'uploads'
KNOWN_FACES_FOLDER = BASE_DIR / 'known_faces'
PROCESSED_FOLDER = BASE_DIR / 'processed'

# Create directories if they don't exist
for folder in [UPLOAD_FOLDER, KNOWN_FACES_FOLDER, PROCESSED_FOLDER]:
    folder.mkdir(exist_ok=True)

# Image Processing Settings
MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10MB max file size
ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif'}
IMAGE_QUALITY = 85  # JPEG quality for processed images

# Face Recognition Settings
FACE_DETECTION_MODEL = 'hog'  # 'hog' or 'cnn' (hog is faster and more stable)
FACE_RECOGNITION_TOLERANCE = 0.75  # Higher = faster, less strict recognition
MAX_FACES_PER_IMAGE = 10
FACE_ENCODING_MODEL = 'small'  # 'small' or 'large' (small is faster)

# Image preprocessing
RESIZE_IMAGE_WIDTH = 640  # Smaller size for faster processing
ENHANCE_CONTRAST = False
ENHANCE_BRIGHTNESS = False  # Disable enhancement for speed
BRIGHTNESS_FACTOR = 1.0  # Default brightness
CONTRAST_FACTOR = 1.0  # Default contrast

# Real-time Processing
PROCESS_EVERY_NTH_FRAME = 3  # Process every 3rd frame for performance
DETECTION_CONFIDENCE_THRESHOLD = 0.5

# Web Interface Settings
WEB_PASSWORD = 'admin123'  # Password for web interface
SESSION_TIMEOUT = 3600  # 1 hour
MAX_RECENT_IMAGES = 50  # Number of recent images to show

# Logging Configuration
LOG_LEVEL = 'INFO'  # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FILE = BASE_DIR / 'logs' / 'face_recognition.log'
LOG_MAX_SIZE = 10 * 1024 * 1024  # 10MB
LOG_BACKUP_COUNT = 5

# Create logs directory
(BASE_DIR / 'logs').mkdir(exist_ok=True)

# Email Notifications (optional)
ENABLE_EMAIL_NOTIFICATIONS = False
EMAIL_SMTP_SERVER = 'smtp.gmail.com'
EMAIL_SMTP_PORT = 587
EMAIL_USERNAME = 'your-email@gmail.com'
EMAIL_PASSWORD = 'your-app-password'
EMAIL_FROM = 'ESP32-CAM System <your-email@gmail.com>'
EMAIL_TO = ['recipient@gmail.com']

# Alert Settings
ENABLE_UNKNOWN_FACE_ALERTS = True
ENABLE_KNOWN_FACE_NOTIFICATIONS = False
ALERT_COOLDOWN_MINUTES = 5  # Minimum time between alerts for same person

# Telegram Notifications
ENABLE_TELEGRAM_NOTIFICATIONS = True
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', '8465944909:AAHg7ml4qZ6oWX6NfVoo0jZvbrC1b6sV5Vg')
TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', '5127185724')

# Performance Settings
MAX_CONCURRENT_RECOGNITIONS = 2  # Allow more concurrent processing for speed
RECOGNITION_TIMEOUT = 30  # seconds - reduced for faster processing
USE_PARALLEL_PROCESSING = True  # Enable for speed
OPTIMIZE_FOR_SPEED = True  # Optimize for speed over accuracy

# Security Settings
ENABLE_HTTPS = False
SSL_CERT_PATH = BASE_DIR / 'certs' / 'cert.pem'
SSL_KEY_PATH = BASE_DIR / 'certs' / 'key.pem'
REQUIRE_API_KEY = True
RATE_LIMIT_PER_MINUTE = 60

# Backup and Maintenance
AUTO_CLEANUP_DAYS = 30  # Delete images older than 30 days
BACKUP_FREQUENCY_HOURS = 24
MAX_BACKUP_FILES = 7

# Development Settings
MOCK_RECOGNITION = False  # For testing without actual face recognition
SAVE_DEBUG_IMAGES = DEBUG_MODE
DEBUG_IMAGE_FOLDER = BASE_DIR / 'debug_images' if DEBUG_MODE else None

if DEBUG_MODE and DEBUG_IMAGE_FOLDER:
    DEBUG_IMAGE_FOLDER.mkdir(exist_ok=True)

# Environment variable overrides
def load_env_config():
    """Load configuration from environment variables"""
    global SERVER_HOST, SERVER_PORT, API_KEY, DATABASE_PATH
    global FACE_RECOGNITION_TOLERANCE, DEBUG_MODE
    global TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, ENABLE_TELEGRAM_NOTIFICATIONS
    
    SERVER_HOST = os.getenv('SERVER_HOST', SERVER_HOST)
    SERVER_PORT = int(os.getenv('SERVER_PORT', SERVER_PORT))
    API_KEY = os.getenv('API_KEY', API_KEY)
    DATABASE_PATH = Path(os.getenv('DATABASE_PATH', DATABASE_PATH))
    FACE_RECOGNITION_TOLERANCE = float(os.getenv('FACE_RECOGNITION_TOLERANCE', FACE_RECOGNITION_TOLERANCE))
    DEBUG_MODE = os.getenv('DEBUG_MODE', str(DEBUG_MODE)).lower() == 'true'

    # Telegram overrides
    ENABLE_TELEGRAM_NOTIFICATIONS = os.getenv('ENABLE_TELEGRAM_NOTIFICATIONS', str(ENABLE_TELEGRAM_NOTIFICATIONS)).lower() == 'true'
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN', TELEGRAM_BOT_TOKEN)
    TELEGRAM_CHAT_ID = os.getenv('TELEGRAM_CHAT_ID', TELEGRAM_CHAT_ID)

# Load environment configuration
load_env_config()

# Configuration validation
def validate_config():
    """Validate configuration settings"""
    errors = []
    
    if not API_KEY or API_KEY == 'your-api-key-here':
        errors.append("API_KEY must be set to a secure value")
    
    if FACE_RECOGNITION_TOLERANCE < 0.1 or FACE_RECOGNITION_TOLERANCE > 1.0:
        errors.append("FACE_RECOGNITION_TOLERANCE must be between 0.1 and 1.0")
    
    if not (1024 <= SERVER_PORT <= 65535):
        errors.append("SERVER_PORT must be between 1024 and 65535")
    
    if ENABLE_HTTPS and (not SSL_CERT_PATH.exists() or not SSL_KEY_PATH.exists()):
        errors.append("SSL certificate files not found for HTTPS")

    if ENABLE_TELEGRAM_NOTIFICATIONS:
        if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
            errors.append("Telegram notifications enabled but TELEGRAM_BOT_TOKEN/TELEGRAM_CHAT_ID not set")
    
    return errors

# Print configuration summary
def print_config_summary():
    """Print configuration summary"""
    print("=== ESP32-CAM Face Recognition Server Configuration ===")
    print(f"Server: {SERVER_HOST}:{SERVER_PORT}")
    print(f"Debug Mode: {DEBUG_MODE}")
    print(f"Database: {DATABASE_PATH}")
    print(f"Face Recognition Tolerance: {FACE_RECOGNITION_TOLERANCE}")
    print(f"Face Detection Model: {FACE_DETECTION_MODEL}")
    print(f"Known Faces Folder: {KNOWN_FACES_FOLDER}")
    print(f"Max Image Size: {MAX_IMAGE_SIZE / (1024*1024):.1f}MB")
    print(f"Telegram Enabled: {ENABLE_TELEGRAM_NOTIFICATIONS}")
    print("=" * 55)
