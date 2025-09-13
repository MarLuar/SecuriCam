@echo off
setlocal enabledelayedexpansion
REM ESP32 Security System - Windows Network Configuration Script
REM Automatically configures WiFi and updates system with ESP32 IP addresses

echo ================================
echo ESP32 Security System
echo Network Configuration Tool
echo ================================
echo.

REM Configuration
set PROJECT_DIR=%~dp0
set CONFIG_FILE=%PROJECT_DIR%integration\config.json
set BRIDGE_FILE=%PROJECT_DIR%integration\esp32_stream_bridge.py

REM Check for PowerShell and curl
powershell -Command "Write-Host 'PowerShell available'" >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ PowerShell is not available
    echo    This script requires PowerShell for network operations
    pause
    exit /b 1
)

curl --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  curl is not available
    echo    Some network tests may not work properly
)

:get_network_info
echo 📡 Current Network Information:
echo.

REM Get current network information
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /i "IPv4"') do (
    set "CURRENT_IP=%%a"
    set "CURRENT_IP=!CURRENT_IP: =!"
    goto :ip_found
)
set "CURRENT_IP=Not connected"

:ip_found
for /f "tokens=3" %%a in ('route print 0.0.0.0 ^| findstr " 0.0.0.0"') do (
    set "GATEWAY=%%a"
    goto :gateway_found
)
set "GATEWAY=Unknown"

:gateway_found
if not "%CURRENT_IP%"=="Not connected" if not "%GATEWAY%"=="Unknown" (
    REM Extract network portion
    for /f "tokens=1,2,3,4 delims=." %%a in ("!GATEWAY!") do (
        set "NETWORK_PREFIX=%%a.%%b.%%c"
    )
    
    echo    Current IP: !CURRENT_IP!
    echo    Gateway: !GATEWAY!
    echo    Network: !NETWORK_PREFIX!.0/24
    
    REM Get WiFi information
    for /f "delims=" %%a in ('netsh wlan show profiles 2^>nul ^| findstr "All User Profile"') do (
        set "wifi_line=%%a"
        for /f "tokens=*" %%b in ("!wifi_line:*: =!") do (
            set "CURRENT_SSID=%%b"
        )
    )
    
    if defined CURRENT_SSID (
        echo    Current WiFi Profile: !CURRENT_SSID!
    )
) else (
    echo ❌ Not connected to any network
)
echo.

:wifi_config
echo 📶 WiFi Configuration
set /p "NEW_SSID=Enter WiFi SSID (or press Enter to skip WiFi config): "

if not "!NEW_SSID!"=="" (
    set /p "NEW_PASSWORD=Enter WiFi Password: "
    echo.
    
    echo ℹ️  Connecting to WiFi network: !NEW_SSID!
    
    REM Create WiFi profile
    set "PROFILE_XML=%TEMP%\esp32_wifi_profile.xml"
    
    (
        echo ^<?xml version="1.0"?^>
        echo ^<WLANProfile xmlns="http://www.microsoft.com/networking/WLAN/profile/v1"^>
        echo     ^<name^>!NEW_SSID!^</name^>
        echo     ^<SSIDConfig^>
        echo         ^<SSID^>
        echo             ^<name^>!NEW_SSID!^</name^>
        echo         ^</SSID^>
        echo     ^</SSIDConfig^>
        echo     ^<connectionType^>ESS^</connectionType^>
        echo     ^<connectionMode^>auto^</connectionMode^>
        echo     ^<MSM^>
        echo         ^<security^>
        echo             ^<authEncryption^>
        echo                 ^<authentication^>WPA2PSK^</authentication^>
        echo                 ^<encryption^>AES^</encryption^>
        echo                 ^<useOneX^>false^</useOneX^>
        echo             ^</authEncryption^>
        echo             ^<sharedKey^>
        echo                 ^<keyType^>passPhrase^</keyType^>
        echo                 ^<protected^>false^</protected^>
        echo                 ^<keyMaterial^>!NEW_PASSWORD!^</keyMaterial^>
        echo             ^</sharedKey^>
        echo         ^</security^>
        echo     ^</MSM^>
        echo ^</WLANProfile^>
    ) > "!PROFILE_XML!"
    
    REM Add WiFi profile
    netsh wlan add profile filename="!PROFILE_XML!" >nul 2>&1
    del "!PROFILE_XML!" >nul 2>&1
    
    REM Connect to WiFi
    echo    Attempting to connect...
    netsh wlan connect name="!NEW_SSID!" >nul 2>&1
    
    REM Wait for connection
    timeout /t 10 /nobreak >nul
    
    REM Check connection status
    netsh wlan show profiles name="!NEW_SSID!" >nul 2>&1
    if !errorlevel! == 0 (
        echo ✅ WiFi profile created successfully
        
        REM Verify internet connectivity
        ping 8.8.8.8 -n 1 >nul 2>&1
        if !errorlevel! == 0 (
            echo ✅ Successfully connected to !NEW_SSID!
            timeout /t 3 /nobreak >nul
            
            echo.
            echo ℹ️  Updated network information:
            goto :get_network_info_refresh
        ) else (
            echo ⚠️  Connected to WiFi but no internet access
            set /p continue_anyway="Continue with current network connection? (y/N): "
            if /i not "!continue_anyway!"=="y" (
                echo ❌ Network configuration cancelled
                pause
                exit /b 1
            )
        )
    ) else (
        echo ❌ Failed to connect to WiFi network
        set /p continue_anyway="Continue with current network connection? (y/N): "
        if /i not "!continue_anyway!"=="y" (
            echo ❌ Network configuration cancelled
            pause
            exit /b 1
        )
    )
) else (
    echo ℹ️  Skipping WiFi configuration
)

