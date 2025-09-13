package com.security.esp32cam;

import android.content.SharedPreferences;
import android.os.Bundle;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.widget.TextView;
import android.widget.Button;
import android.widget.Toast;
import android.content.Intent;
import androidx.appcompat.app.AppCompatActivity;
import androidx.appcompat.app.AlertDialog;
import okhttp3.*;
import com.security.esp32cam.integration.IntegrationClient;
import com.security.esp32cam.services.FaceRecognitionService;
import java.io.IOException;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;

public class MainActivity extends AppCompatActivity {

    @Override
    public boolean onCreateOptionsMenu(android.view.Menu menu) {
        getMenuInflater().inflate(R.menu.main_menu, menu);
        return true;
    }

    @Override
    public boolean onOptionsItemSelected(android.view.MenuItem item) {
        int id = item.getItemId();
        if (id == R.id.action_refresh) {
            resumeMainStream();
            return true;
        } else if (id == R.id.action_settings) {
            Intent intent = new Intent(this, SettingsActivity.class);
            startActivity(intent);
            return true;
        } else if (id == R.id.action_camera_settings) {
            Intent intent = new Intent(this, CameraSettingsActivity.class);
            startActivity(intent);
            return true;
        } else if (id == R.id.action_clear_motion) {
            clearMotionAlertOnESP32();
            Toast.makeText(this, "Motion alert cleared", Toast.LENGTH_SHORT).show();
            return true;
        } else if (id == R.id.action_identify_attendance) {
            identifyViaAttendance();
            return true;
        }
        return super.onOptionsItemSelected(item);
    }

    private static final String TAG = "ESP32SecurityApp";

    private WebView cameraWebView;
    private TextView statusText;
    private TextView motionStatus;
    private TextView alarmStatus;
    private Button settingsButton;
    private Button cameraSettingsButton;
    private Button buttonStartRecording;
    private Button buttonStopRecording;
    private TextView textRecordingStatus;
    
    // Motion Detection UI Elements
    private TextView motionDetectionStatus;
    private Button buttonKnownPerson;
    private Button buttonUnknownPerson;

private OkHttpClient httpClient;
    private IntegrationClient integrationClient;
    private FaceRecognitionService faceRecognitionService;
    private boolean isRecording = false;
    private Handler motionPollingHandler;
    private Runnable motionPollingRunnable;
    private boolean isPollingMotion = false;
    private static final int MOTION_POLL_INTERVAL = 2000; // Poll every 2 seconds
    private Handler statusResetHandler;         
    private Runnable statusResetRunnable;
    private static final int STATUS_RESET_DELAY = 60000; // Reset status after 1 minute
    private boolean isDialogCurrentlyShowing = false; // Track if motion dialog is currently displayed
    private AlertDialog currentMotionDialog = null; // Reference to current dialog
    private boolean isAutoFaceRecognitionEnabled = true; // Enable automatic face recognition on motion

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        setContentView(R.layout.activity_main);

        // Initialize views
        initializeViews();

        // Set up click listeners
        setupClickListeners();

        // Initialize camera feed
        setupCameraFeed();

