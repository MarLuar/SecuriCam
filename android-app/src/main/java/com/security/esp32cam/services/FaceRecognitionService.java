package com.security.esp32cam.services;

import android.content.Context;
import android.graphics.Bitmap;
import android.util.Log;

import com.security.esp32cam.integration.IntegrationClient;
import com.security.esp32cam.utils.WebViewPhotoCapture;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.io.IOException;

import okhttp3.Call;
import okhttp3.Callback;
import okhttp3.OkHttpClient;
import okhttp3.Response;

/**
 * Service for managing face recognition and attendance system integration
 * Handles photo capture, person identification, and attendance logging
 */
public class FaceRecognitionService {
    private static final String TAG = "FaceRecognitionService";
    
    private final Context context;
    private final IntegrationClient integrationClient;
    private final OkHttpClient httpClient;

    public interface FaceRecognitionCallback {
        void onPersonIdentified(PersonInfo person);
        void onUnknownPersonDetected(int unknownFaces);
        void onNoFacesDetected();
        void onError(String error);
        void onProcessingStarted();
    }

    /**
     * Information about an identified person
     */
    public static class PersonInfo {
        public String name;
        public String studentId;
        public String className;
        public String grade;
        public double confidence;
        public boolean isStudent;
        public boolean isPresent;

        public PersonInfo(String name, double confidence) {
            this.name = name;
            this.confidence = confidence;
        }

        @Override
        public String toString() {
            if (isStudent && studentId != null) {
                return String.format("%s (ID: %s, Class: %s, Confidence: %.1f%%)", 
                    name, studentId, className != null ? className : "Unknown", confidence * 100);
            } else {
                return String.format("%s (Confidence: %.1f%%)", name, confidence * 100);
            }
        }
    }

    public FaceRecognitionService(Context context, OkHttpClient httpClient) {
        this.context = context;
        this.httpClient = httpClient;
        this.integrationClient = new IntegrationClient(context, httpClient);
    }

    /**
     * Captures a photo from the livestream and identifies any persons in it
     * @param webView The WebView displaying the livestream
     * @param callback Callback to handle the identification results
     */
    public void identifyPersonFromLivestream(android.webkit.WebView webView, FaceRecognitionCallback callback) {
        Log.d(TAG, "Starting person identification from livestream");
        
        callback.onProcessingStarted();

        // Check if WebView is ready
        if (!WebViewPhotoCapture.isReadyForCapture(webView)) {
            Log.w(TAG, "WebView not ready for capture: " + WebViewPhotoCapture.getWebViewState(webView));
            callback.onError("Camera stream not ready. Please wait for stream to load.");
            return;
        }

        // Capture photo from livestream
        WebViewPhotoCapture.capturePhotoCropped(webView, new WebViewPhotoCapture.PhotoCaptureCallback() {
            @Override
            public void onPhotoCaptured(Bitmap bitmap) {
                Log.d(TAG, "Photo captured successfully, sending for face recognition");
                
                // Send to face recognition server
                integrationClient.identifyFromBitmap(bitmap, new Callback() {
                    @Override
                    public void onFailure(Call call, IOException e) {
                        Log.e(TAG, "Face recognition request failed: " + e.getMessage());
                        callback.onError("Face recognition failed: " + e.getMessage());
                    }

                    @Override
                    public void onResponse(Call call, Response response) throws IOException {
                        handleFaceRecognitionResponse(response, callback);
                    }
                });

                // Clean up bitmap
                if (!bitmap.isRecycled()) {
                    bitmap.recycle();
                }
            }

            @Override
            public void onCaptureError(String error) {
                Log.e(TAG, "Photo capture failed: " + error);
                callback.onError("Photo capture failed: " + error);
            }
        });
    }

    /**
     * Automatically identifies person using ESP32 snapshot (alternative method)
     * @param esp32Ip The ESP32 camera IP address
     * @param callback Callback to handle the identification results
     */
    public void identifyPersonFromEsp32(String esp32Ip, FaceRecognitionCallback callback) {
        Log.d(TAG, "Starting person identification from ESP32 snapshot");
        
        callback.onProcessingStarted();

        integrationClient.autoIdentifyForAttendance(esp32Ip, new Callback() {
            @Override
            public void onFailure(Call call, IOException e) {
                Log.e(TAG, "ESP32 face recognition failed: " + e.getMessage());
                callback.onError("ESP32 identification failed: " + e.getMessage());
            }

            @Override
            public void onResponse(Call call, Response response) throws IOException {
                handleFaceRecognitionResponse(response, callback);
            }
        });
    }

