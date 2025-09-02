package com.security.esp32cam.utils;

import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.util.Log;
import android.webkit.WebView;

/**
 * Utility class for capturing photos from WebView livestream
 * Used for face recognition integration with attendance system
 */
public class WebViewPhotoCapture {
    private static final String TAG = "WebViewPhotoCapture";

    public interface PhotoCaptureCallback {
        void onPhotoCaptured(Bitmap bitmap);
        void onCaptureError(String error);
    }

    /**
     * Captures the current frame from the WebView livestream
     * @param webView The WebView displaying the livestream
     * @param callback Callback to handle the captured photo
     */
    public static void capturePhoto(WebView webView, PhotoCaptureCallback callback) {
        if (webView == null) {
            callback.onCaptureError("WebView is null");
            return;
        }

        try {
            Log.d(TAG, "Attempting to capture WebView content");
            
            // Get the WebView's dimensions
            int width = webView.getWidth();
            int height = webView.getHeight();
            
            if (width <= 0 || height <= 0) {
                callback.onCaptureError("Invalid WebView dimensions: " + width + "x" + height);
                return;
            }

            Log.d(TAG, "WebView dimensions: " + width + "x" + height);

            // Create bitmap and canvas
            Bitmap bitmap = Bitmap.createBitmap(width, height, Bitmap.Config.ARGB_8888);
            Canvas canvas = new Canvas(bitmap);
            
            // Capture the WebView content
            webView.draw(canvas);
            
            Log.d(TAG, "Successfully captured WebView content");
            callback.onPhotoCaptured(bitmap);
            
        } catch (Exception e) {
            Log.e(TAG, "Error capturing WebView photo: " + e.getMessage());
            callback.onCaptureError("Capture failed: " + e.getMessage());
        }
    }

    /**
     * Captures a photo and automatically crops to focus on the center area
     * This helps improve face recognition by focusing on the main subject
     * @param webView The WebView displaying the livestream
     * @param callback Callback to handle the captured photo
     */
    public static void capturePhotoCropped(WebView webView, PhotoCaptureCallback callback) {
        capturePhoto(webView, new PhotoCaptureCallback() {
            @Override
            public void onPhotoCaptured(Bitmap bitmap) {
                try {
                    // Crop to center 80% of the image to focus on main subject
                    int originalWidth = bitmap.getWidth();
                    int originalHeight = bitmap.getHeight();
                    
                    int cropWidth = (int) (originalWidth * 0.8);
                    int cropHeight = (int) (originalHeight * 0.8);
                    int cropX = (originalWidth - cropWidth) / 2;
                    int cropY = (originalHeight - cropHeight) / 2;
                    
                    Bitmap croppedBitmap = Bitmap.createBitmap(bitmap, cropX, cropY, cropWidth, cropHeight);
                    
                    Log.d(TAG, "Cropped image from " + originalWidth + "x" + originalHeight + 
                              " to " + cropWidth + "x" + cropHeight);
                    
                    callback.onPhotoCaptured(croppedBitmap);
                    
                    // Clean up original bitmap
                    if (!bitmap.isRecycled()) {
                        bitmap.recycle();
                    }
                } catch (Exception e) {
                    Log.e(TAG, "Error cropping bitmap: " + e.getMessage());
                    // Fallback to original bitmap
                    callback.onPhotoCaptured(bitmap);
                }
            }

            @Override
            public void onCaptureError(String error) {
                callback.onCaptureError(error);
            }
        });
    }

    /**
     * Checks if WebView is ready for photo capture
     * @param webView The WebView to check
     * @return true if ready for capture, false otherwise
     */
    public static boolean isReadyForCapture(WebView webView) {
        if (webView == null) {
            return false;
        }
        
        // Check if WebView has valid dimensions and content is loaded
        return webView.getWidth() > 0 && 
               webView.getHeight() > 0 && 
               webView.getProgress() >= 80; // At least 80% loaded
    }

    /**
     * Gets a description of the WebView's current state for debugging
     * @param webView The WebView to inspect
     * @return String describing the WebView state
     */
    public static String getWebViewState(WebView webView) {
        if (webView == null) {
            return "WebView is null";
        }
        
        return String.format("WebView State - Size: %dx%d, Progress: %d%%, URL: %s",
                webView.getWidth(), webView.getHeight(), 
                webView.getProgress(), webView.getUrl());
    }
}
