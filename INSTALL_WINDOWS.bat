@echo off
REM ESP32 Security System - Windows One-Click Installer

echo ================================
echo ESP32 Security System Installer
echo ================================
echo.

REM Check if running as administrator
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  This installer should be run as Administrator for best results
    echo    Right-click and select "Run as Administrator"
    echo.
    pause
)

echo 🔍 Checking prerequisites...
echo.

REM Check Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed or not in PATH
    echo.
    echo 📥 Please install Python 3.8+ from: https://python.org/downloads/
    echo    ⚠️  IMPORTANT: Check "Add Python to PATH" during installation
    echo.
    start https://python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python is available:
python --version
echo.

REM Check pip
python -m pip --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ pip is not available
    echo    This usually means Python installation is incomplete
    pause
    exit /b 1
)

echo ✅ pip is available
echo.

REM Install required packages
echo 📦 Installing Python dependencies...
echo    This may take a few minutes on first installation...
echo.

python -m pip install --upgrade pip
python -m pip install -r requirements_windows.txt

if %errorlevel% neq 0 (
    echo ❌ Failed to install some Python packages
    echo.
    echo 🔧 Troubleshooting tips:
    echo    1. Make sure you have internet connection
    echo    2. Try running as Administrator
    echo    3. If dlib fails, install Visual Studio Build Tools:
    echo       https://visualstudio.microsoft.com/visual-cpp-build-tools/
    echo.
    pause
    exit /b 1
)

echo ✅ Python dependencies installed successfully
echo.

REM Check Windows Firewall
echo 🔒 Checking Windows Firewall...
netsh advfirewall show allprofiles | findstr "State" | findstr "ON" >nul
if %errorlevel% == 0 (
    echo ⚠️  Windows Firewall is enabled
    echo    You may need to allow Python.exe through the firewall
    echo    This will be prompted when you first start the system
    echo.
)

REM Create desktop shortcuts (optional)
set /p create_shortcuts="Create desktop shortcuts? (y/n): "
if /i "%create_shortcuts%"=="y" (
    echo 🔗 Creating desktop shortcuts...
    
    REM Create shortcut for start system
    powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\Desktop\ESP32 Security System.lnk'); $Shortcut.TargetPath = '%CD%\start_system_windows.bat'; $Shortcut.WorkingDirectory = '%CD%'; $Shortcut.IconLocation = '%CD%\start_system_windows.bat'; $Shortcut.Save()"
    
    REM Create shortcut for find ESP32
    powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\Desktop\Find ESP32.lnk'); $Shortcut.TargetPath = '%CD%\find_esp32_windows.bat'; $Shortcut.WorkingDirectory = '%CD%'; $Shortcut.IconLocation = '%CD%\find_esp32_windows.bat'; $Shortcut.Save()"
    
    echo ✅ Desktop shortcuts created
    echo.
)

REM Test ESP32 connection
echo 🔍 Looking for ESP32 device on network...
echo    This will help configure the system automatically
echo.

call find_esp32_windows.bat

echo.
echo ✅ Installation completed successfully!
echo.
echo 📋 Next Steps:
echo    1. Make sure your ESP32-CAM is connected to WiFi
echo    2. Run "start_system_windows.bat" to start the system
echo    3. Install "SecuriCam-Fixed-Debug.apk" on your Android device
echo    4. Check README_WINDOWS.md for detailed instructions
echo.
echo 🚀 Quick Start:
echo    Double-click "start_system_windows.bat" or the desktop shortcut
echo.
echo 📖 Documentation:
echo    • README_WINDOWS.md - Complete setup guide
echo    • WINDOWS_COMMANDS.md - Command reference
echo    • WINDOWS_SETUP.md - Troubleshooting guide
echo.

set /p start_now="Start the ESP32 Security System now? (y/n): "
if /i "%start_now%"=="y" (
    echo.
    echo 🚀 Starting ESP32 Security System...
    start_system_windows.bat
) else (
    echo.
    echo 💡 To start the system later, run: start_system_windows.bat
    echo.
    pause
)

exit /b 0
