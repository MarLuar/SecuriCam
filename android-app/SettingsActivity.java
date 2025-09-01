package com.security.esp32cam;

import android.content.SharedPreferences;
import android.content.Intent;
import android.os.Bundle;
import android.widget.Button;
import android.widget.Switch;
import android.widget.Spinner;
import android.widget.ArrayAdapter;
import android.widget.Toast;
import androidx.appcompat.app.AppCompatActivity;
import com.google.android.material.textfield.TextInputEditText;
import okhttp3.*;
import org.json.JSONObject;
import java.io.IOException;

public class SettingsActivity extends AppCompatActivity {
    
    private TextInputEditText editEsp32Ip;
    private TextInputEditText editWifiSsid;
    private TextInputEditText editWifiPassword;
    private TextInputEditText editOwnerNumber;
    private TextInputEditText editPoliceNumber;
    private TextInputEditText editOwnerTelegramChatId;
    private TextInputEditText editPoliceTelegramChatId;
    private Switch switchRebootAfterWifi;
    private Switch switchTelegramEnabled;
    private Spinner spinnerAutoStopTimer;
    private Button buttonSave;
    private Button buttonTestConnection;
    private Button buttonUpdateEsp32;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_settings);
        
        // Initialize views
        initializeViews();
        
        // Set up click listeners
        setupClickListeners();
        
        // Load saved settings
        loadSettings();
    }
    
    private void initializeViews() {
        editEsp32Ip = findViewById(R.id.editEsp32Ip);
        editWifiSsid = findViewById(R.id.editWifiSsid);
        editWifiPassword = findViewById(R.id.editWifiPassword);
        editOwnerNumber = findViewById(R.id.editOwnerNumber);
        editPoliceNumber = findViewById(R.id.editPoliceNumber);
        editOwnerTelegramChatId = findViewById(R.id.editOwnerTelegramChatId);
        editPoliceTelegramChatId = findViewById(R.id.editPoliceTelegramChatId);
        switchRebootAfterWifi = findViewById(R.id.switchRebootAfterWifi);
        switchTelegramEnabled = findViewById(R.id.switchTelegramEnabled);
        spinnerAutoStopTimer = findViewById(R.id.spinnerAutoStopTimer);
        buttonSave = findViewById(R.id.buttonSave);
        buttonTestConnection = findViewById(R.id.buttonTestConnection);
        buttonUpdateEsp32 = findViewById(R.id.buttonUpdateEsp32);
        
        // Set up auto-stop timer spinner
        setupAutoStopTimerSpinner();
    }
    
    private void setupAutoStopTimerSpinner() {
        String[] timerOptions = {"30 seconds", "1 minute", "2 minutes", "3 minutes", "4 minutes", "5 minutes"};
        ArrayAdapter<String> adapter = new ArrayAdapter<>(this, android.R.layout.simple_spinner_item, timerOptions);
        adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        spinnerAutoStopTimer.setAdapter(adapter);
    }
    
    private void setupClickListeners() {
        buttonSave.setOnClickListener(v -> saveSettings());
        buttonTestConnection.setOnClickListener(v -> testConnection());
        buttonUpdateEsp32.setOnClickListener(v -> updateEsp32Settings());
        
        // Note: Camera Settings button can be added to the layout later
        // For now, camera settings can be accessed via the web interface or future menu option
    }
    
    private void loadSettings() {
        SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
        
        editEsp32Ip.setText(prefs.getString("esp32_ip", "172.20.10.2"));
        editWifiSsid.setText(prefs.getString("wifi_ssid", ""));
        editWifiPassword.setText(prefs.getString("wifi_password", ""));
        editOwnerNumber.setText(prefs.getString("owner_number", "+1234567890"));
        editPoliceNumber.setText(prefs.getString("police_number", "+0987654321"));
        editOwnerTelegramChatId.setText(prefs.getString("owner_telegram_chat_id", ""));
        editPoliceTelegramChatId.setText(prefs.getString("police_telegram_chat_id", ""));
        switchRebootAfterWifi.setChecked(prefs.getBoolean("reboot_after_wifi", false));
        switchTelegramEnabled.setChecked(prefs.getBoolean("telegram_enabled", true));
        
        // Load auto-stop timer setting
        int autoStopTimerSeconds = prefs.getInt("auto_stop_timer_seconds", 120); // Default to 2 minutes
        int spinnerPosition = getSpinnerPositionFromSeconds(autoStopTimerSeconds);
        spinnerAutoStopTimer.setSelection(spinnerPosition);
    }
    
    private void saveSettings() {
        String esp32Ip = editEsp32Ip.getText().toString().trim();
        String wifiSsid = editWifiSsid.getText().toString().trim();
        String wifiPassword = editWifiPassword.getText().toString().trim();
        String ownerNumber = editOwnerNumber.getText().toString().trim();
        String policeNumber = editPoliceNumber.getText().toString().trim();
        String ownerTelegramChatId = editOwnerTelegramChatId.getText().toString().trim();
        String policeTelegramChatId = editPoliceTelegramChatId.getText().toString().trim();
        boolean rebootAfterWifi = switchRebootAfterWifi.isChecked();
        boolean telegramEnabled = switchTelegramEnabled.isChecked();
        
        // Validate IP address format
        if (!isValidIpAddress(esp32Ip)) {
            Toast.makeText(this, "Please enter a valid IP address", Toast.LENGTH_SHORT).show();
            return;
        }
        
        SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
        SharedPreferences.Editor editor = prefs.edit();
        
        editor.putString("esp32_ip", esp32Ip);
        editor.putString("wifi_ssid", wifiSsid);
        editor.putString("wifi_password", wifiPassword);
        editor.putString("owner_number", ownerNumber);
        editor.putString("police_number", policeNumber);
        editor.putString("owner_telegram_chat_id", ownerTelegramChatId);
        editor.putString("police_telegram_chat_id", policeTelegramChatId);
        editor.putBoolean("reboot_after_wifi", rebootAfterWifi);
        editor.putBoolean("telegram_enabled", telegramEnabled);
        
        // Save auto-stop timer setting
        int autoStopTimerSeconds = getSecondsFromSpinnerPosition(spinnerAutoStopTimer.getSelectedItemPosition());
        editor.putInt("auto_stop_timer_seconds", autoStopTimerSeconds);
        
        editor.apply();
        
        Toast.makeText(this, "Settings saved successfully!", Toast.LENGTH_SHORT).show();
    }
    
    private void testConnection() {
        String esp32Ip = editEsp32Ip.getText().toString().trim();
        
        if (!isValidIpAddress(esp32Ip)) {
            Toast.makeText(this, "Please enter a valid IP address", Toast.LENGTH_SHORT).show();
            return;
        }
        
        // Test multiple endpoints including the working port 81 stream
        Toast.makeText(this, "Testing ESP32 endpoints...", Toast.LENGTH_SHORT).show();
        testEndpoint(esp32Ip + ":81", "/stream", "Port 81 Live Stream ⭐");
        testEndpoint(esp32Ip, "/capture", "Capture endpoint");
        testEndpoint(esp32Ip, "/stream", "Stream endpoint");
        testEndpoint(esp32Ip, "/cam-hi.jpg", "High-res image");
        testEndpoint(esp32Ip, "/cam-lo.jpg", "Low-res image");
        testEndpoint(esp32Ip, "/cam", "Cam endpoint");
        testEndpoint(esp32Ip, "/mjpeg", "MJPEG stream");
        testEndpoint(esp32Ip, "/video", "Video stream");
        testEndpoint(esp32Ip, "/live", "Live stream");
        testEndpoint(esp32Ip, "/feed", "Camera feed");
        testEndpoint(esp32Ip, "/", "Root page");
    }
    
    private void testEndpoint(String ip, String endpoint, String description) {
        OkHttpClient client = new OkHttpClient();
        Request request = new Request.Builder()
                .url("http://" + ip + endpoint)
                .build();
                
        client.newCall(request).enqueue(new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                runOnUiThread(() -> Toast.makeText(SettingsActivity.this, 
                    description + " failed: " + e.getMessage(), Toast.LENGTH_SHORT).show());
            }
            
            @Override
            public void onResponse(Call call, Response response) throws IOException {
                final String responseBody = response.body() != null ? response.body().string() : "No content";
                runOnUiThread(() -> {
                    if (response.isSuccessful()) {
                        Toast.makeText(SettingsActivity.this, 
                            description + " successful! (" + response.code() + ")", Toast.LENGTH_SHORT).show();
                        if (endpoint.equals("/status")) {
                            // Display ESP32 status info
                            Toast.makeText(SettingsActivity.this, 
                                "ESP32 Status: " + responseBody.substring(0, Math.min(100, responseBody.length())), 
                                Toast.LENGTH_LONG).show();
                        }
                    } else {
                        Toast.makeText(SettingsActivity.this, 
                            description + " failed: HTTP " + response.code(), Toast.LENGTH_SHORT).show();
                    }
                });
                response.close();
            }
        });
    }
    
    private void updateEsp32Settings() {
        // FORCE FRESH READ FROM UI FIELDS - NO CACHING!
        System.out.println("🔧 ANDROID FIX: Force reading fresh values from UI fields...");
        
        // Verify UI elements are not null before reading
        if (editEsp32Ip == null) {
            Toast.makeText(this, "ERROR: ESP32 IP field not found!", Toast.LENGTH_LONG).show();
            return;
        }
        if (editOwnerTelegramChatId == null) {
            Toast.makeText(this, "ERROR: Owner Telegram Chat ID field not found!", Toast.LENGTH_LONG).show();
            return;
        }
        if (editPoliceTelegramChatId == null) {
            Toast.makeText(this, "ERROR: Police Telegram Chat ID field not found!", Toast.LENGTH_LONG).show();
            return;
        }
        if (switchTelegramEnabled == null) {
            Toast.makeText(this, "ERROR: Telegram Enabled switch not found!", Toast.LENGTH_LONG).show();
            return;
        }
        
        // Force fresh read from UI fields (no cached values)
        String esp32Ip = editEsp32Ip.getText().toString().trim();
        String wifiSsid = editWifiSsid.getText().toString().trim();
        String wifiPassword = editWifiPassword.getText().toString().trim();
        String ownerNumber = editOwnerNumber.getText().toString().trim();
        String policeNumber = editPoliceNumber.getText().toString().trim();
        
        // CRITICAL: Read Telegram chat IDs directly from UI with extra verification
        String ownerTelegramChatId = "";
        String policeTelegramChatId = "";
        
        if (editOwnerTelegramChatId.getText() != null) {
            ownerTelegramChatId = editOwnerTelegramChatId.getText().toString().trim();
        }
        if (editPoliceTelegramChatId.getText() != null) {
            policeTelegramChatId = editPoliceTelegramChatId.getText().toString().trim();
        }
        
        boolean telegramEnabled = switchTelegramEnabled.isChecked();
        
        // COMPREHENSIVE UI FIELD DEBUGGING
        System.out.println("🔍 ANDROID DEBUG: Reading values from UI fields:");
        System.out.println("   ESP32 IP field: '" + esp32Ip + "'");
        System.out.println("   WiFi SSID field: '" + wifiSsid + "'");
        System.out.println("   WiFi Password field: '" + (wifiPassword.isEmpty() ? "<empty>" : "<" + wifiPassword.length() + " chars>") + "'");
        System.out.println("   Owner Number field: '" + ownerNumber + "'");
        System.out.println("   Police Number field: '" + policeNumber + "'");
        System.out.println("   Owner Telegram Chat ID field: '" + ownerTelegramChatId + "'");
        System.out.println("   Police Telegram Chat ID field: '" + policeTelegramChatId + "'");
        System.out.println("   Telegram Enabled switch: " + telegramEnabled);
        
        // Check if UI fields are null (potential findViewById issue)
        System.out.println("🔍 ANDROID DEBUG: UI element null checks:");
        System.out.println("   editOwnerTelegramChatId is null: " + (editOwnerTelegramChatId == null));
        System.out.println("   editPoliceTelegramChatId is null: " + (editPoliceTelegramChatId == null));
        System.out.println("   switchTelegramEnabled is null: " + (switchTelegramEnabled == null));
        
        // Debug logging
        System.out.println("DEBUG: ESP32 IP: " + esp32Ip);
        System.out.println("DEBUG: Owner Telegram Chat ID: '" + ownerTelegramChatId + "'");
        System.out.println("DEBUG: Police Telegram Chat ID: '" + policeTelegramChatId + "'");
        System.out.println("DEBUG: Telegram Enabled: " + telegramEnabled);
        
        if (!isValidIpAddress(esp32Ip)) {
            Toast.makeText(this, "Please enter a valid IP address", Toast.LENGTH_SHORT).show();
            return;
        }
        
        // First, test basic connectivity to ESP32
        System.out.println("DEBUG: Testing basic connectivity to ESP32...");
        testBasicConnectivity(esp32Ip, () -> {
            // If connectivity test passes, proceed with sending settings
            System.out.println("DEBUG: Connectivity test passed, proceeding with settings update...");
            sendSettingsToEsp32(esp32Ip, ownerTelegramChatId, policeTelegramChatId, telegramEnabled, ownerNumber, policeNumber, wifiSsid, wifiPassword);
        }, () -> {
            // If connectivity test fails
            System.out.println("DEBUG: Connectivity test failed");
            runOnUiThread(() -> Toast.makeText(SettingsActivity.this, 
                "Cannot reach ESP32 at " + esp32Ip + ". Check IP address and network connection.", Toast.LENGTH_LONG).show());
        });
    }
    
    private void testBasicConnectivity(String esp32Ip, Runnable onSuccess, Runnable onFailure) {
        OkHttpClient client = new OkHttpClient();
        Request request = new Request.Builder()
                .url("http://" + esp32Ip + "/status")
                .build();
                
        client.newCall(request).enqueue(new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                System.out.println("ERROR: Basic connectivity test failed: " + e.getMessage());
                onFailure.run();
            }
            
            @Override
            public void onResponse(Call call, Response response) throws IOException {
                System.out.println("DEBUG: Basic connectivity test - Response code: " + response.code());
                response.close();
                if (response.isSuccessful()) {
                    onSuccess.run();
                } else {
                    onFailure.run();
                }
            }
        });
    }
    
    private void sendSettingsToEsp32(String esp32Ip, String ownerTelegramChatId, String policeTelegramChatId, boolean telegramEnabled, String ownerNumber, String policeNumber, String wifiSsid, String wifiPassword) {
        try {
            // Get the auto-stop timer setting from SharedPreferences
            SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
            int autoStopTimerSeconds = prefs.getInt("auto_stop_timer_seconds", 120); // Default to 2 minutes
            
            // DETAILED VALUE DEBUGGING
            System.out.println("🔍 ANDROID DEBUG: Values being put into JSON:");
            System.out.println("   wifi_ssid: '" + wifiSsid + "'");
            System.out.println("   wifi_password: '" + (wifiPassword.isEmpty() ? "<empty>" : "<redacted-" + wifiPassword.length() + "-chars>") + "'");
            System.out.println("   owner_number: '" + ownerNumber + "'");
            System.out.println("   police_number: '" + policeNumber + "'");
            System.out.println("   owner_telegram_chat_id: '" + ownerTelegramChatId + "'");
            System.out.println("   police_telegram_chat_id: '" + policeTelegramChatId + "'");
            System.out.println("   telegram_enabled: " + telegramEnabled);
            System.out.println("   auto_stop_timer_seconds: " + autoStopTimerSeconds);
            
            JSONObject settings = new JSONObject();
            settings.put("wifi_ssid", wifiSsid);
            settings.put("wifi_password", wifiPassword);
            settings.put("owner_number", ownerNumber);
            settings.put("police_number", policeNumber);
            settings.put("owner_telegram_chat_id", ownerTelegramChatId);
            settings.put("police_telegram_chat_id", policeTelegramChatId);
            settings.put("telegram_enabled", telegramEnabled);
            settings.put("auto_stop_timer_seconds", autoStopTimerSeconds);
            
            String jsonString = settings.toString();
            String targetUrl = "http://" + esp32Ip + "/settings";
            
            // Debug logging
            System.out.println("DEBUG: Target URL: " + targetUrl);
            System.out.println("DEBUG: JSON being sent: " + jsonString);
            
            MediaType JSON = MediaType.parse("application/json; charset=utf-8");
            RequestBody body = RequestBody.create(JSON, jsonString);
            
            OkHttpClient client = new OkHttpClient();
            Request request = new Request.Builder()
                    .url(targetUrl)
                    .post(body)
                    .build();
                    
            System.out.println("DEBUG: About to send HTTP request...");
                    
            client.newCall(request).enqueue(new Callback() {
                @Override
                public void onFailure(Call call, IOException e) {
                    System.out.println("ERROR: HTTP request failed - " + e.getClass().getSimpleName() + ": " + e.getMessage());
                    e.printStackTrace();
                    runOnUiThread(() -> {
                        Toast.makeText(SettingsActivity.this, 
                            "Failed to update ESP32: " + e.getMessage(), Toast.LENGTH_LONG).show();
                        // Show more details in a second toast
                        Toast.makeText(SettingsActivity.this, 
                            "Error type: " + e.getClass().getSimpleName(), Toast.LENGTH_LONG).show();
                    });
                }
                
                @Override
                public void onResponse(Call call, Response response) throws IOException {
                    System.out.println("DEBUG: Received HTTP response - Code: " + response.code());
                    System.out.println("DEBUG: Response headers: " + response.headers().toString());
                    
                    String responseBody = "";
                    if (response.body() != null) {
                        responseBody = response.body().string();
                        System.out.println("DEBUG: Response body: " + responseBody);
                    }
                    
                    final String finalResponseBody = responseBody;
                    runOnUiThread(() -> {
                        if (response.isSuccessful()) {
                            Toast.makeText(SettingsActivity.this, 
                                "ESP32 settings updated successfully!", Toast.LENGTH_SHORT).show();
                            // Show response details
                            if (!finalResponseBody.isEmpty()) {
                                Toast.makeText(SettingsActivity.this, 
                                    "Response: " + finalResponseBody, Toast.LENGTH_LONG).show();
                            }
                        } else {
                            Toast.makeText(SettingsActivity.this, 
                                "Failed to update ESP32: HTTP " + response.code(), Toast.LENGTH_LONG).show();
                            if (!finalResponseBody.isEmpty()) {
                                Toast.makeText(SettingsActivity.this, 
                                    "Error response: " + finalResponseBody, Toast.LENGTH_LONG).show();
                            }
                        }
                    });
                    response.close();
                }
            });
        } catch (Exception e) {
            Toast.makeText(this, "Error: " + e.getMessage(), Toast.LENGTH_SHORT).show();
        }
    }
    
    /**
     * Convert seconds to spinner position
     * @param seconds The auto-stop timer duration in seconds
     * @return The corresponding spinner position
     */
    private int getSpinnerPositionFromSeconds(int seconds) {
        switch (seconds) {
            case 30: return 0;    // 30 seconds
            case 60: return 1;    // 1 minute
            case 120: return 2;   // 2 minutes
            case 180: return 3;   // 3 minutes
            case 240: return 4;   // 4 minutes
            case 300: return 5;   // 5 minutes
            default: return 2;    // Default to 2 minutes
        }
    }
    
    /**
     * Convert spinner position to seconds
     * @param position The selected spinner position
     * @return The corresponding duration in seconds
     */
    private int getSecondsFromSpinnerPosition(int position) {
        switch (position) {
            case 0: return 30;    // 30 seconds
            case 1: return 60;    // 1 minute
            case 2: return 120;   // 2 minutes
            case 3: return 180;   // 3 minutes
            case 4: return 240;   // 4 minutes
            case 5: return 300;   // 5 minutes
            default: return 120;  // Default to 2 minutes
        }
    }
    
    private boolean isValidIpAddress(String ip) {
        if (ip == null || ip.isEmpty()) {
            return false;
        }
        
        String[] parts = ip.split("\\.");
        if (parts.length != 4) {
            return false;
        }
        
        try {
            for (String part : parts) {
                int num = Integer.parseInt(part);
                if (num < 0 || num > 255) {
                    return false;
                }
            }
        } catch (NumberFormatException e) {
            return false;
        }
        
        return true;
    }
}
