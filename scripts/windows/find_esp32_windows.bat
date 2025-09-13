@echo off
REM Script to find ESP32 on Windows network

echo 🔍 Finding ESP32 on local network...
echo.

REM Get current network information
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /i "IPv4"') do (
    set "IP=%%a"
    goto :found
)
:found
set "IP=%IP: =%"

REM Extract network portion (assumes /24 subnet)
for /f "tokens=1,2,3,4 delims=." %%a in ("%IP%") do (
    set "NETWORK=%%a.%%b.%%c"
)

echo 📡 Current IP: %IP%
echo 🌐 Network range: %NETWORK%.0/24
echo.

echo Method 1: Scanning common ESP32 IP ranges...
echo Checking %NETWORK%.100 to %NETWORK%.110...

for /L %%i in (100,1,110) do (
    ping -n 1 -w 1000 %NETWORK%.%%i >nul 2>&1
    if !errorlevel! == 0 (
        echo ✅ %NETWORK%.%%i is alive
        REM Try to connect to web server
        powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://%NETWORK%.%%i/' -TimeoutSec 3 -ErrorAction Stop; Write-Host '🌐 %NETWORK%.%%i has web server running' } catch { }"
    )
)

echo.
echo Method 2: Check ARP table...
arp -a | findstr "%NETWORK%."

echo.
echo 💡 Once you find the ESP32 IP, run: update_esp32_ip_windows.bat [NEW_IP]
