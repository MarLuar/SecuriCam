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
    private TextInputEditText editAttendanceServerUrl;
    private Switch switchTelegramEnabled;
    private Switch switchRebootAfterWifi;
    private Spinner spinnerAutoStopTimer;
    private Button buttonSave;
    private Button buttonTestConnection;
    private Button buttonTestAttendanceServer;
    private Button buttonResetAttendanceServer;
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
        editAttendanceServerUrl = findViewById(R.id.editAttendanceServerUrl);
        switchTelegramEnabled = findViewById(R.id.switchTelegramEnabled);
        switchRebootAfterWifi = findViewById(R.id.switchRebootAfterWifi);
        spinnerAutoStopTimer = findViewById(R.id.spinnerAutoStopTimer);
        buttonSave = findViewById(R.id.buttonSave);
        buttonTestConnection = findViewById(R.id.buttonTestConnection);
        buttonTestAttendanceServer = findViewById(R.id.buttonTestAttendanceServer);
        buttonResetAttendanceServer = findViewById(R.id.buttonResetAttendanceServer);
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
        buttonTestAttendanceServer.setOnClickListener(v -> testAttendanceServer());
        buttonResetAttendanceServer.setOnClickListener(v -> resetAttendanceServer());
        buttonUpdateEsp32.setOnClickListener(v -> updateEsp32Settings());
        
        // Note: Camera Settings button can be added to the layout later
        // For now, camera settings can be accessed via the web interface or future menu option
    }
    
    private void loadSettings() {
        SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
        
        // Load basic settings from local storage first
        editEsp32Ip.setText(prefs.getString("esp32_ip", "10.210.171.192"));
        editWifiSsid.setText(prefs.getString("wifi_ssid", ""));
        editWifiPassword.setText(prefs.getString("wifi_password", ""));
        editOwnerNumber.setText(prefs.getString("owner_number", "+1234567890"));
        editPoliceNumber.setText(prefs.getString("police_number", "+0987654321"));
        editOwnerTelegramChatId.setText(prefs.getString("owner_telegram_chat_id", ""));
        editPoliceTelegramChatId.setText(prefs.getString("police_telegram_chat_id", ""));
        editAttendanceServerUrl.setText(prefs.getString("attendance_server_url", "http://192.168.0.100:5003"));
        switchTelegramEnabled.setChecked(prefs.getBoolean("telegram_enabled", true));
        switchRebootAfterWifi.setChecked(prefs.getBoolean("reboot_after_wifi", false));
        
        // Load auto-stop timer setting
        int autoStopTimerSeconds = prefs.getInt("auto_stop_timer_seconds", 120); // Default to 2 minutes
        int spinnerPosition = getSpinnerPositionFromSeconds(autoStopTimerSeconds);
        spinnerAutoStopTimer.setSelection(spinnerPosition);
        
        // Now try to load current settings from ESP32 (this will override local settings with ESP32 values)
        String esp32Ip = editEsp32Ip.getText().toString().trim();
        if (isValidIpAddress(esp32Ip)) {
            loadSettingsFromEsp32(esp32Ip);
        }
    }
    
    private void saveSettings() {
        String esp32Ip = editEsp32Ip.getText().toString().trim();
        String wifiSsid = editWifiSsid.getText().toString().trim();
        String wifiPassword = editWifiPassword.getText().toString().trim();
        String ownerNumber = editOwnerNumber.getText().toString().trim();
        String policeNumber = editPoliceNumber.getText().toString().trim();
        String ownerTelegramChatId = editOwnerTelegramChatId.getText().toString().trim();
        String policeTelegramChatId = editPoliceTelegramChatId.getText().toString().trim();
        String attendanceServerUrl = editAttendanceServerUrl.getText().toString().trim();
        boolean telegramEnabled = switchTelegramEnabled.isChecked();
        boolean rebootAfterWifi = switchRebootAfterWifi.isChecked();
        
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
        editor.putString("attendance_server_url", attendanceServerUrl);
        editor.putBoolean("telegram_enabled", telegramEnabled);
        editor.putBoolean("reboot_after_wifi", rebootAfterWifi);
        
        // Save auto-stop timer setting
        int autoStopTimerSeconds = getSecondsFromSpinnerPosition(spinnerAutoStopTimer.getSelectedItemPosition());
        editor.putInt("auto_stop_timer_seconds", autoStopTimerSeconds);
        
        editor.apply();
        
        // Show local save success first including attendance server URL
        String confirmationMessage = "Settings saved locally";
        if (!attendanceServerUrl.isEmpty()) {
            confirmationMessage += "\n🎓 Attendance Server: " + attendanceServerUrl;
        }
        confirmationMessage += "\nUpdating ESP32...";
        Toast.makeText(this, confirmationMessage, Toast.LENGTH_LONG).show();
        
        // Update ESP32 with new Telegram settings
        updateTelegramSettingsOnEsp32(esp32Ip, ownerTelegramChatId, policeTelegramChatId, telegramEnabled);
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
    
    private void testAttendanceServer() {
        String attendanceServerUrl = editAttendanceServerUrl.getText().toString().trim();
        
        if (attendanceServerUrl.isEmpty()) {
            Toast.makeText(this, "Please enter attendance server URL first", Toast.LENGTH_SHORT).show();
            return;
        }
        
        // Check if URL looks wrong (common mistake: .0.2 instead of .0.100)
        if (attendanceServerUrl.contains("192.168.0.2")) {
            Toast.makeText(this, "⚠️ URL contains 192.168.0.2 - did you mean 192.168.0.100?", Toast.LENGTH_LONG).show();
        }
        
        // First save the URL before testing
        SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
        SharedPreferences.Editor editor = prefs.edit();
        editor.putString("attendance_server_url", attendanceServerUrl);
        editor.apply();
        
        // Test attendance server endpoints
        Toast.makeText(this, "🎓 Testing: " + attendanceServerUrl, Toast.LENGTH_SHORT).show();
        
        // Test main endpoints
        testAttendanceEndpoint(attendanceServerUrl, "/api/security/stats", "Stats endpoint");
        testAttendanceEndpoint(attendanceServerUrl, "/", "Root endpoint");
        testAttendanceEndpoint(attendanceServerUrl, "/health", "Health check");
    }
    
    private void resetAttendanceServer() {
        // Clear the attendance server URL field
        editAttendanceServerUrl.setText("");
        
        // Remove the attendance server URL from SharedPreferences
        SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
        SharedPreferences.Editor editor = prefs.edit();
        editor.remove("attendance_server_url");
        editor.apply();
        
        // Show confirmation
        Toast.makeText(this, "🎓 Attendance Server URL cleared!", Toast.LENGTH_SHORT).show();
    }
    
    private void testAttendanceEndpoint(String baseUrl, String endpoint, String description) {
        OkHttpClient client = new OkHttpClient();
        String fullUrl = baseUrl + endpoint;
        
        Request request = new Request.Builder()
                .url(fullUrl)
                .addHeader("X-API-Key", "esp32-security-system-api-key-2024")
                .build();
                
        client.newCall(request).enqueue(new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                runOnUiThread(() -> Toast.makeText(SettingsActivity.this, 
                    "🎓 " + description + " failed: " + e.getMessage(), Toast.LENGTH_LONG).show());
            }
            
            @Override
            public void onResponse(Call call, Response response) throws IOException {
                final String responseBody = response.body() != null ? response.body().string() : "No content";
                runOnUiThread(() -> {
                    if (response.isSuccessful()) {
                        String message = "🎓 " + description + " successful! (" + response.code() + ")";
                        if (endpoint.equals("/api/security/stats")) {
                            // Show some stats info if available
                            String preview = responseBody.length() > 100 ? 
                                responseBody.substring(0, 100) + "..." : responseBody;
                            message += "\nResponse: " + preview;
                        }
                        Toast.makeText(SettingsActivity.this, message, Toast.LENGTH_LONG).show();
                    } else {
                        Toast.makeText(SettingsActivity.this, 
                            "🎓 " + description + " failed: HTTP " + response.code(), Toast.LENGTH_LONG).show();
                    }
                });
                response.close();
            }
        });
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
        String esp32Ip = editEsp32Ip.getText().toString().trim();
        String wifiSsid = editWifiSsid.getText().toString().trim();
        String wifiPassword = editWifiPassword.getText().toString().trim();
        String ownerNumber = editOwnerNumber.getText().toString().trim();
        String policeNumber = editPoliceNumber.getText().toString().trim();
        String ownerTelegramChatId = editOwnerTelegramChatId.getText().toString().trim();
        String policeTelegramChatId = editPoliceTelegramChatId.getText().toString().trim();
        boolean telegramEnabled = switchTelegramEnabled.isChecked();
        
        if (!isValidIpAddress(esp32Ip)) {
            Toast.makeText(this, "Please enter a valid IP address", Toast.LENGTH_SHORT).show();
            return;
        }
        
        try {
            // Get the auto-stop timer setting from SharedPreferences
            SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
            int autoStopTimerSeconds = prefs.getInt("auto_stop_timer_seconds", 120); // Default to 2 minutes
            
            JSONObject settings = new JSONObject();
            settings.put("wifi_ssid", wifiSsid);
            settings.put("wifi_password", wifiPassword);
            settings.put("owner_number", ownerNumber);
            settings.put("police_number", policeNumber);
            settings.put("owner_telegram_chat_id", ownerTelegramChatId);
            settings.put("police_telegram_chat_id", policeTelegramChatId);
            settings.put("telegram_enabled", telegramEnabled);
            settings.put("auto_stop_timer_seconds", autoStopTimerSeconds);
            
            MediaType JSON = MediaType.parse("application/json; charset=utf-8");
            RequestBody body = RequestBody.create(JSON, settings.toString());
            
            OkHttpClient client = new OkHttpClient();
            Request request = new Request.Builder()
                    .url("http://" + esp32Ip + "/settings")
                    .post(body)
                    .build();
                    
            client.newCall(request).enqueue(new Callback() {
                @Override
                public void onFailure(Call call, IOException e) {
                    runOnUiThread(() -> Toast.makeText(SettingsActivity.this, 
                        "Failed to update ESP32: " + e.getMessage(), Toast.LENGTH_SHORT).show());
                }
                
                @Override
                public void onResponse(Call call, Response response) throws IOException {
                    runOnUiThread(() -> {
                        if (response.isSuccessful()) {
                            Toast.makeText(SettingsActivity.this, 
                                "ESP32 settings updated successfully!", Toast.LENGTH_SHORT).show();
                        } else {
                            Toast.makeText(SettingsActivity.this, 
                                "Failed to update ESP32: HTTP " + response.code(), Toast.LENGTH_SHORT).show();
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
    
    private void loadSettingsFromEsp32(String esp32Ip) {
        OkHttpClient client = new OkHttpClient();
        Request request = new Request.Builder()
                .url("http://" + esp32Ip + "/settings")
                .get()
                .build();
                
        client.newCall(request).enqueue(new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                runOnUiThread(() -> {
                    // Silent failure - just use local settings if ESP32 is not reachable
                    // Toast.makeText(SettingsActivity.this, "Could not load settings from ESP32: " + e.getMessage(), Toast.LENGTH_SHORT).show();
                });
            }
            
            @Override
            public void onResponse(Call call, Response response) throws IOException {
                if (response.isSuccessful() && response.body() != null) {
                    try {
                        String responseBody = response.body().string();
                        JSONObject settings = new JSONObject(responseBody);
                        
                        runOnUiThread(() -> {
                            try {
                                // Update UI with ESP32 settings
                                if (settings.has("owner_telegram_chat_id")) {
                                    editOwnerTelegramChatId.setText(settings.getString("owner_telegram_chat_id"));
                                }
                                if (settings.has("police_telegram_chat_id")) {
                                    editPoliceTelegramChatId.setText(settings.getString("police_telegram_chat_id"));
                                }
                                if (settings.has("telegram_enabled")) {
                                    switchTelegramEnabled.setChecked(settings.getBoolean("telegram_enabled"));
                                }
                                
                                // Also update local storage with ESP32 values
                                SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
                                SharedPreferences.Editor editor = prefs.edit();
                                
                                if (settings.has("owner_telegram_chat_id")) {
                                    editor.putString("owner_telegram_chat_id", settings.getString("owner_telegram_chat_id"));
                                }
                                if (settings.has("police_telegram_chat_id")) {
                                    editor.putString("police_telegram_chat_id", settings.getString("police_telegram_chat_id"));
                                }
                                if (settings.has("telegram_enabled")) {
                                    editor.putBoolean("telegram_enabled", settings.getBoolean("telegram_enabled"));
                                }
                                
                                editor.apply();
                                
                                Toast.makeText(SettingsActivity.this, "Settings loaded from ESP32!", Toast.LENGTH_SHORT).show();
                            } catch (Exception e) {
                                Toast.makeText(SettingsActivity.this, "Error parsing ESP32 settings: " + e.getMessage(), Toast.LENGTH_SHORT).show();
                            }
                        });
                    } catch (Exception e) {
                        runOnUiThread(() -> Toast.makeText(SettingsActivity.this, "Error parsing ESP32 response: " + e.getMessage(), Toast.LENGTH_SHORT).show());
                    }
                } else {
                    runOnUiThread(() -> {
                        // Silent failure for non-successful responses
                        // Toast.makeText(SettingsActivity.this, "Could not load settings from ESP32: HTTP " + response.code(), Toast.LENGTH_SHORT).show();
                    });
                }
                response.close();
            }
        });
    }
    
    private void updateTelegramSettingsOnEsp32(String esp32Ip, String ownerTelegramChatId, String policeTelegramChatId, boolean telegramEnabled) {
        try {
            JSONObject settings = new JSONObject();
            settings.put("owner_telegram_chat_id", ownerTelegramChatId);
            settings.put("police_telegram_chat_id", policeTelegramChatId);
            settings.put("telegram_enabled", telegramEnabled);
            
            MediaType JSON = MediaType.parse("application/json; charset=utf-8");
            RequestBody body = RequestBody.create(JSON, settings.toString());
            
            OkHttpClient client = new OkHttpClient();
            Request request = new Request.Builder()
                    .url("http://" + esp32Ip + "/settings")
                    .post(body)
                    .build();
                    
            client.newCall(request).enqueue(new Callback() {
                @Override
                public void onFailure(Call call, IOException e) {
                    runOnUiThread(() -> {
                        Toast.makeText(SettingsActivity.this, 
                            "❌ Failed to connect to ESP32: " + e.getMessage(), Toast.LENGTH_LONG).show();
                        // Log more details
                        android.util.Log.e("ESP32Settings", "Network error: " + e.getMessage(), e);
                    });
                }
                
                @Override
                public void onResponse(Call call, Response response) throws IOException {
                    final String responseBody = response.body() != null ? response.body().string() : "No content";
                    runOnUiThread(() -> {
                        if (response.isSuccessful()) {
                            Toast.makeText(SettingsActivity.this, 
                                "✅ ESP32 settings updated successfully!", Toast.LENGTH_SHORT).show();
                            android.util.Log.d("ESP32Settings", "Settings update successful: " + responseBody);
                        } else {
                            Toast.makeText(SettingsActivity.this, 
                                "❌ ESP32 rejected settings: HTTP " + response.code() + ": " + responseBody, Toast.LENGTH_LONG).show();
                            android.util.Log.e("ESP32Settings", "HTTP " + response.code() + ": " + responseBody);
                        }
                    });
                    response.close();
                }
            });
        } catch (Exception e) {
            Toast.makeText(this, "Error updating Telegram settings: " + e.getMessage(), Toast.LENGTH_SHORT).show();
        }
    }
    
    @Deprecated
    private void updateTelegramChatIdOnEsp32(String esp32Ip, String telegramChatId) {
        // Legacy method - kept for compatibility but should use updateTelegramSettingsOnEsp32 instead
        try {
            JSONObject settings = new JSONObject();
            settings.put("telegram_chat_id", telegramChatId);
            
            MediaType JSON = MediaType.parse("application/json; charset=utf-8");
            RequestBody body = RequestBody.create(JSON, settings.toString());
            
            OkHttpClient client = new OkHttpClient();
            Request request = new Request.Builder()
                    .url("http://" + esp32Ip + "/settings")
                    .post(body)
                    .build();
                    
            client.newCall(request).enqueue(new Callback() {
                @Override
                public void onFailure(Call call, IOException e) {
                    runOnUiThread(() -> Toast.makeText(SettingsActivity.this, 
                        "Failed to update Telegram settings: " + e.getMessage(), Toast.LENGTH_SHORT).show());
                }
                
                @Override
                public void onResponse(Call call, Response response) throws IOException {
                    runOnUiThread(() -> {
                        if (response.isSuccessful()) {
                            Toast.makeText(SettingsActivity.this, 
                                "Telegram Chat ID updated on ESP32!", Toast.LENGTH_SHORT).show();
                        } else {
                            Toast.makeText(SettingsActivity.this, 
                                "Failed to update Telegram settings: HTTP " + response.code(), Toast.LENGTH_SHORT).show();
                        }
                    });
                    response.close();
                }
            });
        } catch (Exception e) {
            Toast.makeText(this, "Error updating Telegram settings: " + e.getMessage(), Toast.LENGTH_SHORT).show();
        }
    }
}