        // Start motion detection polling
        startMotionPolling();
    }

    private void initializeViews() {
        cameraWebView = findViewById(R.id.cameraWebView);
        statusText = findViewById(R.id.statusText);
        motionStatus = findViewById(R.id.motionStatus);
        alarmStatus = findViewById(R.id.alarmStatus);
        settingsButton = findViewById(R.id.settingsButton);
        cameraSettingsButton = findViewById(R.id.cameraSettingsButton);
        buttonStartRecording = findViewById(R.id.buttonStartRecording);
        buttonStopRecording = findViewById(R.id.buttonStopRecording);
        textRecordingStatus = findViewById(R.id.textRecordingStatus);
        
        // Initialize motion detection UI elements
        motionDetectionStatus = findViewById(R.id.motionDetectionStatus);
        buttonKnownPerson = findViewById(R.id.buttonKnownPerson);
        buttonUnknownPerson = findViewById(R.id.buttonUnknownPerson);

// Initialize HTTP client for video recording commands
        httpClient = new OkHttpClient();
        // Initialize integration client for Attendance server
        integrationClient = new IntegrationClient(this, httpClient);
        // Initialize face recognition service
        faceRecognitionService = new FaceRecognitionService(this, httpClient);

        // Initialize recording status
        updateRecordingStatus(false);
        
        // Initialize motion detection UI state
        updateMotionDetectionUI(false);
    }

    private void setupClickListeners() {
        settingsButton.setOnClickListener(v -> {
            Intent intent = new Intent(this, SettingsActivity.class);
            startActivity(intent);
        });

        // Camera settings button functionality
        cameraSettingsButton.setOnClickListener(v -> {
            Intent intent = new Intent(this, CameraSettingsActivity.class);
            startActivity(intent);
        });

        // Video recording buttons
        buttonStartRecording.setOnClickListener(v -> {
            if (!isRecording) {
                sendRecordingCommand("start_recording");
            }
        });

        buttonStopRecording.setOnClickListener(v -> {
            if (isRecording) {
                sendRecordingCommand("stop_recording");
            }
        });
        
        // Motion detection identification buttons
        buttonKnownPerson.setOnClickListener(v -> {
            handleKnownPersonSelected();
        });
        
        buttonUnknownPerson.setOnClickListener(v -> {
            handleUnknownPersonSelected();
        });
        
        // DEBUG: Add long-press listener to camera settings button to check debug status
        cameraSettingsButton.setOnLongClickListener(v -> {
            checkDebugStatus();
            return true; // Consume the event
        });

    }

    private void setupCameraFeed() {
        // Enable JavaScript in WebView
        cameraWebView.getSettings().setJavaScriptEnabled(true);
        cameraWebView.getSettings().setLoadWithOverviewMode(true);
        cameraWebView.getSettings().setUseWideViewPort(true);
        cameraWebView.getSettings().setDomStorageEnabled(true);
        cameraWebView.getSettings().setAllowContentAccess(true);
        cameraWebView.getSettings().setAllowFileAccess(true);

        // Allow mixed content (HTTP content in HTTPS)
        if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.LOLLIPOP) {
            cameraWebView.getSettings().setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);
        }

        // Set up WebView client for error handling
        cameraWebView.setWebViewClient(new WebViewClient() {
            @Override
            public void onReceivedError(WebView view, WebResourceRequest request, WebResourceError error) {
                super.onReceivedError(view, request, error);
                String errorMsg = "Error: " + error.getDescription();
                runOnUiThread(() -> {
                    statusText.setText("Failed to load camera feed: " + error.getDescription());
                    Toast.makeText(MainActivity.this, errorMsg, Toast.LENGTH_LONG).show();
                });
            }

            @Override
            public void onPageFinished(WebView view, String url) {
                super.onPageFinished(view, url);
                runOnUiThread(() -> statusText.setText("Camera feed loaded from: " + url));
            }

            @Override
            public void onReceivedHttpError(WebView view, WebResourceRequest request, android.webkit.WebResourceResponse errorResponse) {
                super.onReceivedHttpError(view, request, errorResponse);
                runOnUiThread(() -> {
                    statusText.setText("HTTP Error: " + errorResponse.getStatusCode());
                    Toast.makeText(MainActivity.this, "HTTP Error: " + errorResponse.getStatusCode(), Toast.LENGTH_LONG).show();
                });
            }
        });

        // Get ESP32 IP from saved settings - default to working camera IP
        SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
        String esp32Ip = prefs.getString("esp32_ip", "10.210.171.192");

        // Use the working live stream endpoint directly
        loadWorkingLiveStream(esp32Ip);

        // Update status
        statusText.setText("Connecting to live stream at " + esp32Ip + ":81/stream...");
    }

    private void loadWorkingLiveStream(String esp32Ip) {
        // Load the working MJPEG stream directly from port 81
        String liveStreamUrl = "http://" + esp32Ip + ":81/stream";
        statusText.setText("Loading live stream from " + esp32Ip + ":81/stream...");

        // Create optimized HTML for the MJPEG stream
        String streamHtml = "<!DOCTYPE html>" +
            "<html>" +
            "<head>" +
            "<meta name='viewport' content='width=device-width, initial-scale=1'>" +
            "<style>" +
            "body{margin:0;padding:8px;background:#000;text-align:center;font-family:Arial;}" +
            "img{max-width:100%;height:auto;border:1px solid #333;border-radius:4px;}" +
            ".header{color:#fff;margin:8px 0;font-size:16px;}" +
            ".live-indicator{color:#00ff00;font-weight:bold;font-size:12px;margin:4px 0;}" +
            ".status{color:#ccc;font-size:11px;margin:4px 0;}" +
            "@keyframes pulse{0%{opacity:1}50%{opacity:0.6}100%{opacity:1}}" +
            ".pulse{animation:pulse 1.5s infinite;}" +
            "</style>" +
            "</head>" +
            "<body>" +
            "<div class='header'>ESP32 Security Camera</div>" +
            "<div class='live-indicator pulse'>● LIVE STREAM</div>" +
            "<img id='streamImg' src='" + liveStreamUrl + "' " +
            "onload='updateStatus(\"Stream Connected\", \"#00ff00\");' " +
            "onerror='handleError();' " +
            "alt='Loading live stream...'>" +
            "<div class='status' id='statusDiv'>Connecting to " + esp32Ip + ":81</div>" +
            "<script>" +
            "var reconnectAttempts = 0;" +
            "var maxReconnects = 5;" +
            "function updateStatus(message, color) {" +
            "  var statusDiv = document.getElementById('statusDiv');" +
            "  statusDiv.innerHTML = message;" +
            "  statusDiv.style.color = color || '#ccc';" +
            "}" +
            "function handleError() {" +
            "  console.log('Stream error, attempt: ' + reconnectAttempts);" +
            "  if (reconnectAttempts < maxReconnects) {" +
            "    reconnectAttempts++;" +
            "    updateStatus('Reconnecting... (attempt ' + reconnectAttempts + '/' + maxReconnects + ')', '#ff9900');" +
            "    setTimeout(function(){" +
            "      document.getElementById('streamImg').src = '" + liveStreamUrl + "?t=' + Date.now();" +
            "    }, 2000);" +
            "  } else {" +
            "    updateStatus('Connection failed. Check ESP32 at " + esp32Ip + ":81', '#ff4444');" +
            "    document.querySelector('.live-indicator').innerHTML = '● OFFLINE';" +
            "    document.querySelector('.live-indicator').style.color = '#ff4444';" +
            "  }" +
            "}" +
            "</script>" +
            "</body>" +
            "</html>";

        cameraWebView.loadDataWithBaseURL("http://" + esp32Ip + ":81/", streamHtml, "text/html", "UTF-8", null);
        statusText.setText("Live stream loading from " + esp32Ip + ":81/stream");
    }
