package com.security.esp32cam.integration;

import android.content.Context;
import android.content.SharedPreferences;
import android.graphics.Bitmap;
import android.util.Log;

import java.io.ByteArrayOutputStream;
import java.io.IOException;

import okhttp3.Call;
import okhttp3.Callback;
import okhttp3.MediaType;
import okhttp3.MultipartBody;
import okhttp3.OkHttpClient;
import okhttp3.Request;
import okhttp3.RequestBody;
import okhttp3.Response;
import okhttp3.ResponseBody;

public class IntegrationClient {
    private static final String TAG = "IntegrationClient";
    private final OkHttpClient http;
    private final Context context;

    public IntegrationClient(Context context, OkHttpClient http) {
        this.context = context;
        this.http = http != null ? http : new OkHttpClient();
    }

    private String getAttendanceServerUrl() {
        SharedPreferences prefs = context.getSharedPreferences("ESP32Settings", Context.MODE_PRIVATE);
        return prefs.getString("attendance_server_url", "http://192.168.0.100:5003");
    }

    private String getApiKey() {
        SharedPreferences prefs = context.getSharedPreferences("ESP32Settings", Context.MODE_PRIVATE);
        return prefs.getString("attendance_api_key", "test-laptop-key-123");
    }

    public void checkRecentRecognition(int windowSeconds, Callback callback) {
        String url = getAttendanceServerUrl() + "/api/security/check_recognition?window_seconds=" + windowSeconds;
        Request request = new Request.Builder()
                .url(url)
                .addHeader("X-API-Key", getApiKey())
                .build();
        http.newCall(request).enqueue(callback);
    }

    public void identifyCurrent(byte[] jpegBytes, Callback callback) {
        String url = getAttendanceServerUrl() + "/api/security/identify_current";
        RequestBody fileBody = RequestBody.create(MediaType.parse("image/jpeg"), jpegBytes);
        RequestBody body = new MultipartBody.Builder()
                .setType(MultipartBody.FORM)
                .addFormDataPart("image", "snapshot.jpg", fileBody)
                .build();
        Request request = new Request.Builder()
                .url(url)
                .post(body)
                .addHeader("X-API-Key", getApiKey())
                .build();
        http.newCall(request).enqueue(callback);
    }

    public void identifyCurrentFromEsp32(String esp32Ip, Callback callback) {
        String snapshotUrl = "http://" + esp32Ip + "/capture";
        Request snapReq = new Request.Builder().url(snapshotUrl).build();
        http.newCall(snapReq).enqueue(new Callback() {
            @Override public void onFailure(Call call, IOException e) { callback.onFailure(call, e); }
            @Override public void onResponse(Call call, Response response) throws IOException {
                if (!response.isSuccessful()) { callback.onResponse(call, response); return; }
                byte[] bytes = response.body() != null ? response.body().bytes() : null;
                response.close();
                if (bytes == null || bytes.length == 0) { callback.onFailure(call, new IOException("Empty snapshot")); return; }
                identifyCurrent(bytes, callback);
            }
        });
    }

    /**
     * Identifies a person from a bitmap captured from livestream
     * @param bitmap The bitmap image to analyze
     * @param callback Callback to handle the response
     */
    public void identifyFromBitmap(Bitmap bitmap, Callback callback) {
        Log.d(TAG, "Converting bitmap to JPEG for face recognition");
        
        // Convert bitmap to JPEG byte array
        ByteArrayOutputStream stream = new ByteArrayOutputStream();
        bitmap.compress(Bitmap.CompressFormat.JPEG, 85, stream); // 85% quality for good balance
        byte[] jpegBytes = stream.toByteArray();
        
        try {
            stream.close();
        } catch (IOException e) {
            Log.w(TAG, "Failed to close stream: " + e.getMessage());
        }
        
        Log.d(TAG, "Bitmap converted to JPEG: " + jpegBytes.length + " bytes");
        identifyCurrent(jpegBytes, callback);
    }

    /**
     * Automatically captures photo from ESP32 and identifies person for attendance integration
     * This is the main method for the attendance system integration
     * @param esp32Ip ESP32 camera IP address
     * @param callback Callback to handle the identification results
     */
    public void autoIdentifyForAttendance(String esp32Ip, Callback callback) {
        Log.d(TAG, "Starting automatic identification for attendance system");
        
        identifyCurrentFromEsp32(esp32Ip, new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                Log.e(TAG, "Auto identification failed: " + e.getMessage());
                callback.onFailure(call, e);
            }

            @Override
            public void onResponse(Call call, Response response) throws IOException {
                String body = response.body() != null ? response.body().string() : "";
                Log.d(TAG, "Auto identification response: " + body);
                
                // Create new response with the body content for callback
                Response newResponse = response.newBuilder()
                        .body(ResponseBody.create(response.body().contentType(), body))
                        .build();
                        
                callback.onResponse(call, newResponse);
            }
        });
    }

    /**
     * Gets the attendance server statistics for monitoring
     * @param callback Callback to handle the stats response
     */
    public void getAttendanceStats(Callback callback) {
        String url = getAttendanceServerUrl() + "/api/security/stats";
        Request request = new Request.Builder()
                .url(url)
                .addHeader("X-API-Key", getApiKey())
                .build();
        http.newCall(request).enqueue(callback);
    }

    /**
     * Gets information about a specific student
     * @param studentId The student ID to query
     * @param callback Callback to handle the response
     */
    public void getStudentStatus(String studentId, Callback callback) {
        String url = getAttendanceServerUrl() + "/api/security/student_status/" + studentId;
        Request request = new Request.Builder()
                .url(url)
                .addHeader("X-API-Key", getApiKey())
                .build();
        http.newCall(request).enqueue(callback);
    }
}

