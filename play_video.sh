#!/bin/bash

# ESP32 Security System - Video Player Script
# This script helps you play MJPEG files recorded by your ESP32-CAM

echo "🎬 ESP32 Security System - Video Player"
echo "========================================"

# Check if a file was provided
if [ $# -eq 0 ]; then
    echo "📁 Usage: $0 <video_file.mjpeg>"
    echo ""
    echo "📂 Example:"
    echo "   $0 video_0001.mjpeg"
    echo "   $0 /path/to/sd_card/videos/video_0001.mjpeg"
    echo ""
    exit 1
fi

VIDEO_FILE="$1"

# Check if file exists
if [ ! -f "$VIDEO_FILE" ]; then
    echo "❌ Error: Video file '$VIDEO_FILE' not found!"
    echo ""
    echo "💡 Tips:"
    echo "   • Make sure the SD card is mounted"
    echo "   • Check the file path is correct"
    echo "   • Use tab completion for file paths"
    exit 1
fi

echo "📹 Video file: $VIDEO_FILE"
echo "📊 File size: $(du -h "$VIDEO_FILE" | cut -f1)"
echo ""

# Function to try different players
play_with_mpv() {
    echo "🎯 Trying MPV player..."
    if command -v mpv >/dev/null 2>&1; then
        echo "▶️  Starting MPV..."
        echo ""
        echo "🎮 MPV Controls:"
        echo "   SPACE    - Play/Pause"
        echo "   ← →      - Seek backward/forward"
        echo "   ↑ ↓      - Volume up/down"
        echo "   f        - Toggle fullscreen"
        echo "   s        - Screenshot"
        echo "   q        - Quit"
        echo ""
        mpv "$VIDEO_FILE"
        return $?
    else
        echo "❌ MPV not available"
        return 1
    fi
}

play_with_ffplay() {
    echo "🎯 Trying FFplay..."
    if command -v ffplay >/dev/null 2>&1; then
        echo "▶️  Starting FFplay..."
        echo ""
        echo "🎮 FFplay Controls:"
        echo "   SPACE    - Play/Pause"
        echo "   ← →      - Seek backward/forward"
        echo "   ↑ ↓      - Volume up/down"
        echo "   f        - Toggle fullscreen"
        echo "   s        - Screenshot"
        echo "   q        - Quit"
        echo ""
        ffplay -window_title "ESP32 Security Video" "$VIDEO_FILE"
        return $?
    else
        echo "❌ FFplay not available"
        return 1
    fi
}

play_with_vlc() {
    echo "🎯 Trying VLC..."
    if command -v vlc >/dev/null 2>&1; then
        echo "▶️  Starting VLC..."
        vlc "$VIDEO_FILE" 2>/dev/null &
        VLC_PID=$!
        sleep 2
        
        # Check if VLC is still running
        if kill -0 $VLC_PID 2>/dev/null; then
            echo "✅ VLC started successfully!"
            echo ""
            echo "🎮 VLC Controls:"
            echo "   SPACE    - Play/Pause"
            echo "   ← →      - Seek backward/forward"
            echo "   + -      - Speed up/down"
            echo "   f        - Toggle fullscreen"
            echo "   Shift+S  - Screenshot"
            return 0
        else
            echo "❌ VLC failed to start"
            return 1
        fi
    else
        echo "❌ VLC not available"
        return 1
    fi
}

convert_to_mp4() {
    echo "🔄 Converting MJPEG to MP4 for better compatibility..."
    OUTPUT_FILE="${VIDEO_FILE%.mjpeg}.mp4"
    
    if command -v ffmpeg >/dev/null 2>&1; then
        echo "⚙️  Converting: $VIDEO_FILE -> $OUTPUT_FILE"
        ffmpeg -i "$VIDEO_FILE" -c:v libx264 -preset fast -crf 23 "$OUTPUT_FILE" -y
        
        if [ $? -eq 0 ] && [ -f "$OUTPUT_FILE" ]; then
            echo "✅ Conversion successful!"
            echo "📁 MP4 file: $OUTPUT_FILE"
            echo ""
            echo "🎬 Now trying to play MP4 version..."
            play_with_mpv "$OUTPUT_FILE" || play_with_vlc "$OUTPUT_FILE"
        else
            echo "❌ Conversion failed"
            return 1
        fi
    else
        echo "❌ FFmpeg not available for conversion"
        return 1
    fi
}

# Try players in order of preference
echo "🚀 Attempting to play video..."
echo ""

# Try MPV first (usually most reliable)
if play_with_mpv; then
    echo "✅ Video played successfully with MPV!"
    exit 0
fi

echo ""

# Try FFplay second
if play_with_ffplay; then
    echo "✅ Video played successfully with FFplay!"
    exit 0
fi

echo ""

# Try VLC third
if play_with_vlc; then
    echo "✅ Video played successfully with VLC!"
    exit 0
fi

echo ""
echo "⚠️  All players failed with the original MJPEG file."
echo "🔄 Attempting to convert to MP4 format..."
echo ""

# Try conversion as last resort
if convert_to_mp4; then
    echo "✅ Video conversion and playback successful!"
    exit 0
fi

echo ""
echo "❌ All playback methods failed."
echo ""
echo "🛠️  Troubleshooting suggestions:"
echo "   1. Check if the MJPEG file is valid:"
echo "      file '$VIDEO_FILE'"
echo ""
echo "   2. Try playing with browsers:"
echo "      firefox '$VIDEO_FILE'"
echo ""
echo "   3. Check video info:"
echo "      ffprobe '$VIDEO_FILE'"
echo ""
echo "   4. Manual conversion:"
echo "      ffmpeg -i '$VIDEO_FILE' -c:v libx264 output.mp4"
echo ""

exit 1