:get_network_info_refresh
REM Refresh network information after WiFi connection
if defined NEW_SSID (
    timeout /t 2 /nobreak >nul
    call :refresh_network_vars
)

echo.

REM Check network connectivity
if "!CURRENT_IP!"=="Not connected" (
    call :refresh_network_vars
    if "!CURRENT_IP!"=="Not connected" (
        echo ❌ No network connectivity. Please connect to a network first.
        pause
        exit /b 1
    )
)

:scan_esp32
echo ℹ️  Scanning network for ESP32 devices...

if "!GATEWAY!"=="Unknown" (
    echo ❌ No network gateway found. Please connect to network first.
    pause
    exit /b 1
)

for /f "tokens=1,2,3,4 delims=." %%a in ("!GATEWAY!") do (
    set "NETWORK_PREFIX=%%a.%%b.%%c"
)

echo    Scanning network: !NETWORK_PREFIX!.0/24
echo.

echo ℹ️  Scanning IP range !NETWORK_PREFIX!.100-200 for ESP32 devices...

set ESP32_COUNT=0
set ESP32_LIST=

for /L %%i in (100,1,200) do (
    set "IP=!NETWORK_PREFIX!.%%i"
    
    REM Quick ping test
    ping -n 1 -w 1000 !IP! >nul 2>&1
    if !errorlevel! == 0 (
        echo    Testing !IP!...
        
        REM Test web server
        curl -s -m 3 "http://!IP!/" >nul 2>&1
        set "HTTP_80_STATUS=!errorlevel!"
        
        curl -s -m 3 "http://!IP!:81/stream" >nul 2>&1
        set "HTTP_81_STATUS=!errorlevel!"
        
        if !HTTP_80_STATUS! == 0 (
            REM Test capture endpoint to confirm ESP32-CAM
            curl -s -o nul -m 5 "http://!IP!/capture" >nul 2>&1
            if !errorlevel! == 0 (
                echo       ✅ ESP32-CAM found at !IP!
                set /a ESP32_COUNT+=1
                set "ESP32_LIST=!ESP32_LIST! !IP!"
            ) else (
                echo       ⚠️  Web server found at !IP! (possibly ESP32)
                set /a ESP32_COUNT+=1
                set "ESP32_LIST=!ESP32_LIST! !IP!"
            )
        ) else if !HTTP_81_STATUS! == 0 (
            echo       ⚠️  Stream server found at !IP! (possibly ESP32)
            set /a ESP32_COUNT+=1
            set "ESP32_LIST=!ESP32_LIST! !IP!"
        )
    )
)

echo.

if !ESP32_COUNT! == 0 (
    echo ❌ No ESP32 devices found on network !NETWORK_PREFIX!.0/24
    echo.
    echo ℹ️  Make sure your ESP32 is:
    echo    1. Powered on and connected to WiFi
    echo    2. On the same network as this computer
    echo    3. Running the ESP32-CAM firmware
    echo.
    pause
    exit /b 1
)

echo ✅ Found !ESP32_COUNT! potential ESP32 device(s):