    /**
     * Checks for recent face recognitions in the attendance system
     * @param windowSeconds Time window to check (in seconds)
     * @param callback Callback to handle the results
     */
    public void checkRecentRecognitions(int windowSeconds, Callback callback) {
        Log.d(TAG, "Checking recent recognitions (last " + windowSeconds + " seconds)");
        integrationClient.checkRecentRecognition(windowSeconds, callback);
    }

    /**
     * Gets attendance statistics from the server
     * @param callback Callback to handle the stats
     */
    public void getAttendanceStats(Callback callback) {
        Log.d(TAG, "Fetching attendance statistics");
        integrationClient.getAttendanceStats(callback);
    }

    /**
     * Gets information about a specific student
     * @param studentId The student ID to query
     * @param callback Callback to handle the student info
     */
    public void getStudentInfo(String studentId, Callback callback) {
        Log.d(TAG, "Fetching student info for ID: " + studentId);
        integrationClient.getStudentStatus(studentId, callback);
    }

    /**
     * Handles the response from the face recognition server
     * @param response The HTTP response from the server
     * @param callback The callback to notify with results
     */
    private void handleFaceRecognitionResponse(Response response, FaceRecognitionCallback callback) {
        try {
            String responseBody = response.body() != null ? response.body().string() : "";
            Log.d(TAG, "Face recognition response: " + responseBody);
            
            if (!response.isSuccessful()) {
                callback.onError("Server error: " + response.code());
                return;
            }

            if (responseBody.isEmpty()) {
                callback.onError("Empty response from face recognition server");
                return;
            }

            // Parse JSON response
            JSONObject json = new JSONObject(responseBody);
            String status = json.optString("status", "");
            boolean success = "success".equals(status);
            
            if (!success) {
                String error = json.optString("error", "Unknown error");
                callback.onError("Face recognition failed: " + error);
                return;
            }

            int facesDetected = json.optInt("faces_detected", 0);
            int unknownFaces = json.optInt("unknown_faces", 0);
            // Determine if person is known based on recognized_faces array
            JSONArray recognizedFaces = json.optJSONArray("recognized_faces");
            boolean isKnownPerson = recognizedFaces != null && recognizedFaces.length() > 0;

            Log.d(TAG, String.format("Recognition result - Faces: %d, Unknown: %d, Known: %b", 
                  facesDetected, unknownFaces, isKnownPerson));

            if (facesDetected == 0) {
                callback.onNoFacesDetected();
                return;
            }

            if (!isKnownPerson || unknownFaces > 0) {
                callback.onUnknownPersonDetected(unknownFaces);
                return;
            }

            // Parse recognized faces (correct field name from server)
            if (recognizedFaces != null && recognizedFaces.length() > 0) {
                JSONObject firstPerson = recognizedFaces.getJSONObject(0);
                PersonInfo person = parsePersonInfo(firstPerson);
                callback.onPersonIdentified(person);
            } else {
                callback.onUnknownPersonDetected(unknownFaces);
            }

        } catch (JSONException e) {
            Log.e(TAG, "Error parsing face recognition response: " + e.getMessage());
            callback.onError("Failed to parse server response");
        } catch (IOException e) {
            Log.e(TAG, "Error reading response body: " + e.getMessage());
            callback.onError("Failed to read server response");
        } finally {
            response.close();
        }
    }

    /**
     * Parses person information from JSON response
     * @param personJson JSON object containing person data
     * @return PersonInfo object with parsed data
     */
    private PersonInfo parsePersonInfo(JSONObject personJson) throws JSONException {
        String name = personJson.optString("name", "Unknown");
        double confidence = personJson.optDouble("confidence", 0.0);
        boolean isStudent = personJson.optBoolean("is_student", false);
        
        PersonInfo person = new PersonInfo(name, confidence);
        person.isStudent = isStudent;
        
        // Parse student information if available
        JSONObject studentInfo = personJson.optJSONObject("student_info");
        if (studentInfo != null) {
            person.studentId = studentInfo.optString("student_id");
            person.className = studentInfo.optString("class");
            person.grade = studentInfo.optString("grade");
        }
        
        Log.d(TAG, "Parsed person info: " + person.toString());
        return person;
    }

    /**
     * Creates a summary string of the face recognition service state
     * @return String describing the service state
     */
    public String getServiceState() {
        return String.format("FaceRecognitionService - Context: %s, Client: %s", 
                context != null ? "OK" : "NULL",
                integrationClient != null ? "OK" : "NULL");
    }
}
