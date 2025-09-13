#!/bin/bash

# ESP32-CAM Facial Recognition System - Dependency Installation Script
# This script installs all necessary dependencies for the Python server

set -e  # Exit on any error

echo "🚀 ESP32-CAM Facial Recognition System - Installing Dependencies"
echo "================================================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running on Ubuntu/Debian
if ! command -v apt-get &> /dev/null; then
    print_error "This script is designed for Ubuntu/Debian systems with apt-get"
    print_error "Please install dependencies manually for your system"
    exit 1
fi

# Check if running as root (not recommended)
if [ "$EUID" -eq 0 ]; then
    print_warning "Running as root is not recommended"
    print_warning "Consider running as a regular user with sudo access"
fi

print_status "Updating package repositories..."
sudo apt-get update

print_status "Installing system dependencies..."

# Essential build tools
sudo apt-get install -y \
    python3 \
    python3-pip \
    python3-dev \
    python3-venv \
    build-essential \
    cmake \
    pkg-config

# OpenCV dependencies
print_status "Installing OpenCV system dependencies..."
sudo apt-get install -y \
    libopencv-dev \
    python3-opencv \
    libgtk-3-dev \
    libavcodec-dev \
    libavformat-dev \
    libswscale-dev \
    libv4l-dev \
    libxvidcore-dev \
    libx264-dev \
    libjpeg-dev \
    libpng-dev \
    libtiff-dev \
    libatlas-base-dev \
    gfortran

# dlib dependencies
print_status "Installing dlib dependencies..."
sudo apt-get install -y \
    libdlib-dev \
    libboost-all-dev \
    libffi-dev \
    libssl-dev

# Additional useful packages
sudo apt-get install -y \
    git \
    curl \
    wget \
    htop \
    tree \
    nano

print_success "System dependencies installed successfully!"

# Check Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
print_status "Python version: $PYTHON_VERSION"

# Check if Python 3.8+ is installed
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 8 ]); then
    print_error "Python 3.8+ is required. Current version: $PYTHON_VERSION"
    exit 1
fi

print_success "Python version is compatible!"

# Navigate to the laptop-server directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
SERVER_DIR="$PROJECT_ROOT/laptop-server"

if [ ! -d "$SERVER_DIR" ]; then
    print_error "Server directory not found: $SERVER_DIR"
    exit 1
fi

cd "$SERVER_DIR"

print_status "Creating Python virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    print_success "Virtual environment created!"
else
    print_status "Virtual environment already exists"
fi

print_status "Activating virtual environment..."
source venv/bin/activate

print_status "Upgrading pip..."
pip install --upgrade pip setuptools wheel

# Install numpy first (required for some packages)
print_status "Installing numpy..."
pip install numpy==1.24.3

# Install dlib (can be memory intensive)
print_status "Installing dlib (this may take several minutes)..."
print_warning "dlib compilation requires significant memory (4GB+ recommended)"
print_status "If installation fails due to memory issues, try: pip install --no-cache-dir dlib"

# Try to install dlib with cache disabled for memory efficiency
if ! pip install --no-cache-dir dlib==19.24.2; then
    print_warning "Failed to install dlib from source. Trying alternative methods..."
    
    # Try pre-compiled wheel
    pip install dlib --find-links https://github.com/charlielito/dlib-wheels/releases
    
    if [ $? -ne 0 ]; then
        print_error "Failed to install dlib. You may need to:"
        print_error "1. Increase system memory (8GB+ recommended)"
        print_error "2. Add swap space: sudo fallocate -l 4G /swapfile && sudo chmod 600 /swapfile && sudo mkswap /swapfile && sudo swapon /swapfile"
        print_error "3. Install manually: pip install cmake && pip install dlib"
        exit 1
    fi
fi

print_success "dlib installed successfully!"

print_status "Installing remaining Python packages..."
pip install -r requirements.txt

print_success "Python dependencies installed successfully!"

print_status "Verifying installation..."

# Test critical imports
python3 -c "
import cv2
import face_recognition
import flask
import numpy as np
import PIL
print('✓ All critical packages imported successfully!')
print(f'OpenCV version: {cv2.__version__}')
print(f'Flask version: {flask.__version__}')
print(f'NumPy version: {np.__version__}')
"

if [ $? -eq 0 ]; then
    print_success "Installation verification completed successfully!"
else
    print_error "Installation verification failed!"
    exit 1
fi

print_status "Setting up directories..."
mkdir -p uploads processed known_faces logs debug_images

print_status "Creating configuration backup..."
if [ -f "config.py" ]; then
    cp config.py config.py.backup.$(date +%Y%m%d_%H%M%S)
fi

print_success "Installation completed successfully!"
echo ""
echo "================================================================="
echo -e "${GREEN}🎉 ESP32-CAM Facial Recognition System Setup Complete!${NC}"
echo "================================================================="
echo ""
echo "Next steps:"
echo "1. Update configuration in laptop-server/config.py:"
echo "   - Set a secure API_KEY"
echo "   - Set a secure WEB_PASSWORD"
echo "   - Configure other settings as needed"
echo ""
echo "2. Update ESP32-CAM configuration in esp32-cam/config.h:"
echo "   - Set your WiFi credentials"
echo "   - Set your laptop's IP address"
echo "   - Use the same API_KEY from step 1"
echo ""
echo "3. Add known faces to the system:"
echo "   - Place face images in laptop-server/known_faces/"
echo "   - Or use the web interface after starting the server"
echo ""
echo "4. Start the server:"
echo "   cd laptop-server"
echo "   source venv/bin/activate"
echo "   python app.py"
echo ""
echo "5. Upload the ESP32-CAM code using Arduino IDE"
echo ""
echo -e "${BLUE}Access the web interface at: http://localhost:5000${NC}"
echo -e "${BLUE}Default web password: admin123 (change this!)${NC}"
echo ""
echo "For troubleshooting, check the documentation in docs/"
echo ""

# Deactivate virtual environment
deactivate