REM Convert space-separated list to array-like selection
set DEVICE_NUM=0
for %%a in (!ESP32_LIST!) do (
    set /a DEVICE_NUM+=1
    set "DEVICE_!DEVICE_NUM!=%%a"
    echo    !DEVICE_NUM!. %%a
)

echo.

REM Let user select device if multiple found
if !ESP32_COUNT! == 1 (
    set "SELECTED_ESP32=!DEVICE_1!"
    echo ℹ️  Automatically selected: !SELECTED_ESP32!
) else (
    :device_selection
    set /p "selection=Select ESP32 device (1-!ESP32_COUNT!): "
    
    REM Validate selection
    set "valid_selection=false"
    for /L %%i in (1,1,!ESP32_COUNT!) do (
        if "!selection!"=="%%i" (
            set "SELECTED_ESP32=!DEVICE_%%i!"
            set "valid_selection=true"
        )
    )
    
    if "!valid_selection!"=="false" (
        echo ❌ Invalid selection. Please enter a number between 1 and !ESP32_COUNT!
        goto :device_selection
    )
)

REM Test the selected ESP32
echo.
echo ℹ️  Testing ESP32 at !SELECTED_ESP32!...

REM Test capture endpoint
curl -s -o "%TEMP%\test_capture.jpg" -m 10 "http://!SELECTED_ESP32!/capture" >nul 2>&1
if !errorlevel! == 0 (
    for %%F in ("%TEMP%\test_capture.jpg") do set "CAPTURE_SIZE=%%~zF"
    if !CAPTURE_SIZE! GTR 1000 (
        echo ✅ ESP32 camera capture test successful (!CAPTURE_SIZE! bytes)
    ) else (
        echo ⚠️  ESP32 responded but capture may have failed
    )
    del "%TEMP%\test_capture.jpg" >nul 2>&1
) else (
    echo ⚠️  Could not test camera capture
)

REM Test motion alert endpoint
curl -s -m 5 "http://!SELECTED_ESP32!/motion_alert" >"%TEMP%\motion_response.txt" 2>&1
if !errorlevel! == 0 (
    echo ✅ ESP32 motion detection endpoint responding
    for /f "delims=" %%a in ('type "%TEMP%\motion_response.txt"') do (
        echo    Response: %%a
        goto :motion_response_done
    )
    :motion_response_done
    del "%TEMP%\motion_response.txt" >nul 2>&1
) else (
    echo ⚠️  ESP32 motion detection endpoint not responding
)

echo.

:update_config
REM Get current ESP32 IP from config
set "OLD_ESP32_IP=192.168.0.105"
if exist "%CONFIG_FILE%" (
    for /f "tokens=*" %%a in ('powershell -Command "(Get-Content '%CONFIG_FILE%' | ConvertFrom-Json).esp32.ip_address" 2^>nul') do (
        set "OLD_ESP32_IP=%%a"
    )
)

REM Update configuration if IP changed
if not "!SELECTED_ESP32!"=="!OLD_ESP32_IP!" (
    echo ℹ️  ESP32 IP changed from !OLD_ESP32_IP! to !SELECTED_ESP32!
    call :update_configuration "!OLD_ESP32_IP!" "!SELECTED_ESP32!"
    echo ✅ Configuration updated successfully!
) else (
    echo ℹ️  ESP32 IP unchanged (!SELECTED_ESP32!), no configuration update needed
)

REM Final verification
echo.
echo ℹ️  Final verification:
echo    ESP32 IP: !SELECTED_ESP32!
echo    Testing connection...

curl -s -m 5 "http://!SELECTED_ESP32!/" >nul 2>&1
if !errorlevel! == 0 (
    echo ✅ ESP32 web interface accessible
) else (
    echo ⚠️  ESP32 web interface test failed
)

curl -s -m 5 "http://!SELECTED_ESP32!/capture" >nul 2>&1
if !errorlevel! == 0 (
    echo ✅ ESP32 camera capture accessible
) else (
    echo ⚠️  ESP32 camera capture test failed
)

echo.
echo ✅ Network configuration completed!
echo.
echo ℹ️  Summary:
if defined NEW_SSID (
    echo    WiFi SSID: !NEW_SSID!
)
echo    ESP32 IP: !SELECTED_ESP32!
echo    Configuration files updated
echo.
echo ℹ️  You can now start the ESP32 Security System:
echo    start_system_windows.bat
echo.

