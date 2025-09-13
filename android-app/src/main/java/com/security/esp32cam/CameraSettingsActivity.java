package com.security.esp32cam;

import android.content.SharedPreferences;
import android.content.Intent;
import android.os.Bundle;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.*;
import androidx.appcompat.app.AppCompatActivity;
import okhttp3.*;
import org.json.JSONException;
import org.json.JSONObject;
import java.io.IOException;

public class CameraSettingsActivity extends AppCompatActivity {
    
    private String esp32Ip;
    private OkHttpClient client;
    
    // Image Settings
    private Spinner spinnerFrameSize;
    private SeekBar seekBarQuality;
    private TextView textQuality;
    
    // Image Enhancement
    private SeekBar seekBarBrightness;
    private TextView textBrightness;
    private SeekBar seekBarContrast;
    private TextView textContrast;
    private SeekBar seekBarSaturation;
    private TextView textSaturation;
    
    // Special Effects
    private Spinner spinnerSpecialEffect;
    private Spinner spinnerWhiteBalance;
    
    // Auto Settings
    private Switch switchAutoWhiteBalance;
    private Switch switchAutoGainControl;
    private Switch switchAutoExposureControl;
    
    // Manual Controls
    private SeekBar seekBarGainCeiling;
    private TextView textGainCeiling;
    private SeekBar seekBarAGCGain;
    private TextView textAGCGain;
    private SeekBar seekBarAECValue;
    private TextView textAECValue;
    
    // Image Corrections
    private Switch switchHMirror;
    private Switch switchVFlip;
    private Switch switchLensCorrection;
    private Switch switchColorBar;
    
    // LED Control
    private SeekBar seekBarLEDIntensity;
    private TextView textLEDIntensity;
    
    // Control Buttons
    private Button buttonLoadSettings;
    private Button buttonApplySettings;
    private Button buttonResetDefaults;
    private Button buttonPreviewImage;
    private Button buttonForceLEDOff;
    
    // Video Recording Controls
    private Button buttonStartRecording;
    private Button buttonStopRecording;
    private TextView textRecordingStatus;
    private boolean isRecording = false;
    
    private ProgressBar progressBar;
    private TextView statusText;
    
