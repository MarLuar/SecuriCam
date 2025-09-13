# Windows dlib CMake Installation Fix

## Problem
When installing face_recognition or dlib on Windows, you get an error like:
```
ERROR: CMake must be installed to build dlib
```

## Solutions

### Option 1: Install CMake via Official Installer (Easiest)

1. **Download CMake:**
   - Go to: https://cmake.org/download/
   - Download "Windows x64 Installer" (cmake-3.x.x-windows-x86_64.msi)

2. **Install CMake:**
   - Run the installer
   - ✅ **IMPORTANT:** Check "Add CMake to system PATH for all users" during installation
   - Complete the installation

3. **Restart Command Prompt/PowerShell**
   - Close all command windows
   - Open new Command Prompt as Administrator

4. **Verify CMake Installation:**
   ```cmd
   cmake --version
   ```

5. **Install Visual Studio Build Tools:**
   ```cmd
   # Download and install Visual Studio Build Tools 2022
   # Or install Visual Studio Community (free)
   ```

6. **Install dlib and face_recognition:**
   ```cmd
   pip install cmake
   pip install dlib
   pip install face_recognition
   ```

### Option 2: Install via pip (Sometimes Works)

```cmd
pip install cmake
pip install dlib
pip install face_recognition
```

### Option 3: Use conda (Recommended for Complex Dependencies)

1. **Install Anaconda/Miniconda:**
   - Download from: https://www.anaconda.com/download/

2. **Create new environment:**
   ```cmd
   conda create -n facerecog python=3.9
   conda activate facerecog
   ```

3. **Install packages:**
   ```cmd
   conda install -c conda-forge dlib
   conda install -c conda-forge face_recognition
   conda install flask requests pillow
   ```

### Option 4: Use Pre-compiled Wheels

1. **Install from pre-compiled wheels:**
   ```cmd
   pip install --upgrade pip
   pip install dlib --no-cache-dir
   pip install face_recognition
   ```

### Option 5: WSL (Windows Subsystem for Linux)

If nothing else works, use WSL:

1. **Install WSL2:**
   ```cmd
   wsl --install
   ```

2. **Install Ubuntu:**
   ```cmd
   wsl --install -d Ubuntu
   ```

3. **In Ubuntu/WSL:**
   ```bash
   sudo apt update
   sudo apt install python3-pip cmake
   pip3 install face_recognition
   ```

## Verification Test

After installation, test with this Python script:

```python
# test_face_recognition.py
try:
    import face_recognition
    import dlib
    print("✅ SUCCESS: face_recognition and dlib installed correctly!")
    print(f"face_recognition version: {face_recognition.__version__}")
    print(f"dlib version: {dlib.version}")
except ImportError as e:
    print(f"❌ ERROR: {e}")
```

Run test:
```cmd
python test_face_recognition.py
```

## Common Issues & Fixes

### Issue 1: "Microsoft Visual C++ 14.0 is required"
**Solution:** Install Visual Studio Build Tools 2022 (free)

### Issue 2: "No module named '_dlib_pybind11'"
**Solution:** 
```cmd
pip uninstall dlib
pip install --no-cache-dir dlib
```

### Issue 3: CMake not found after installation
**Solution:** 
- Restart command prompt
- Add CMake to PATH manually: `C:\Program Files\CMake\bin`

### Issue 4: Permission denied
**Solution:** Run Command Prompt as Administrator

## Quick Start Commands (Copy-Paste)

```cmd
# Method 1: Direct installation
pip install cmake
pip install dlib
pip install face_recognition flask requests pillow opencv-python

# Method 2: If Method 1 fails, try conda
conda install -c conda-forge dlib face_recognition flask requests pillow opencv-python

# Method 3: Force reinstall
pip uninstall dlib face_recognition
pip install --no-cache-dir dlib
pip install face_recognition
```

## Troubleshooting Steps

1. ✅ Install CMake with PATH option checked
2. ✅ Install Visual Studio Build Tools
3. ✅ Restart command prompt
4. ✅ Run as Administrator
5. ✅ Try conda instead of pip
6. ✅ Use WSL as last resort

## ESP32 Security System Windows Setup

After fixing dlib, follow these steps:

1. **Clone/Download the project**
2. **Install Python dependencies:**
   ```cmd
   cd esp32-security-system
   pip install -r requirements_windows.txt
   ```
3. **Run the face recognition server:**
   ```cmd
   cd portable_face_recognition
   python app.py
   ```
4. **Test ESP32 integration:**
   ```cmd
   python test_integration.py --esp32-ip 10.210.171.192
   ```

---
**Need help?** Try the conda method first - it's usually the most reliable on Windows!