set /p "start_now=Start the ESP32 Security System now? (y/N): "
if /i "!start_now!"=="y" (
    echo.
    echo 🚀 Starting ESP32 Security System...
    call "%PROJECT_DIR%start_system_windows.bat"
) else (
    echo.
    echo 💡 To start the system later, run: start_system_windows.bat
    pause
)

exit /b 0

REM ===============================
REM Helper Functions
REM ===============================

:refresh_network_vars
for /f "tokens=2 delims=:" %%a in ('ipconfig ^| findstr /i "IPv4"') do (
    set "CURRENT_IP=%%a"
    set "CURRENT_IP=!CURRENT_IP: =!"
    goto :ip_refresh_done
)
set "CURRENT_IP=Not connected"
:ip_refresh_done

for /f "tokens=3" %%a in ('route print 0.0.0.0 ^| findstr " 0.0.0.0"') do (
    set "GATEWAY=%%a"
    goto :gateway_refresh_done
)
set "GATEWAY=Unknown"
:gateway_refresh_done
goto :eof

:update_configuration
set "old_ip=%~1"
set "new_ip=%~2"

echo ℹ️  Updating configuration files...

REM Backup existing configuration
if exist "%CONFIG_FILE%" (
    set "backup_time="
    for /f "tokens=1-4 delims=/ " %%a in ('date /t') do set "backup_date=%%a%%b%%c"
    for /f "tokens=1-2 delims=: " %%a in ('time /t') do set "backup_time=%%a%%b"
    copy "%CONFIG_FILE%" "%CONFIG_FILE%.backup.!backup_date!_!backup_time!" >nul
    echo ℹ️  Created backup of config.json
)

if exist "%BRIDGE_FILE%" (
    set "backup_time="
    for /f "tokens=1-4 delims=/ " %%a in ('date /t') do set "backup_date=%%a%%b%%c"
    for /f "tokens=1-2 delims=: " %%a in ('time /t') do set "backup_time=%%a%%b"
    copy "%BRIDGE_FILE%" "%BRIDGE_FILE%.backup.!backup_date!_!backup_time!" >nul
    echo ℹ️  Created backup of esp32_stream_bridge.py
)

REM Update config.json using PowerShell
if exist "%CONFIG_FILE%" (
    powershell -Command "
        $config = Get-Content '%CONFIG_FILE%' | ConvertFrom-Json;
        $config.esp32.ip_address = '%new_ip%';
        $config.esp32.endpoints.stream = 'http://%new_ip%:81/stream';
        $config.esp32.endpoints.capture = 'http://%new_ip%/capture';
        $config.esp32.endpoints.motion_alert = 'http://%new_ip%/motion_alert';
        $config.esp32.endpoints.motion_response = 'http://%new_ip%/motion_response';
        $config | ConvertTo-Json -Depth 10 | Set-Content '%CONFIG_FILE%'
    " >nul 2>&1
    
    if !errorlevel! == 0 (
        echo ✅ Updated config.json with ESP32 IP: %new_ip%
    ) else (
        REM Fallback to simple text replacement
        powershell -Command "(Get-Content '%CONFIG_FILE%') -replace '%old_ip%', '%new_ip%' | Set-Content '%CONFIG_FILE%'" >nul
        echo ✅ Updated config.json using text replacement
    )
)

REM Update ESP32 bridge file
if exist "%BRIDGE_FILE%" (
    powershell -Command "(Get-Content '%BRIDGE_FILE%') -replace \"'ip': '%old_ip%'\", \"'ip': '%new_ip%'\" | Set-Content '%BRIDGE_FILE%'" >nul
    powershell -Command "(Get-Content '%BRIDGE_FILE%') -replace \"`\"ip`\": `\"%old_ip%`\"\", \"`\"ip`\": `\"%new_ip%`\"\" | Set-Content '%BRIDGE_FILE%'" >nul
    echo ✅ Updated esp32_stream_bridge.py
)

REM Update network settings in config if WiFi SSID was provided
if defined NEW_SSID if exist "%CONFIG_FILE%" (
    powershell -Command "
        $config = Get-Content '%CONFIG_FILE%' | ConvertFrom-Json;
        $config.network_settings.wifi_ssid = '%NEW_SSID%';
        $config | ConvertTo-Json -Depth 10 | Set-Content '%CONFIG_FILE%'
    " >nul 2>&1
    
    if !errorlevel! == 0 (
        echo ✅ Updated WiFi SSID in configuration: %NEW_SSID%
    )
)

goto :eof