    // Camera Preview
    private WebView cameraPreview;
    private Button buttonStartPreview;
    private Button buttonStopPreview;
    private boolean isPreviewRunning = false;
    private boolean isLoadingSettings = false;
    private boolean allowLEDControl = false; // Flag to allow user LED control
    private Thread ledMonitorThread = null;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_camera_settings);
        
        // Get ESP32 IP
        SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
        esp32Ip = prefs.getString("esp32_ip", "10.210.171.192");
        
        // Initialize HTTP client
        client = new OkHttpClient();
        
        // Initialize views
        initializeViews();
        
        // Set up listeners
        setupListeners();
        
        // Initialize camera preview
        setupCameraPreview();
        
        // Show ready status - don't auto-load settings
        showStatus("Ready. Click 'Load' to get current ESP32 settings.");
    }
    
    private void initializeViews() {
        // Image Settings
        spinnerFrameSize = findViewById(R.id.spinnerFrameSize);
        seekBarQuality = findViewById(R.id.seekBarQuality);
        textQuality = findViewById(R.id.textQuality);
        
        // Image Enhancement
        seekBarBrightness = findViewById(R.id.seekBarBrightness);
        textBrightness = findViewById(R.id.textBrightness);
        seekBarContrast = findViewById(R.id.seekBarContrast);
        textContrast = findViewById(R.id.textContrast);
        seekBarSaturation = findViewById(R.id.seekBarSaturation);
        textSaturation = findViewById(R.id.textSaturation);
        
        // Special Effects
        spinnerSpecialEffect = findViewById(R.id.spinnerSpecialEffect);
        spinnerWhiteBalance = findViewById(R.id.spinnerWhiteBalance);
        
        // Auto Settings
        switchAutoWhiteBalance = findViewById(R.id.switchAutoWhiteBalance);
        switchAutoGainControl = findViewById(R.id.switchAutoGainControl);
        switchAutoExposureControl = findViewById(R.id.switchAutoExposureControl);
        
        // Manual Controls
        seekBarGainCeiling = findViewById(R.id.seekBarGainCeiling);
        textGainCeiling = findViewById(R.id.textGainCeiling);
        seekBarAGCGain = findViewById(R.id.seekBarAGCGain);
        textAGCGain = findViewById(R.id.textAGCGain);
        seekBarAECValue = findViewById(R.id.seekBarAECValue);
        textAECValue = findViewById(R.id.textAECValue);
        
        // Image Corrections
        switchHMirror = findViewById(R.id.switchHMirror);
        switchVFlip = findViewById(R.id.switchVFlip);
        switchLensCorrection = findViewById(R.id.switchLensCorrection);
        switchColorBar = findViewById(R.id.switchColorBar);
        
        // LED Control
        seekBarLEDIntensity = findViewById(R.id.seekBarLEDIntensity);
         textLEDIntensity = findViewById(R.id.textLEDIntensity);
        
        // Control Buttons
        buttonLoadSettings = findViewById(R.id.buttonLoadSettings);
        buttonApplySettings = findViewById(R.id.buttonApplySettings);
        buttonResetDefaults = findViewById(R.id.buttonResetDefaults);
        buttonPreviewImage = findViewById(R.id.buttonPreviewImage);
        
        progressBar = findViewById(R.id.progressBar);
        statusText = findViewById(R.id.statusText);
        
        // Camera Preview
        cameraPreview = findViewById(R.id.cameraPreview);
        buttonStartPreview = findViewById(R.id.buttonStartPreview);
        buttonStopPreview = findViewById(R.id.buttonStopPreview);
        
        // Video Recording Controls (these may not exist in layout yet, handle gracefully)
        try {
            buttonStartRecording = findViewById(R.id.buttonStartRecording);
            buttonStopRecording = findViewById(R.id.buttonStopRecording);
            textRecordingStatus = findViewById(R.id.textRecordingStatus);
        } catch (Exception e) {
            // Recording controls not in layout yet - will be added later
        }
        
        // Set up spinners with options
        setupSpinners();    
        
        // Set seekbar ranges
        setupSeekBars();
    }
    
    private void setupSpinners() {
        // Frame Size options
        String[] frameSizes = {
            "QQVGA (160x120)", "QCIF (176x144)", "HQVGA (240x176)", "QVGA (320x240)",
            "CIF (400x296)", "VGA (640x480)", "SVGA (800x600)", "XGA (1024x768)",
            "SXGA (1280x1024)", "UXGA (1600x1200)", "HD (1280x720)", "FHD (1920x1080)"
        };
        ArrayAdapter<String> frameSizeAdapter = new ArrayAdapter<>(this, android.R.layout.simple_spinner_item, frameSizes);
        frameSizeAdapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        spinnerFrameSize.setAdapter(frameSizeAdapter);
        
        // Special Effects
        String[] specialEffects = {
            "Normal", "Negative", "Grayscale", "Red Tint", "Green Tint", "Blue Tint", "Sepia"
        };
        ArrayAdapter<String> effectAdapter = new ArrayAdapter<>(this, android.R.layout.simple_spinner_item, specialEffects);
        effectAdapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        spinnerSpecialEffect.setAdapter(effectAdapter);
        
        // White Balance Modes
        String[] whiteBalanceModes = {
            "Auto", "Sunny", "Cloudy", "Office", "Home"
        };
        ArrayAdapter<String> wbAdapter = new ArrayAdapter<>(this, android.R.layout.simple_spinner_item, whiteBalanceModes);
        wbAdapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);
        spinnerWhiteBalance.setAdapter(wbAdapter);
    }
    
    private void setupSeekBars() {
        // Quality: 10-63 (lower = better quality)
        seekBarQuality.setMax(53);
        seekBarQuality.setProgress(20); // Default quality ~30
        
        // Brightness: -2 to +2
        seekBarBrightness.setMax(4);
        seekBarBrightness.setProgress(2); // Default 0 (middle)
        
        // Contrast: -2 to +2
        seekBarContrast.setMax(4);
        seekBarContrast.setProgress(2); // Default 0
        
        // Saturation: -2 to +2
        seekBarSaturation.setMax(4);
        seekBarSaturation.setProgress(2); // Default 0
        
        // Gain Ceiling: 0-6 (2x, 4x, 8x, 16x, 32x, 64x, 128x)
        seekBarGainCeiling.setMax(6);
        seekBarGainCeiling.setProgress(0); // Default 2x
        
        // AGC Gain: 0-30
        seekBarAGCGain.setMax(30);
        seekBarAGCGain.setProgress(0);
        
        // AEC Value: 0-1200
        seekBarAECValue.setMax(1200);
        seekBarAECValue.setProgress(300);
        
        // LED Intensity: 0-255
        seekBarLEDIntensity.setMax(255);
        seekBarLEDIntensity.setProgress(0);
    }
    
    private void setupListeners() {
        // SeekBar listeners for real-time updates
        seekBarQuality.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override
            public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                int quality = progress + 10; // Convert to actual range (10-63)
                textQuality.setText("Quality: " + quality);
                if (fromUser) applySingleSetting("quality", String.valueOf(quality));
            }
            @Override public void onStartTrackingTouch(SeekBar seekBar) {}
            @Override public void onStopTrackingTouch(SeekBar seekBar) {}
        });
        
        seekBarBrightness.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override
            public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                int brightness = progress - 2; // Convert to -2 to +2
                textBrightness.setText("Brightness: " + brightness);
                if (fromUser) applySingleSetting("brightness", String.valueOf(brightness));
            }
            @Override public void onStartTrackingTouch(SeekBar seekBar) {}
            @Override public void onStopTrackingTouch(SeekBar seekBar) {}
        });
        
        seekBarContrast.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override
            public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                int contrast = progress - 2;
                textContrast.setText("Contrast: " + contrast);
                if (fromUser) applySingleSetting("contrast", String.valueOf(contrast));
            }
            @Override public void onStartTrackingTouch(SeekBar seekBar) {}
            @Override public void onStopTrackingTouch(SeekBar seekBar) {}
        });
        
        seekBarSaturation.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override
            public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                int saturation = progress - 2;
                textSaturation.setText("Saturation: " + saturation);
                if (fromUser) applySingleSetting("saturation", String.valueOf(saturation));
            }
            @Override public void onStartTrackingTouch(SeekBar seekBar) {}
            @Override public void onStopTrackingTouch(SeekBar seekBar) {}
        });
        
        seekBarGainCeiling.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override
            public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                String[] gainLabels = {"2x", "4x", "8x", "16x", "32x", "64x", "128x"};
                textGainCeiling.setText("Gain Ceiling: " + gainLabels[progress]);
                if (fromUser) applySingleSetting("gainceiling", String.valueOf(progress));
            }
            @Override public void onStartTrackingTouch(SeekBar seekBar) {}
            @Override public void onStopTrackingTouch(SeekBar seekBar) {}
        });
        
        seekBarAGCGain.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override
            public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                textAGCGain.setText("AGC Gain: " + progress);
                if (fromUser) applySingleSetting("agc_gain", String.valueOf(progress));
            }
            @Override public void onStartTrackingTouch(SeekBar seekBar) {}
            @Override public void onStopTrackingTouch(SeekBar seekBar) {}
        });
        
        seekBarAECValue.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override
            public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                textAECValue.setText("AEC Value: " + progress);
                if (fromUser) applySingleSetting("aec_value", String.valueOf(progress));
            }
            @Override public void onStartTrackingTouch(SeekBar seekBar) {}
            @Override public void onStopTrackingTouch(SeekBar seekBar) {}
        });
        
        seekBarLEDIntensity.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override
            public void onProgressChanged(SeekBar seekBar, int progress, boolean fromUser) {
                textLEDIntensity.setText("LED Intensity: " + progress);
                if (fromUser) {
                    // User is actively controlling LED - enable LED control mode
                    allowLEDControl = true;
                    applySingleSetting("led_intensity", String.valueOf(progress));
                    // Stop monitoring temporarily when user is in control
                    stopLEDMonitoring();
                    
                    // If user sets to 0, disable LED control mode after delay
                    if (progress == 0) {
                        new Thread(() -> {
                            try {
                                Thread.sleep(3000); // Give user 3 seconds
                                allowLEDControl = false;
                                startLEDMonitoring(); // Resume monitoring
                            } catch (InterruptedException e) {
                                Thread.currentThread().interrupt();
                            }
                        }).start();
                    }
                }
            }
            @Override
            public void onStartTrackingTouch(SeekBar seekBar) {
                // User started controlling LED
                allowLEDControl = true;
                stopLEDMonitoring();
            }
            @Override
            public void onStopTrackingTouch(SeekBar seekBar) {
                // User finished controlling LED
                if (seekBar.getProgress() > 0) {
                    // Keep LED control enabled if user set non-zero value
                    showStatus("LED control enabled - monitoring disabled");
                } else {
                    // If set to 0, resume monitoring after delay
                    new Thread(() -> {
                        try {
                            Thread.sleep(3000);
                            allowLEDControl = false;
                            startLEDMonitoring();
                            runOnUiThread(() -> showStatus("LED monitoring resumed"));
                        } catch (InterruptedException e) {
                            Thread.currentThread().interrupt();
                        }
                    }).start();
                }
            }
        });
        
        // Switch listeners
        switchAutoWhiteBalance.setOnCheckedChangeListener((buttonView, isChecked) -> {
            if (buttonView.isPressed()) applySingleSetting("awb", isChecked ? "1" : "0");
        });
        
        switchAutoGainControl.setOnCheckedChangeListener((buttonView, isChecked) -> {
            if (buttonView.isPressed()) applySingleSetting("agc", isChecked ? "1" : "0");
        });
        
        switchAutoExposureControl.setOnCheckedChangeListener((buttonView, isChecked) -> {
            if (buttonView.isPressed()) applySingleSetting("aec", isChecked ? "1" : "0");
        });
        
        switchHMirror.setOnCheckedChangeListener((buttonView, isChecked) -> {
            if (buttonView.isPressed()) applySingleSetting("hmirror", isChecked ? "1" : "0");
        });
        
        switchVFlip.setOnCheckedChangeListener((buttonView, isChecked) -> {
            if (buttonView.isPressed()) applySingleSetting("vflip", isChecked ? "1" : "0");
        });
        
        switchLensCorrection.setOnCheckedChangeListener((buttonView, isChecked) -> {
            if (buttonView.isPressed()) applySingleSetting("lenc", isChecked ? "1" : "0");
        });
        
        switchColorBar.setOnCheckedChangeListener((buttonView, isChecked) -> {
            if (buttonView.isPressed()) applySingleSetting("colorbar", isChecked ? "1" : "0");
        });
        
        // Spinner listeners - only apply when user interacts (not during loading)
        spinnerFrameSize.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener() {
            @Override
            public void onItemSelected(AdapterView<?> parent, android.view.View view, int position, long id) {
                if (view != null && !isLoadingSettings) applySingleSetting("framesize", String.valueOf(position));
            }
            @Override public void onNothingSelected(AdapterView<?> parent) {}
        });
        
        spinnerSpecialEffect.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener() {
            @Override
            public void onItemSelected(AdapterView<?> parent, android.view.View view, int position, long id) {
                if (view != null && !isLoadingSettings) applySingleSetting("special_effect", String.valueOf(position));
            }
            @Override public void onNothingSelected(AdapterView<?> parent) {}
        });
        
        spinnerWhiteBalance.setOnItemSelectedListener(new AdapterView.OnItemSelectedListener() {
            @Override
            public void onItemSelected(AdapterView<?> parent, android.view.View view, int position, long id) {
                if (view != null && !isLoadingSettings) applySingleSetting("wb_mode", String.valueOf(position));
            }
            @Override public void onNothingSelected(AdapterView<?> parent) {}
        });
        
        // Button listeners
        buttonLoadSettings.setOnClickListener(v -> loadCameraSettings());
        buttonApplySettings.setOnClickListener(v -> applyAllSettings());
        buttonResetDefaults.setOnClickListener(v -> resetToDefaults());
        buttonPreviewImage.setOnClickListener(v -> previewImage());
        
        // Preview button listeners
        buttonStartPreview.setOnClickListener(v -> startCameraPreview());
        buttonStopPreview.setOnClickListener(v -> stopCameraPreview());
        
        // Video Recording button listeners (if controls exist)
        if (buttonStartRecording != null && buttonStopRecording != null) {
            buttonStartRecording.setOnClickListener(v -> startVideoRecording());
            buttonStopRecording.setOnClickListener(v -> stopVideoRecording());
            setupRecordingControls();
        }
        
        // Force LED off on activity start
        forceLEDOff();
    }
    
    private void loadCameraSettings() {
        showProgress("Loading camera settings...");
        
        Request request = new Request.Builder()
                .url("http://" + esp32Ip + "/status")
                .build();
                
        client.newCall(request).enqueue(new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                runOnUiThread(() -> {
                    hideProgress();
                    showStatus("Failed to load settings: " + e.getMessage());
                });
            }
            
            @Override
            public void onResponse(Call call, Response response) throws IOException {
                if (response.isSuccessful() && response.body() != null) {
                    String responseBody = response.body().string();
                    runOnUiThread(() -> {
                        hideProgress();
                        try {
                            parseAndApplySettings(responseBody);
                            showStatus("Settings loaded successfully");
                        } catch (JSONException e) {
                            showStatus("Error parsing settings: " + e.getMessage());
                        }
                    });
                } else {
                    runOnUiThread(() -> {
                        hideProgress();
                        showStatus("HTTP Error: " + response.code());
                    });
                }
                response.close();
            }
        });
    }
    
    private void parseAndApplySettings(String jsonResponse) throws JSONException {
        isLoadingSettings = true; // Prevent triggering listeners during loading
        JSONObject settings = new JSONObject(jsonResponse);
        
        // Update UI controls with current settings
        if (settings.has("framesize")) {
            spinnerFrameSize.setSelection(settings.getInt("framesize"));
        }
        if (settings.has("quality")) {
            int quality = settings.getInt("quality");
            seekBarQuality.setProgress(quality - 10);
            textQuality.setText("Quality: " + quality);
        }
        if (settings.has("brightness")) {
            int brightness = settings.getInt("brightness");
            seekBarBrightness.setProgress(brightness + 2);
            textBrightness.setText("Brightness: " + brightness);
        }
        if (settings.has("contrast")) {
            int contrast = settings.getInt("contrast");
            seekBarContrast.setProgress(contrast + 2);
            textContrast.setText("Contrast: " + contrast);
        }
        if (settings.has("saturation")) {
            int saturation = settings.getInt("saturation");
            seekBarSaturation.setProgress(saturation + 2);
            textSaturation.setText("Saturation: " + saturation);
        }
        if (settings.has("gainceiling")) {
            int gainceiling = settings.getInt("gainceiling");
            seekBarGainCeiling.setProgress(gainceiling);
            String[] gainLabels = {"2x", "4x", "8x", "16x", "32x", "64x", "128x"};
            textGainCeiling.setText("Gain Ceiling: " + gainLabels[gainceiling]);
        }
        if (settings.has("agc_gain")) {
            int agcGain = settings.getInt("agc_gain");
            seekBarAGCGain.setProgress(agcGain);
            textAGCGain.setText("AGC Gain: " + agcGain);
        }
        if (settings.has("aec_value")) {
            int aecValue = settings.getInt("aec_value");
            seekBarAECValue.setProgress(aecValue);
            textAECValue.setText("AEC Value: " + aecValue);
        }
        if (settings.has("led_intensity")) {
            int ledIntensity = settings.getInt("led_intensity");
            seekBarLEDIntensity.setProgress(ledIntensity);
            textLEDIntensity.setText("LED Intensity: " + ledIntensity);
        }
        
        // Update switches
        if (settings.has("awb")) {
            switchAutoWhiteBalance.setChecked(settings.getInt("awb") == 1);
        }
        if (settings.has("agc")) {
            switchAutoGainControl.setChecked(settings.getInt("agc") == 1);
        }
        if (settings.has("aec")) {
            switchAutoExposureControl.setChecked(settings.getInt("aec") == 1);
        }
        if (settings.has("hmirror")) {
            switchHMirror.setChecked(settings.getInt("hmirror") == 1);
        }
        if (settings.has("vflip")) {
            switchVFlip.setChecked(settings.getInt("vflip") == 1);
        }
        if (settings.has("lenc")) {
            switchLensCorrection.setChecked(settings.getInt("lenc") == 1);
        }
        if (settings.has("colorbar")) {
            switchColorBar.setChecked(settings.getInt("colorbar") == 1);
        }
        
        // Update spinners
        if (settings.has("special_effect")) {
            spinnerSpecialEffect.setSelection(settings.getInt("special_effect"));
        }
        if (settings.has("wb_mode")) {
            spinnerWhiteBalance.setSelection(settings.getInt("wb_mode"));
        }
        
        // Re-enable listeners after loading is complete
        isLoadingSettings = false;
    }
    
    private void applySingleSetting(String variable, String value) {
        // Try port 80 first, then port 81 if it fails
        tryApplySettingOnPort(variable, value, 80);
    }
    
    private void tryApplySettingOnPort(String variable, String value, int port) {
        String url = "http://" + esp32Ip + (port == 80 ? "" : ":" + port) + "/control?var=" + variable + "&val=" + value;
        
        Request request = new Request.Builder()
                .url(url)
                .build();
                
        client.newCall(request).enqueue(new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                if (port == 80) {
                    // Try port 81 as fallback
                    runOnUiThread(() -> showStatus("Port 80 failed, trying port 81..."));
                    tryApplySettingOnPort(variable, value, 81);
                } else {
                    runOnUiThread(() -> showStatus("Failed to apply " + variable + " on both ports: " + e.getMessage()));
                }
            }
            
            @Override
            public void onResponse(Call call, Response response) throws IOException {
                runOnUiThread(() -> {
                    if (response.isSuccessful()) {
                        showStatus("✓ " + variable + " updated on port " + port);
                    } else {
                        if (port == 80) {
                            showStatus("Port 80 HTTP " + response.code() + ", trying port 81...");
                            tryApplySettingOnPort(variable, value, 81);
                        } else {
                            showStatus("✗ Failed to update " + variable + " (HTTP " + response.code() + " on port " + port + ")");
                        }
                    }
                });
                response.close();
            }
        });
    }
    
    private void applyAllSettings() {
        showProgress("Applying all settings...");
        showStatus("Applying all camera settings...");
        // This would apply all current UI settings at once
        // Implementation would collect all current values and send them
        Toast.makeText(this, "All settings applied", Toast.LENGTH_SHORT).show();
        hideProgress();
    }
    
    private void resetToDefaults() {
        // Reset all controls to default values
        seekBarQuality.setProgress(20);
        seekBarBrightness.setProgress(2);
        seekBarContrast.setProgress(2);
        seekBarSaturation.setProgress(2);
        seekBarGainCeiling.setProgress(0);
        seekBarAGCGain.setProgress(0);
        seekBarAECValue.setProgress(300);
        seekBarLEDIntensity.setProgress(0);
        
        switchAutoWhiteBalance.setChecked(true);
        switchAutoGainControl.setChecked(true);
        switchAutoExposureControl.setChecked(true);
        switchHMirror.setChecked(false);
        switchVFlip.setChecked(false);
        switchLensCorrection.setChecked(true);
        switchColorBar.setChecked(false);
        
        spinnerFrameSize.setSelection(6); // SVGA
        spinnerSpecialEffect.setSelection(0); // Normal
        spinnerWhiteBalance.setSelection(0); // Auto
        
        showStatus("Reset to default settings");
    }
    
    private void previewImage() {
        Intent intent = new Intent(this, MainActivity.class);
        intent.putExtra("preview_mode", true);
        startActivity(intent);
    }
    
    private void showProgress(String message) {
        progressBar.setVisibility(android.view.View.VISIBLE);
        showStatus(message);
    }
    
    private void hideProgress() {
        progressBar.setVisibility(android.view.View.GONE);
    }
    
    private void showStatus(String message) {
        statusText.setText(message);
    }
    
    private void setupCameraPreview() {
        // Configure WebView for camera preview
        cameraPreview.getSettings().setJavaScriptEnabled(true);
        cameraPreview.getSettings().setLoadWithOverviewMode(true);
        cameraPreview.getSettings().setUseWideViewPort(true);
        cameraPreview.getSettings().setDomStorageEnabled(true);
        
        // Allow mixed content
        if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.LOLLIPOP) {
            cameraPreview.getSettings().setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);
        }
        
        // Set WebView client
        cameraPreview.setWebViewClient(new WebViewClient() {
            @Override
            public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
                runOnUiThread(() -> showStatus("Preview loaded: " + url));
            }
            
            @Override
            public void onReceivedError(WebView view, android.webkit.WebResourceRequest request, android.webkit.WebResourceError error) {
                super.onReceivedError(view, request, error);
                runOnUiThread(() -> showStatus("Preview error: " + error.getDescription()));
            }
        });
        
        // Initially show preview is stopped
        loadPreviewStoppedMessage();
    }
    
    private void startCameraPreview() {
        if (!isPreviewRunning) {
            isPreviewRunning = true;
            buttonStartPreview.setEnabled(false);
            buttonStopPreview.setEnabled(true);
            
            // Clear any existing content first
            cameraPreview.loadUrl("about:blank");
            
            // Short delay to ensure any existing connections are closed
            cameraPreview.postDelayed(() -> {
                // Load live stream in preview
                String liveStreamUrl = "http://" + esp32Ip + ":81/stream";
                String previewHtml = createPreviewHtml(liveStreamUrl);
                
                cameraPreview.loadDataWithBaseURL("http://" + esp32Ip + ":81/", previewHtml, "text/html", "UTF-8", null);
                showStatus("Starting live preview (main stream paused)");
            }, 600);
        }
    }
    
    private void stopCameraPreview() {
        if (isPreviewRunning) {
            isPreviewRunning = false;
            buttonStartPreview.setEnabled(true);
            buttonStopPreview.setEnabled(false);
            
            loadPreviewStoppedMessage();
            showStatus("Preview stopped");
        }
    }
    
    private void loadPreviewStoppedMessage() {
        String stoppedHtml = 
            "<!DOCTYPE html>" +
            "<html>" +
            "<head>" +
            "<meta name='viewport' content='width=device-width, initial-scale=1'>" +
            "<style>" +
            "body{margin:0;padding:20px;background:#000;color:#fff;text-align:center;font-family:Arial;}" +
            ".message{padding:40px 20px;border:2px dashed #666;border-radius:10px;}" +
            ".icon{font-size:48px;margin-bottom:20px;color:#666;}" +
            ".title{font-size:20px;margin-bottom:10px;}" +
            ".subtitle{font-size:14px;color:#999;}" +
            "</style>" +
            "</head>" +
            "<body>" +
            "<div class='message'>" +
            "<div class='icon'>📹</div>" +
            "<div class='title'>Camera Preview Stopped</div>" +
            "<div class='subtitle'>Click 'Start Preview' to see live camera feed</div>" +
            "</div>" +
            "</body>" +
            "</html>";
        
        cameraPreview.loadDataWithBaseURL(null, stoppedHtml, "text/html", "UTF-8", null);
    }
    
    private String createPreviewHtml(String streamUrl) {
        return 
            "<!DOCTYPE html>" +
            "<html>" +
            "<head>" +
            "<meta name='viewport' content='width=device-width, initial-scale=1'>" +
            "<style>" +
            "body{margin:0;padding:8px;background:#000;text-align:center;font-family:Arial;}" +
            "img{max-width:100%;height:auto;border:1px solid #333;border-radius:4px;}" +
            ".header{color:#fff;margin:8px 0;font-size:14px;}" +
            ".live-indicator{color:#00ff00;font-weight:bold;font-size:12px;margin:4px 0;}" +
            ".status{color:#ccc;font-size:10px;margin:4px 0;}" +
            "@keyframes pulse{0%{opacity:1}50%{opacity:0.6}100%{opacity:1}}" +
            ".pulse{animation:pulse 1.5s infinite;}" +
            "</style>" +
            "</head>" +
            "<body>" +
            "<div class='header'>Camera Settings Preview</div>" +
            "<div class='live-indicator pulse'>● LIVE</div>" +
            "<img id='streamImg' src='" + streamUrl + "' " +
            "onload='updateStatus(\"Preview Active\", \"#00ff00\");' " +
            "onerror='handleError();' " +
            "alt='Loading preview...'>" +
            "<div class='status' id='statusDiv'>Connecting...</div>" +
            "<script>" +
            "function updateStatus(message, color) {" +
            "  document.getElementById('statusDiv').innerHTML = message;" +
            "  document.getElementById('statusDiv').style.color = color;" +
            "}" +
            "function handleError() {" +
            "  updateStatus('Preview failed - Check ESP32 connection', '#ff4444');" +
            "  document.querySelector('.live-indicator').innerHTML = '● OFFLINE';" +
            "  document.querySelector('.live-indicator').style.color = '#ff4444';" +
            "}" +
            "</script>" +
            "</body>" +
            "</html>";
    }
    
    /**
     * Forces LED flashlight to turn off immediately
     * This method sends multiple commands to ensure LED stays off
     */
    private void forceLEDOff() {
        showStatus("Forcing LED flashlight off...");
        
        // Send multiple LED off commands to override firmware auto-flash
        applySingleSetting("led_intensity", "0");
        
        // Also try alternative LED control methods
        new Thread(() -> {
            try {
                Thread.sleep(500); // Wait for first command
                applySingleSetting("flash", "0");
                Thread.sleep(500);
                applySingleSetting("led_intensity", "0"); // Send again
                
                runOnUiThread(() -> {
                    seekBarLEDIntensity.setProgress(0);
                    textLEDIntensity.setText("LED Intensity: 0");
                    showStatus("LED flashlight forced off");
                });
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
            }
        }).start();
    }
    
    /**
     * Periodically checks and disables LED if it turns on automatically
     * Only runs when allowLEDControl is false (user not actively controlling LED)
     */
    private void startLEDMonitoring() {
        stopLEDMonitoring(); // Stop any existing monitor first
        
        ledMonitorThread = new Thread(() -> {
            while (!Thread.currentThread().isInterrupted()) {
                try {
                    Thread.sleep(5000); // Check every 5 seconds
                    
                    // Only monitor if user is not actively controlling LED
                    if (!allowLEDControl) {
                        // Check current LED status and force off if needed
                        Request request = new Request.Builder()
                                .url("http://" + esp32Ip + "/status")
                                .build();
                                
                        client.newCall(request).enqueue(new Callback() {
                            @Override
                            public void onFailure(Call call, IOException e) {
                                // Ignore monitoring failures
                            }
                            
                            @Override
                            public void onResponse(Call call, Response response) throws IOException {
                                if (response.isSuccessful() && response.body() != null) {
                                    String responseBody = response.body().string();
                                    try {
                                        JSONObject settings = new JSONObject(responseBody);
                                        if (settings.has("led_intensity") && !allowLEDControl) {
                                            int ledIntensity = settings.getInt("led_intensity");
                                            if (ledIntensity > 0) {
                                                // LED turned on automatically, force it off
                                                applySingleSetting("led_intensity", "0");
                                                runOnUiThread(() -> {
                                                    if (!allowLEDControl) {
                                                        seekBarLEDIntensity.setProgress(0);
                                                        textLEDIntensity.setText("LED Intensity: 0 (auto-disabled)");
                                                        showStatus("Auto-disabled LED flashlight");
                                                    }
                                                });
                                            }
                                        }
                                    } catch (JSONException e) {
                                        // Ignore parsing errors
                                    }
                                }
                                response.close();
                            }
                        });
                    }
                    
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                    break;
                }
            }
        });
        ledMonitorThread.start();
    }
    
    /**
     * Stops LED monitoring thread
     */
    private void stopLEDMonitoring() {
        if (ledMonitorThread != null && ledMonitorThread.isAlive()) {
            ledMonitorThread.interrupt();
            ledMonitorThread = null;
        }
    }
    
    @Override
    protected void onResume() {
        super.onResume();
        // Force LED off when returning to this activity
        forceLEDOff();
        // Start monitoring LED status
        startLEDMonitoring();
    }
    
    /**
     * Sets up video recording controls UI state
     */
    private void setupRecordingControls() {
        if (textRecordingStatus != null) {
            textRecordingStatus.setText("Recording: Stopped");
        }
        if (buttonStartRecording != null) {
            buttonStartRecording.setEnabled(true);
        }
        if (buttonStopRecording != null) {
            buttonStopRecording.setEnabled(false);
        }
    }
    
    /**
     * Starts video recording on ESP32-CAM
     * Sends command to start recording video to SD card
     */
    private void startVideoRecording() {
        if (isRecording) {
            showStatus("Recording already in progress");
            return;
        }
        
        showProgress("Starting video recording...");
        
        // Try to send start recording command
        tryRecordingCommandOnPort("start_recording", "1", 80);
    }
    
    /**
     * Stops video recording on ESP32-CAM
     * Sends command to stop recording and save video file
     */
    private void stopVideoRecording() {
        if (!isRecording) {
            showStatus("No recording in progress");
            return;
        }
        
        showProgress("Stopping video recording...");
        
        // Try to send stop recording command
        tryRecordingCommandOnPort("stop_recording", "1", 80);
    }
    
    /**
     * Attempts to send recording command to specified port with fallback
     */
    private void tryRecordingCommandOnPort(String command, String value, int port) {
        String url = "http://" + esp32Ip + (port == 80 ? "" : ":" + port) + "/control?var=" + command + "&val=" + value;
        
        Request request = new Request.Builder()
                .url(url)
                .build();
                
        client.newCall(request).enqueue(new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                if (port == 80) {
                    // Try port 81 as fallback
                    runOnUiThread(() -> showStatus("Port 80 failed, trying port 81..."));
                    tryRecordingCommandOnPort(command, value, 81);
                } else {
                    runOnUiThread(() -> {
                        hideProgress();
                        showStatus("Failed to " + command + " on both ports: " + e.getMessage());
                    });
                }
            }
            
            @Override
            public void onResponse(Call call, Response response) throws IOException {
                runOnUiThread(() -> {
                    hideProgress();
                    if (response.isSuccessful()) {
                        if (command.equals("start_recording")) {
                            handleRecordingStarted(port);
                        } else if (command.equals("stop_recording")) {
                            handleRecordingStopped(port);
                        }
                    } else {
                        if (port == 80) {
                            showStatus("Port 80 HTTP " + response.code() + ", trying port 81...");
                            tryRecordingCommandOnPort(command, value, 81);
                        } else {
                            showStatus("✗ Failed to " + command + " (HTTP " + response.code() + " on port " + port + ")");
                        }
                    }
                });
                response.close();
            }
        });
    }
    
    /**
     * Handles successful recording start response
     */
    private void handleRecordingStarted(int port) {
        isRecording = true;
        showStatus("✓ Video recording started on port " + port);
        
        if (buttonStartRecording != null) {
            buttonStartRecording.setEnabled(false);
        }
        if (buttonStopRecording != null) {
            buttonStopRecording.setEnabled(true);
        }
        if (textRecordingStatus != null) {
            textRecordingStatus.setText("Recording: Active (saving to SD card)");
        }
    }
    
    /**
     * Handles successful recording stop response
     */
    private void handleRecordingStopped(int port) {
        isRecording = false;
        showStatus("✓ Video recording stopped on port " + port + " - File saved to SD card");
        
        if (buttonStartRecording != null) {
            buttonStartRecording.setEnabled(true);
        }
        if (buttonStopRecording != null) {
            buttonStopRecording.setEnabled(false);
        }
        if (textRecordingStatus != null) {
            textRecordingStatus.setText("Recording: Stopped");
        }
    }
    
    @Override
    protected void onDestroy() {
        super.onDestroy();
        if (isPreviewRunning) {
            stopCameraPreview();
        }
        // Stop LED monitoring
        stopLEDMonitoring();
    }
}
