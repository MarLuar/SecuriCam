@echo off
REM Windows startup script for ESP32 Security System

echo ESP32 Security System with Face Recognition - Windows
echo ======================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed or not in PATH
    echo    Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo ✅ Python is available
python --version

REM Check if required Python packages are installed
echo.
echo 🔍 Checking Python dependencies...

python -c "import cv2" >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ OpenCV not installed. Installing...
    pip install opencv-python
)

python -c "import requests" >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Requests not installed. Installing...
    pip install requests
)

python -c "import numpy" >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ NumPy not installed. Installing...
    pip install numpy
)

echo ✅ Dependencies checked

REM Check if integration directory exists
if not exist "integration" (
    echo ❌ Integration directory not found
    echo    Make sure you're running this from the esp32-security-system folder
    pause
    exit /b 1
)

echo.
echo 🚀 Starting ESP32 Security System...
echo.

REM Change to integration directory and start the system
cd integration

REM Start the system (equivalent to the Linux version)
echo y | python start_integrated_system.py

echo.
echo 🛑 System stopped
pause