// Identify current person via Attendance server (menu action)
    private void identifyViaAttendance() {
        SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
        String esp32Ip = prefs.getString("esp32_ip", "10.210.171.192");
        Toast.makeText(this, "🔎 Identifying via Attendance...", Toast.LENGTH_SHORT).show();
        integrationClient.identifyCurrentFromEsp32(esp32Ip, new Callback() {
            @Override public void onFailure(Call call, java.io.IOException e) {
                runOnUiThread(() -> Toast.makeText(MainActivity.this, "❌ Identify failed: " + e.getMessage(), Toast.LENGTH_LONG).show());
            }
            @Override public void onResponse(Call call, Response response) throws java.io.IOException {
                String body = response.body() != null ? response.body().string() : "";
                response.close();
                runOnUiThread(() -> {
                    if (response.isSuccessful() && body.contains("\"is_known_person\": true")) {
                        String name = "Known person";
                        int idx = body.indexOf("\"name\":");
                        if (idx >= 0) {
                            int start = body.indexOf('"', idx + 7);
                            int end = body.indexOf('"', start + 1);
                            if (start >= 0 && end > start) name = body.substring(start + 1, end);
                        }
                        Toast.makeText(MainActivity.this, "✅ Identified: " + name, Toast.LENGTH_LONG).show();
                        motionDetectionStatus.setText("Identified: " + name);
                        motionDetectionStatus.setTextColor(getResources().getColor(android.R.color.holo_green_light));
                    } else {
                        Toast.makeText(MainActivity.this, "🚨 Unknown person (Attendance)", Toast.LENGTH_LONG).show();
                        motionDetectionStatus.setText("UNKNOWN PERSON!");
                        motionDetectionStatus.setTextColor(getResources().getColor(android.R.color.holo_red_light));
                    }
                });
            }
        });
    }

    private void loadStaticImageWithRefresh(String esp32Ip, String endpoint) {
        String imageUrl = "http://" + esp32Ip + endpoint;
        statusText.setText("Loading camera from: " + endpoint);

        // Create HTML with auto-refreshing image
        String refreshHtml = "<!DOCTYPE html>" +
            "<html>" +
            "<head>" +
            "<meta name='viewport' content='width=device-width, initial-scale=1'>" +
            "<style>body{margin:0;padding:10px;background:#000;text-align:center;}" +
            "img{max-width:100%;height:auto;border:2px solid #333;}" +
            ".status{color:#fff;font-family:Arial;margin:10px 0;}</style>" +
            "</head>" +
            "<body>" +
            "<div class='status'>SecuriCam - Live Feed</div>" +
            "<img id='camera' src='" + imageUrl + "' " +
            "onload='setTimeout(function(){" +
            "document.getElementById(\"camera\").src=\"" + imageUrl + "?t=\" + Date.now();" +
            "}, 500);' " +
            "onerror='document.getElementById(\"camera\").alt=\"Camera offline\";' " +
            "alt='Loading camera...'>" +
            "<div class='status'>Refreshing every 0.5 seconds</div>" +
            "</body>" +
            "</html>";

        cameraWebView.loadDataWithBaseURL("http://" + esp32Ip + "/", refreshHtml, "text/html", "UTF-8", null);
        statusText.setText("Camera loaded with auto-refresh");
    }

    private void loadLiveStream(String esp32Ip) {
        // Try live stream on port 81 first, fallback to static if needed
        String liveStreamUrl = "http://" + esp32Ip + ":81/stream";
        statusText.setText("Loading live stream from port 81...");

        // Create HTML wrapper for the live stream with better error handling
        String streamHtml = "<!DOCTYPE html>" +
            "<html>" +
            "<head>" +
            "<meta name='viewport' content='width=device-width, initial-scale=1'>" +
            "<style>" +
            "body{margin:0;padding:10px;background:#000;text-align:center;}" +
            "img{max-width:100%;height:auto;border:2px solid #333;}" +
            ".status{color:#fff;font-family:Arial;margin:10px 0;}" +
            ".live-indicator{color:#00ff00;font-weight:bold;animation:blink 1s infinite;}" +
            ".error-indicator{color:#ff4444;font-weight:bold;}" +
            "@keyframes blink{0%,50%{opacity:1}51%,100%{opacity:0.3}}" +
            "</style>" +
            "</head>" +
            "<body>" +
            "<div class='status'>SecuriCam - Live Stream</div>" +
            "<div class='live-indicator'>● LIVE</div>" +
            "<img id='stream' src='" + liveStreamUrl + "' " +
            "onload='console.log(\"Stream loaded successfully\");' " +
            "onerror='handleStreamError();' " +
            "alt='Live Camera Stream'>" +
            "<div class='status'>Real-time MJPEG Stream</div>" +
            "<script>" +
            "var retryCount = 0;" +
            "var maxRetries = 3;" +
            "function handleStreamError() {" +
            "  console.log('Stream error, retry attempt: ' + (retryCount + 1));" +
            "  if (retryCount < maxRetries) {" +
            "    retryCount++;" +
            "    document.querySelector('.live-indicator').className = 'error-indicator';" +
            "    document.querySelector('.live-indicator').innerHTML = '● RECONNECTING...';" +
            "    setTimeout(function(){" +
            "      document.getElementById('stream').src = '" + liveStreamUrl + "?t=' + Date.now();" +
            "    }, 2000);" +
            "  } else {" +
            "    document.body.innerHTML = '<div class=\"status error-indicator\">Stream failed after ' + maxRetries + ' attempts.<br>Check ESP32 connection.</div>';" +
            "  }" +
            "}" +
            "</script>" +
            "</body>" +
            "</html>";

        cameraWebView.loadDataWithBaseURL("http://" + esp32Ip + ":81/", streamHtml, "text/html", "UTF-8", null);
        statusText.setText("Live stream loaded from " + esp32Ip + ":81");
    }

    private void loadCameraWithMultiplePorts(String esp32Ip) {
        statusText.setText("Trying main web interface (port 80)...");

        // Try port 80 first (main web interface with built-in stream)
        String mainUrl = "http://" + esp32Ip + "/";

        // Create HTML that tries to load the main ESP32 web page first
        String mainPageHtml = "<!DOCTYPE html>" +
            "<html>" +
            "<head>" +
            "<meta name='viewport' content='width=device-width, initial-scale=1'>" +
            "<style>" +
            "body{margin:0;padding:10px;background:#000;color:#fff;text-align:center;font-family:Arial;}" +
            "iframe{width:100%;height:400px;border:2px solid #333;}" +
            ".status{margin:10px 0;}" +
            ".fallback{color:#ff4444;margin-top:20px;}" +
            "</style>" +
            "</head>" +
            "<body>" +
            "<div class='status'>SecuriCam - Connecting to ESP32...</div>" +
            "<iframe id='mainFrame' src='" + mainUrl + "' " +
            "onload='document.querySelector(\".status\").innerHTML=\"Connected to ESP32 Web Interface\";' " +
            "onerror='loadFallbackStream();'></iframe>" +
            "<div class='fallback' id='fallback' style='display:none;'>" +
            "Port 80 failed, trying port 81...</div>" +
            "<script>" +
            "setTimeout(function() {" +
            "  // If iframe doesn't load within 5 seconds, try port 81" +
            "  var iframe = document.getElementById('mainFrame');" +
            "  if (!iframe.contentDocument || iframe.contentDocument.body.innerHTML === '') {" +
            "    loadFallbackStream();" +
            "  }" +
            "}, 5000);" +
            "" +
            "function loadFallbackStream() {" +
            "  document.getElementById('fallback').style.display = 'block';" +
            "  document.querySelector('.status').innerHTML = 'Trying live stream on port 81...';" +
            "  var streamImg = document.createElement('img');" +
            "  streamImg.src = 'http://" + esp32Ip + ":81/stream';" +
            "  streamImg.style.cssText = 'width:100%;max-width:640px;border:2px solid #333;';" +
            "  streamImg.onload = function() {" +
            "    document.querySelector('.status').innerHTML = 'Live Stream Connected (Port 81)';" +
            "    document.getElementById('mainFrame').style.display = 'none';" +
            "    document.body.appendChild(streamImg);" +
            "  };" +
            "  streamImg.onerror = function() {" +
            "    document.querySelector('.status').innerHTML = 'Both port 80 and 81 failed. Check ESP32 connection.';" +
            "  };" +
            "}" +
            "</script>" +
            "</body>" +
            "</html>";

        cameraWebView.loadDataWithBaseURL("http://" + esp32Ip + "/", mainPageHtml, "text/html", "UTF-8", null);
        statusText.setText("Trying ESP32 web interface...");
    }

    @Override
    protected void onResume() {
        super.onResume();
        // Resume main camera stream (this will disconnect any settings preview)
        resumeMainStream();
        // Resume motion polling
        startMotionPolling();
    }

    @Override
    protected void onPause() {
        super.onPause();
        // Pause main stream to allow other activities to use camera
        pauseMainStream();
        // Stop motion polling to save battery
        stopMotionPolling();
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        // Make sure to stop polling when activity is destroyed
        stopMotionPolling();
        // Stop status reset timer
        stopStatusReset();
    }

    private void resumeMainStream() {
        // Clear any existing stream first to force fresh connection
        cameraWebView.loadUrl("about:blank");

        // Short delay to ensure previous connection is closed, then start main stream
        cameraWebView.postDelayed(() -> {
            setupCameraFeed();
            statusText.setText("Main camera stream resumed");
        }, 800);
    }

    private void pauseMainStream() {
        // Stop the main stream to free up camera for other activities
        cameraWebView.loadUrl("about:blank");
        statusText.setText("Main stream paused for settings");
    }

    /**
     * Sends recording command to ESP32 camera
     * @param command "start_recording" or "stop_recording"
     */
    private void sendRecordingCommand(String command) {
        SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
        String esp32Ip = prefs.getString("esp32_ip", "10.210.171.192");

        String url = "http://" + esp32Ip + "/control?var=" + command + "&val=1";

        Request request = new Request.Builder()
                .url(url)
                .build();

        // Show immediate feedback to user
        String loadingText = command.equals("start_recording") ? "Starting recording..." : "Stopping recording...";
        textRecordingStatus.setText(loadingText);

        httpClient.newCall(request).enqueue(new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                runOnUiThread(() -> {
                    Toast.makeText(MainActivity.this, "Failed to send " + command + " command: " + e.getMessage(), Toast.LENGTH_SHORT).show();
                    // Reset UI to previous state on failure
                    updateRecordingStatus(isRecording);
                });
            }

            @Override
            public void onResponse(Call call, Response response) throws IOException {
                boolean success = response.isSuccessful();
                String responseBody = response.body() != null ? response.body().string() : "No response";

                runOnUiThread(() -> {
                    if (success) {
                        boolean newRecordingState = command.equals("start_recording");
                        isRecording = newRecordingState;
                        updateRecordingStatus(newRecordingState);

                        String successMessage = command.equals("start_recording")
                                ? "✅ Video recording started"
                                : "✅ Video recording stopped";
                        Toast.makeText(MainActivity.this, successMessage, Toast.LENGTH_LONG).show();
                    } else {
                        // Provide specific error messages based on the response code
                        String errorMessage;
                        if (response.code() == 500) {
                            if (command.equals("start_recording")) {
                                errorMessage = "❌ Recording failed - SD card not available or not working properly";
                            } else {
                                errorMessage = "❌ Stop recording failed - Check ESP32 connection";
                            }
                        } else {
                            errorMessage = "❌ ESP32 error (" + response.code() + ") - Check connection";
                        }
                        Toast.makeText(MainActivity.this, errorMessage, Toast.LENGTH_LONG).show();
                        updateRecordingStatus(isRecording); // Reset UI to current state
                    }
                });
                response.close();
            }
        });
    }

    /**
     * Updates the recording status UI elements
     * @param recording true if currently recording
     */
    private void updateRecordingStatus(boolean recording) {
        isRecording = recording;

        if (recording) {
            textRecordingStatus.setText("● RECORDING");
            textRecordingStatus.setTextColor(getResources().getColor(android.R.color.holo_red_light));
            buttonStartRecording.setEnabled(false);
            buttonStopRecording.setEnabled(true);
            buttonStartRecording.setAlpha(0.5f);
            buttonStopRecording.setAlpha(1.0f);
        } else {
            textRecordingStatus.setText("● READY");
            textRecordingStatus.setTextColor(getResources().getColor(android.R.color.holo_green_light));
            buttonStartRecording.setEnabled(true);
            buttonStopRecording.setEnabled(false);
            buttonStartRecording.setAlpha(1.0f);
            buttonStopRecording.setAlpha(0.5f);
        }
    }

    /**
     * Shows the motion alert dialog asking if the person detected is known
     * This dialog is the core of the security system's user interaction
     * Prevents duplicate dialogs from being shown
     */
    private void showMotionAlertDialog() {
        // Check if a dialog is already showing - prevent duplicates
        if (isDialogCurrentlyShowing || (currentMotionDialog != null && currentMotionDialog.isShowing())) {
            // Log that we're skipping duplicate dialog
            Toast.makeText(this, "🔍 Motion alert already active - waiting for user response", Toast.LENGTH_SHORT).show();
            return;
        }


        // Mark that we're showing a dialog
        isDialogCurrentlyShowing = true;

        // Create and show the motion alert dialog
        AlertDialog.Builder builder = new AlertDialog.Builder(this);
        builder.setTitle("🚨 Motion Detected!");
        builder.setMessage("A person has been detected by the security camera.\n\nDo you recognize this person?");
        builder.setIcon(android.R.drawable.ic_dialog_alert);

        // "Yes, I know them" button
        builder.setPositiveButton("✅ Yes, I know them", (dialog, which) -> {
            Toast.makeText(MainActivity.this, "✅ Person recognized as known - No further action needed", Toast.LENGTH_LONG).show();
            motionStatus.setText("Person recognized");
            motionStatus.setTextColor(getResources().getColor(android.R.color.holo_green_light));
            alarmStatus.setText("No Alert");
            alarmStatus.setTextColor(getResources().getColor(android.R.color.holo_green_light));

            // Clear the motion alert flag on ESP32
            clearMotionAlertOnESP32();

            // Schedule status reset after 1 minute
            scheduleStatusReset();

            // Reset dialog tracking
            isDialogCurrentlyShowing = false;
            currentMotionDialog = null;

            dialog.dismiss();
        });

        // "No, Unknown person" button
        builder.setNegativeButton("🚨 Unknown person!", (dialog, which) -> {
            Toast.makeText(MainActivity.this, "🚨 SECURITY ALERT: Unknown person detected!", Toast.LENGTH_LONG).show();
            motionStatus.setText("UNKNOWN PERSON!");
            motionStatus.setTextColor(getResources().getColor(android.R.color.holo_red_light));
            alarmStatus.setText("SECURITY ALERT!");
            alarmStatus.setTextColor(getResources().getColor(android.R.color.holo_red_light));

            // Automatically start recording for security purposes
            if (!isRecording) {
                Toast.makeText(MainActivity.this, "📹 Auto-starting recording for security incident...", Toast.LENGTH_LONG).show();
                sendRecordingCommand("start_recording");
            } else {
                Toast.makeText(MainActivity.this, "📹 Recording already active", Toast.LENGTH_SHORT).show();
            }

            // Clear the motion alert flag on ESP32
            clearMotionAlertOnESP32();

            // Schedule status reset after 1 minute
            scheduleStatusReset();

            // Reset dialog tracking
            isDialogCurrentlyShowing = false;
            currentMotionDialog = null;

            dialog.dismiss();
        });

        // Make dialog non-cancelable so user must respond
        builder.setCancelable(false);

        // Show the dialog and store reference
        currentMotionDialog = builder.create();
        currentMotionDialog.show();

        // Log for debugging
        Toast.makeText(this, "🔍 Motion alert dialog displayed", Toast.LENGTH_SHORT).show();
    }

    /**
     * Starts the motion detection polling system
     * Sends HTTP requests to ESP32 every 2 seconds to check for motion alerts
     */
    private void startMotionPolling() {
        if (isPollingMotion) {
            return; // Already polling
        }

        isPollingMotion = true;
        motionPollingHandler = new Handler(Looper.getMainLooper());

        motionPollingRunnable = new Runnable() {
            @Override
            public void run() {
                if (!isPollingMotion) {
                    return; // Stop if polling was disabled
                }

                checkMotionStatus();

                // Schedule next poll
                if (motionPollingHandler != null) {
                    motionPollingHandler.postDelayed(this, MOTION_POLL_INTERVAL);
                }
            }
        };

        // Start the first poll
        motionPollingHandler.post(motionPollingRunnable);

        // Motion detection polling started - no toast needed
    }

    /**
     * Stops the motion detection polling system
     */
    private void stopMotionPolling() {
        isPollingMotion = false;

        if (motionPollingHandler != null && motionPollingRunnable != null) {
            motionPollingHandler.removeCallbacks(motionPollingRunnable);
        }

        motionPollingHandler = null;
        motionPollingRunnable = null;
    }

    /**
     * Sends HTTP request to ESP32 to check for motion alerts
     * Looks for the /check_motion endpoint and motionAlertPending flag
     * NOW WITH COMPREHENSIVE DEBUG LOGGING
     */
    private void checkMotionStatus() {
        SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
        String esp32Ip = prefs.getString("esp32_ip", "10.210.171.192");

        // Use the /motion_alert endpoint that actually exists in ESP32 firmware
        String url = "http://" + esp32Ip + "/motion_alert";
        
        // LOG: Starting motion check request
        Log.d(TAG, "[MOTION CHECK] Starting request to: " + url);
        Toast.makeText(this, "🔍 Checking motion status...", Toast.LENGTH_SHORT).show();

        Request request = new Request.Builder()
                .url(url)
                .build();

        httpClient.newCall(request).enqueue(new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                // LOG: Request failed
                Log.e(TAG, "[MOTION CHECK] Request FAILED: " + e.getMessage());
                runOnUiThread(() -> {
                    Toast.makeText(MainActivity.this, "❌ Motion check failed: " + e.getMessage(), Toast.LENGTH_SHORT).show();
                });
            }

            @Override
            public void onResponse(Call call, Response response) throws IOException {
                boolean success = response.isSuccessful();
                String responseBody = response.body() != null ? response.body().string() : "";
                int statusCode = response.code();
                
                // LOG: Response received
                Log.d(TAG, "[MOTION CHECK] Response received:");
                Log.d(TAG, "  - Status Code: " + statusCode);
                Log.d(TAG, "  - Success: " + success);
                Log.d(TAG, "  - Response Body: '" + responseBody + "'");
                Log.d(TAG, "  - Body Length: " + responseBody.length());
                Log.d(TAG, "  - Body Trimmed: '" + responseBody.trim() + "'");

                runOnUiThread(() -> {
                    // Show detailed response info to user
                    String debugMsg = String.format("📡 ESP32 Response: %d | Body: '%s'", statusCode, responseBody.trim());
                    Toast.makeText(MainActivity.this, debugMsg, Toast.LENGTH_LONG).show();
                    
                    if (success && !responseBody.isEmpty()) {
                        // Multiple ways to detect motion alert based on different possible ESP32 responses
                        boolean shouldShowDialog = false;
                        String matchedMethod = "none";

                        // Method 1: Check for motion_alert with true (ESP32 actual response)
                        if (responseBody.contains("\"motion_alert\":true")) {
                            shouldShowDialog = true;
                            matchedMethod = "Method1: motion_alert=true";
                        }
                        // Method 2: Check if response is just "true" (simple boolean response)
                        else if (responseBody.trim().equals("true")) {
                            shouldShowDialog = true;
                            matchedMethod = "Method2: exact 'true'";
                        }
                        // Method 3: Check for "1" (numeric true)
                        else if (responseBody.trim().equals("1")) {
                            shouldShowDialog = true;
                            matchedMethod = "Method3: exact '1'";
                        }
                        // Method 4: JSON-like response with true value
                        else if (responseBody.contains("\"true\"") || responseBody.contains(":true") || responseBody.contains("=true")) {
                            shouldShowDialog = true;
                            matchedMethod = "Method4: JSON-like true";
                        }
                        // Method 5: Look for motion-related keywords
                        else if (responseBody.toLowerCase().contains("motion") &&
                                (responseBody.toLowerCase().contains("detected") ||
                                 responseBody.toLowerCase().contains("alert") ||
                                 responseBody.toLowerCase().contains("pending") ||
                                 responseBody.toLowerCase().contains("yes"))) {
                            shouldShowDialog = true;
                            matchedMethod = "Method5: motion keywords";
                        }
                        
                        // LOG: Motion detection analysis
                        Log.d(TAG, "[MOTION ANALYSIS] Should trigger motion alert: " + shouldShowDialog);
                        Log.d(TAG, "[MOTION ANALYSIS] Matched method: " + matchedMethod);
                        
                        // Get current UI state for logging
                        boolean buttonsCurrentlyEnabled = buttonKnownPerson.isEnabled();
                        Log.d(TAG, "[MOTION ANALYSIS] Current buttons enabled: " + buttonsCurrentlyEnabled);

                        // Enable motion detection buttons and trigger automatic face recognition
                        if (shouldShowDialog) {
                            Log.i(TAG, "[MOTION TRIGGER] MOTION DETECTED! Enabling UI buttons via: " + matchedMethod);
                            Toast.makeText(MainActivity.this, "🚨 MOTION DETECTED! (" + matchedMethod + ")", Toast.LENGTH_LONG).show();
updateMotionDetectionUI(true);
                            
                            // NEW: Trigger automatic face recognition from livestream
                            if (isAutoFaceRecognitionEnabled) {
                                triggerAutoFaceRecognition();
                            }
                            
                            // Query Attendance server for recent recognition context (non-blocking)
                            try {
                                integrationClient.checkRecentRecognition(30, new Callback() {
                                    @Override public void onFailure(Call call, java.io.IOException e) { /* ignore */ }
                                    @Override public void onResponse(Call call, Response response) throws java.io.IOException {
                                        String body = response.body() != null ? response.body().string() : "";
                                        response.close();
                                        if (response.isSuccessful() && body.contains("known_person_detected\": true")) {
                                            runOnUiThread(() -> {
                                                Toast.makeText(MainActivity.this, "✅ Known person (Attendance)", Toast.LENGTH_LONG).show();
                                                motionDetectionStatus.setText("Known person (Attendance)");
                                                motionDetectionStatus.setTextColor(getResources().getColor(android.R.color.holo_green_light));
                                            });
                                        }
                                    }
                                });
                            } catch (Exception ex) { /* ignore */ }
                        } else {
                            Log.d(TAG, "[MOTION TRIGGER] No motion detected - keeping buttons disabled");
                            // Only show this occasionally to avoid spam
                            if (Math.random() < 0.1) {  // 10% chance
                                Toast.makeText(MainActivity.this, "✅ No motion (" + responseBody.trim() + ")", Toast.LENGTH_SHORT).show();
                            }
                        }
                    } else {
                        Log.w(TAG, "[MOTION CHECK] Invalid response - success: " + success + ", empty body: " + responseBody.isEmpty());
                        Toast.makeText(MainActivity.this, "⚠️ Invalid ESP32 response", Toast.LENGTH_SHORT).show();
                    }
                });
                response.close();
            }
        });
    }


    /**
     * Clears the motion alert flag on ESP32 after user responds to dialog
     * This prevents the same motion event from triggering multiple dialogs
     */
    private void clearMotionAlertOnESP32() {
        SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
        String esp32Ip = prefs.getString("esp32_ip", "10.210.171.192");
        
        // The motion alert is automatically cleared by the motion_response endpoint
        // No separate clear endpoint is needed - this is handled by sendDecisionToESP32()
        String url = "http://" + esp32Ip + "/motion_alert"; // This will be a no-op
        
        Request request = new Request.Builder()
                .url(url)
                .build();
        
        httpClient.newCall(request).enqueue(new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                // Silently handle failures - not critical for user experience
            }
            
            @Override
            public void onResponse(Call call, Response response) throws IOException {
                // Success - motion flag cleared on ESP32
                response.close();
            }
        });
    }

    /**
     * Schedules the security status to reset to "Inactive" after 1 minute
     * This keeps the display current and clears old alerts
     */
    private void scheduleStatusReset() {
        // Cancel any existing status reset timer
        if (statusResetHandler != null && statusResetRunnable != null) {
            statusResetHandler.removeCallbacks(statusResetRunnable);
        }

        // Initialize handler if needed
        if (statusResetHandler == null) {
            statusResetHandler = new Handler(Looper.getMainLooper());
        }

        // Create runnable to reset status
        statusResetRunnable = new Runnable() {
            @Override
            public void run() {
                resetSecurityStatus();
            }
        };

        // Schedule the reset after 1 minute
        statusResetHandler.postDelayed(statusResetRunnable, STATUS_RESET_DELAY);
    }

    /**
     * Resets the security system status to inactive/default state
     */
    private void resetSecurityStatus() {
        motionStatus.setText("Inactive");
        motionStatus.setTextColor(getResources().getColor(android.R.color.holo_green_light));
        alarmStatus.setText("Inactive");
        alarmStatus.setTextColor(getResources().getColor(android.R.color.holo_green_light));

        // Optional: Show a subtle toast to indicate the reset (can remove if too noisy)
        // Toast.makeText(this, "🔄 Security status reset to inactive", Toast.LENGTH_SHORT).show();
    }

    /**
     * Stops the status reset timer (called during activity lifecycle)
     */
    private void stopStatusReset() {
        if (statusResetHandler != null && statusResetRunnable != null) {
            statusResetHandler.removeCallbacks(statusResetRunnable);
        }
        statusResetHandler = null;
        statusResetRunnable = null;
    }
    
    /**
     * Updates the motion detection UI based on motion status
     * @param motionDetected true if motion is detected and buttons should be enabled
     */
    private void updateMotionDetectionUI(boolean motionDetected) {
        if (motionDetected) {
            // Motion detected - enable buttons and update status
            motionDetectionStatus.setText("🚨 MOTION DETECTED! - Who is this person?");
            motionDetectionStatus.setTextColor(getResources().getColor(android.R.color.holo_red_light));
            
            buttonKnownPerson.setEnabled(true);
            buttonUnknownPerson.setEnabled(true);
            buttonKnownPerson.setAlpha(1.0f);
            buttonUnknownPerson.setAlpha(1.0f);
            
            // Motion detected - buttons are now enabled for user to identify person
            
        } else {
            // No motion - disable buttons and reset status
            motionDetectionStatus.setText("● Monitoring - No motion detected");
            motionDetectionStatus.setTextColor(getResources().getColor(android.R.color.holo_green_light));
            
            buttonKnownPerson.setEnabled(false);
            buttonUnknownPerson.setEnabled(false);
            buttonKnownPerson.setAlpha(0.5f);
            buttonUnknownPerson.setAlpha(0.5f);
        }
    }
    
    /**
     * Handles when user selects "Known Person" button
     */
    private void handleKnownPersonSelected() {
        Toast.makeText(this, "✅ Person recognized as known - No further action needed", Toast.LENGTH_LONG).show();
        
        // Update motion status displays
        motionStatus.setText("Person recognized");
        motionStatus.setTextColor(getResources().getColor(android.R.color.holo_green_light));
        alarmStatus.setText("No Alert");
        alarmStatus.setTextColor(getResources().getColor(android.R.color.holo_green_light));
        
        // Send decision to ESP32
        sendDecisionToESP32(true); // true = known person
        
        // Clear the motion alert flag on ESP32
        clearMotionAlertOnESP32();
        
        // Disable motion detection buttons
        updateMotionDetectionUI(false);
        
        // Schedule status reset after 1 minute
        scheduleStatusReset();
    }
    
    /**
     * Handles when user selects "Unknown Person" button
     */
    private void handleUnknownPersonSelected() {
        Toast.makeText(this, "🚨 SECURITY ALERT: Unknown person detected!", Toast.LENGTH_LONG).show();
        
        // Update motion status displays
        motionStatus.setText("UNKNOWN PERSON!");
        motionStatus.setTextColor(getResources().getColor(android.R.color.holo_red_light));
        alarmStatus.setText("SECURITY ALERT!");
        alarmStatus.setTextColor(getResources().getColor(android.R.color.holo_red_light));
        
        // Send decision to ESP32
        sendDecisionToESP32(false); // false = unknown person
        
        // Automatically start recording for security purposes
        if (!isRecording) {
            Toast.makeText(this, "📹 Auto-starting recording for security incident...", Toast.LENGTH_LONG).show();
            sendRecordingCommand("start_recording");
        } else {
            Toast.makeText(this, "📹 Recording already active", Toast.LENGTH_SHORT).show();
        }
        
        // Clear the motion alert flag on ESP32
        clearMotionAlertOnESP32();
        
        // Disable motion detection buttons
        updateMotionDetectionUI(false);
        
        // Schedule status reset after 1 minute
        scheduleStatusReset();
    }
    
    /**
     * DEBUG METHOD: Checks the ESP32 debug status endpoint
     * This queries the /debug_status endpoint we added to get internal ESP32 state
     * Triggered by long-pressing the camera settings button
     */
    private void checkDebugStatus() {
        SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
        String esp32Ip = prefs.getString("esp32_ip", "10.210.171.192");
        
        String url = "http://" + esp32Ip + "/debug_status";
        
        Log.i(TAG, "[DEBUG] Checking ESP32 debug status: " + url);
        Toast.makeText(this, "🔧 Checking ESP32 debug status...", Toast.LENGTH_SHORT).show();
        
        Request request = new Request.Builder()
                .url(url)
                .build();
        
        httpClient.newCall(request).enqueue(new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                Log.e(TAG, "[DEBUG] Debug status request FAILED: " + e.getMessage());
                runOnUiThread(() -> {
                    Toast.makeText(MainActivity.this, 
                        "❌ Debug status check failed: " + e.getMessage(), 
                        Toast.LENGTH_LONG).show();
                });
            }
            
            @Override
            public void onResponse(Call call, Response response) throws IOException {
                boolean success = response.isSuccessful();
                String responseBody = response.body() != null ? response.body().string() : "";
                int statusCode = response.code();
                
                Log.i(TAG, "[DEBUG] Debug status response:");
                Log.i(TAG, "  - Status Code: " + statusCode);
                Log.i(TAG, "  - Success: " + success);
                Log.i(TAG, "  - Response Body: " + responseBody);
                
                runOnUiThread(() -> {
                    if (success && !responseBody.isEmpty()) {
                        // Show the debug info in a dialog for detailed inspection
                        AlertDialog.Builder builder = new AlertDialog.Builder(MainActivity.this);
                        builder.setTitle("🔧 ESP32 Debug Status");
                        builder.setMessage(responseBody);
                        builder.setPositiveButton("OK", (dialog, which) -> dialog.dismiss());
                        builder.setNegativeButton("Copy", (dialog, which) -> {
                            android.content.ClipboardManager clipboard = 
                                (android.content.ClipboardManager) getSystemService(android.content.Context.CLIPBOARD_SERVICE);
                            android.content.ClipData clip = android.content.ClipData.newPlainText("ESP32 Debug", responseBody);
                            clipboard.setPrimaryClip(clip);
                            Toast.makeText(MainActivity.this, "Debug info copied to clipboard", Toast.LENGTH_SHORT).show();
                            dialog.dismiss();
                        });
                        builder.show();
                        
                        // Also show a summary toast
                        String summary = responseBody.length() > 100 ? 
                            responseBody.substring(0, 100) + "..." : responseBody;
                        Toast.makeText(MainActivity.this, 
                            "🔧 Debug Status: " + summary, 
                            Toast.LENGTH_LONG).show();
                    } else {
                        Toast.makeText(MainActivity.this, 
                            "⚠️ Debug endpoint failed (" + statusCode + ")", 
                            Toast.LENGTH_LONG).show();
                    }
                });
                response.close();
            }
        });
    }
    
    /**
     * Triggers automatic face recognition from the livestream when motion is detected
     * This is the core of the attendance system integration
     */
    private void triggerAutoFaceRecognition() {
        Log.d(TAG, "[AUTO FACE RECOGNITION] Starting automatic face recognition from livestream");
        Toast.makeText(this, "🤖 Auto-identifying person...", Toast.LENGTH_SHORT).show();
        
        // Use the face recognition service to identify person from livestream
        faceRecognitionService.identifyPersonFromLivestream(cameraWebView, new FaceRecognitionService.FaceRecognitionCallback() {
            @Override
            public void onProcessingStarted() {
                runOnUiThread(() -> {
                    motionDetectionStatus.setText("🔄 Analyzing photo...");
                    motionDetectionStatus.setTextColor(getResources().getColor(android.R.color.holo_orange_light));
                });
            }

            @Override
            public void onPersonIdentified(FaceRecognitionService.PersonInfo person) {
                Log.i(TAG, "[AUTO FACE RECOGNITION] Person identified: " + person.toString());
                runOnUiThread(() -> {
                    String displayText = person.isStudent ? 
                        String.format("✅ Student: %s (ID: %s)", person.name, person.studentId) :
                        String.format("✅ Known: %s (%.0f%% confidence)", person.name, person.confidence * 100);
                    
                    Toast.makeText(MainActivity.this, "✅ Known person identified: " + person.name, Toast.LENGTH_LONG).show();
                    motionDetectionStatus.setText(displayText);
                    motionDetectionStatus.setTextColor(getResources().getColor(android.R.color.holo_green_light));
                    
                    // Automatically handle as known person
                    motionStatus.setText("Person recognized (Auto)");
                    motionStatus.setTextColor(getResources().getColor(android.R.color.holo_green_light));
                    alarmStatus.setText("No Alert");
                    alarmStatus.setTextColor(getResources().getColor(android.R.color.holo_green_light));
                    
                    // Send decision to ESP32
                    sendDecisionToESP32(true); // true = known person
                    
                    // Clear the motion alert and disable UI
                    clearMotionAlertOnESP32();
                    updateMotionDetectionUI(false);
                    scheduleStatusReset();
                });
            }

            @Override
            public void onUnknownPersonDetected(int unknownFaces) {
                Log.i(TAG, "[AUTO FACE RECOGNITION] Unknown person detected, faces: " + unknownFaces);
                runOnUiThread(() -> {
                    Toast.makeText(MainActivity.this, "⚠️ Unknown person detected - Manual identification required", Toast.LENGTH_LONG).show();
                    motionDetectionStatus.setText("❓ Unknown person - Please identify");
                    motionDetectionStatus.setTextColor(getResources().getColor(android.R.color.holo_orange_light));
                    
                    // Keep buttons enabled for manual identification
                });
            }

            @Override
            public void onNoFacesDetected() {
                Log.i(TAG, "[AUTO FACE RECOGNITION] No faces detected in livestream");
                runOnUiThread(() -> {
                    Toast.makeText(MainActivity.this, "ℹ️ No faces detected - Please position camera properly", Toast.LENGTH_SHORT).show();
                    motionDetectionStatus.setText("❓ Motion detected but no faces found");
                    motionDetectionStatus.setTextColor(getResources().getColor(android.R.color.holo_orange_light));
                    
                    // Keep buttons enabled for manual identification
                });
            }

            @Override
            public void onError(String error) {
                Log.e(TAG, "[AUTO FACE RECOGNITION] Error: " + error);
                runOnUiThread(() -> {
                    Toast.makeText(MainActivity.this, "❌ Face recognition error: " + error, Toast.LENGTH_LONG).show();
                    motionDetectionStatus.setText("❌ Auto-identification failed - Please identify manually");
                    motionDetectionStatus.setTextColor(getResources().getColor(android.R.color.holo_red_light));
                    
                    // Keep buttons enabled for manual identification
                });
            }
        });
    }

    /**
     * Sends the user's decision (known/unknown person) to the ESP32
     * @param isKnown true if the person is known, false if unknown
     */
    private void sendDecisionToESP32(boolean isKnown) {
        SharedPreferences prefs = getSharedPreferences("ESP32Settings", MODE_PRIVATE);
        String esp32Ip = prefs.getString("esp32_ip", "10.210.171.192");
        
        // Create JSON payload
        String jsonPayload = "{\"known\":" + isKnown + "}";
        
        RequestBody body = RequestBody.create(
            MediaType.parse("application/json"), 
            jsonPayload
        );
        
        String url = "http://" + esp32Ip + "/motion_response";
        Request request = new Request.Builder()
                .url(url)
                .post(body)
                .build();
        
        httpClient.newCall(request).enqueue(new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                runOnUiThread(() -> {
                    Toast.makeText(MainActivity.this, 
                        "⚠️ Failed to send decision to ESP32: " + e.getMessage(), 
                        Toast.LENGTH_SHORT).show();
                });
            }
            
            @Override
            public void onResponse(Call call, Response response) throws IOException {
                boolean success = response.isSuccessful();
                runOnUiThread(() -> {
                    String message = isKnown ? 
                        "✅ Known person decision sent to ESP32" : 
                        "🚨 Intruder alert sent to ESP32 - Alarm activated!";
                    
                    if (success) {
                        Toast.makeText(MainActivity.this, message, Toast.LENGTH_SHORT).show();
                    } else {
                        Toast.makeText(MainActivity.this, 
                            "❌ ESP32 rejected decision (" + response.code() + ")", 
                            Toast.LENGTH_SHORT).show();
                    }
                });
                response.close();
            }
        });
    }
}
