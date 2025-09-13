@echo off
REM Script to update ESP32 IP address in Windows

if "%1"=="" (
    echo Usage: %0 ^<new_esp32_ip^>
    echo Example: %0 192.168.1.150
    pause
    exit /b 1
)

set NEW_IP=%1
set OLD_IP=192.168.0.105

echo 🔄 Updating ESP32 IP from %OLD_IP% to %NEW_IP%...
echo.

REM Update integration config.json
set CONFIG_FILE=integration\config.json
if exist "%CONFIG_FILE%" (
    echo 📝 Updating %CONFIG_FILE%
    powershell -Command "(Get-Content '%CONFIG_FILE%') -replace '%OLD_IP%', '%NEW_IP%' | Set-Content '%CONFIG_FILE%'"
    echo ✅ Updated integration config.json
) else (
    echo ❌ Config file not found: %CONFIG_FILE%
)

REM Update ESP32 bridge configuration
set BRIDGE_FILE=integration\esp32_stream_bridge.py
if exist "%BRIDGE_FILE%" (
    echo 📝 Updating %BRIDGE_FILE%
    powershell -Command "(Get-Content '%BRIDGE_FILE%') -replace \"'ip': '%OLD_IP%'\", \"'ip': '%NEW_IP%'\" | Set-Content '%BRIDGE_FILE%'"
    echo ✅ Updated ESP32 stream bridge
) else (
    echo ❌ Bridge file not found: %BRIDGE_FILE%
)

echo.
echo 🔍 Verification - Current IP settings:
echo.
echo Integration config.json:
findstr /C:"ip_address" "%CONFIG_FILE%" 2>nul || echo ❌ Not found

echo.
echo ESP32 bridge script:
findstr /C:"'ip':" "%BRIDGE_FILE%" 2>nul || echo ❌ Not found

echo.
echo 🧪 Testing connection to new IP...
ping -n 1 -w 2000 %NEW_IP% >nul 2>&1
if %errorlevel% == 0 (
    echo ✅ %NEW_IP% is reachable
    
    REM Test web server
    powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://%NEW_IP%/' -TimeoutSec 5 -ErrorAction Stop; Write-Host '✅ ESP32 web server is responding' } catch { Write-Host '⚠️ ESP32 web server not responding (may need time to start)' }"
) else (
    echo ❌ %NEW_IP% is not reachable - check the IP address
)

echo.
echo 📱 Remember to update your Android app settings too!
echo    Server URL: http://127.0.0.1:5003 (should not change)
echo    ESP32 IP in app: %NEW_IP%
echo.
pause
