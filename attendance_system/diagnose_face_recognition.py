#!/usr/bin/env python3
"""
Diagnostic script to verify face recognition setup and troubleshoot issues.
Run this to check if your system is ready for face recognition attendance.
"""

import os
import sys
import cv2

BASE_DIR = os.path.dirname(__file__)
DATASET_PATH = os.path.join(BASE_DIR, "dataset")

def check_python_modules():
    """Check if required Python modules are installed."""
    print("=" * 60)
    print("CHECKING PYTHON MODULES")
    print("=" * 60)
    
    modules_ok = True
    
    # Check OpenCV
    try:
        cv2.__version__
        print(f"✓ OpenCV installed: {cv2.__version__}")
    except Exception as e:
        print(f"✗ OpenCV not found: {e}")
        print("  Install with: pip install opencv-python")
        modules_ok = False
    
    # Check NumPy
    try:
        import numpy as np
        print(f"✓ NumPy installed: {np.__version__}")
    except Exception as e:
        print(f"✗ NumPy not found: {e}")
        print("  Install with: pip install numpy")
        modules_ok = False
    
    # Check Pandas
    try:
        import pandas as pd
        print(f"✓ Pandas installed: {pd.__version__}")
    except Exception as e:
        print(f"✗ Pandas not found: {e}")
        print("  Install with: pip install pandas")
        modules_ok = False
    
    # Check Flask
    try:
        import flask
        print(f"✓ Flask installed: {flask.__version__}")
    except Exception as e:
        print(f"✗ Flask not found: {e}")
        print("  Install with: pip install flask")
        modules_ok = False
    
    return modules_ok

def check_dataset_folder():
    """Check if dataset folder exists and contains face images."""
    print("\n" + "=" * 60)
    print("CHECKING DATASET FOLDER")
    print("=" * 60)
    
    if not os.path.isdir(DATASET_PATH):
        print(f"✗ Dataset folder does not exist: {DATASET_PATH}")
        print(f"  Creating folder...")
        os.makedirs(DATASET_PATH, exist_ok=True)
        print(f"✓ Folder created at: {DATASET_PATH}")
        return False
    
    print(f"✓ Dataset folder exists: {DATASET_PATH}")
    
    files = os.listdir(DATASET_PATH)
    jpg_files = [f for f in files if f.lower().endswith('.jpg')]
    
    print(f"  Total files: {len(files)}")
    print(f"  JPG files: {len(jpg_files)}")
    
    if jpg_files:
        print(f"\n  JPG files found:")
        for f in jpg_files:
            filepath = os.path.join(DATASET_PATH, f)
            size = os.path.getsize(filepath)
            print(f"    - {f} ({size} bytes)")
        return True
    else:
        print(f"\n✗ No JPG files found in dataset folder!")
        print(f"  Add face images using: python add_student.py <RFID>")
        return False

def check_face_detection():
    """Test if face detection works on existing images."""
    print("\n" + "=" * 60)
    print("CHECKING FACE DETECTION IN IMAGES")
    print("=" * 60)
    
    if not os.path.isdir(DATASET_PATH):
        print("✗ Dataset folder not found, skipping face detection test")
        return False
    
    files = [f for f in os.listdir(DATASET_PATH) if f.lower().endswith('.jpg')]
    
    if not files:
        print("✗ No JPG files to test")
        return False
    
    # Load face cascade
    try:
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        if face_cascade.empty():
            print("✗ Could not load face cascade classifier")
            return False
    except Exception as e:
        print(f"✗ Error loading face cascade: {e}")
        return False
    
    print(f"Testing face detection on {len(files)} image(s)...\n")
    
    valid_faces = 0
    invalid_faces = 0
    
    for filename in files:
        filepath = os.path.join(DATASET_PATH, filename)
        rfid = filename.replace('.jpg', '')
        
        img = cv2.imread(filepath)
        if img is None:
            print(f"✗ {filename}: Cannot read file (corrupted?)")
            invalid_faces += 1
            continue
        
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) == 0:
            print(f"✗ {filename} (RFID: {rfid}): No faces detected")
            print(f"    Image size: {img.shape}")
            invalid_faces += 1
        elif len(faces) > 1:
            print(f"⚠ {filename} (RFID: {rfid}): {len(faces)} faces detected (using first)")
            valid_faces += 1
        else:
            print(f"✓ {filename} (RFID: {rfid}): Face detected")
            valid_faces += 1
    
    print(f"\nSummary: {valid_faces} valid, {invalid_faces} invalid")
    return valid_faces > 0

def check_camera_access():
    """Test if camera access is working."""
    print("\n" + "=" * 60)
    print("CHECKING CAMERA ACCESS")
    print("=" * 60)
    
    try:
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("✗ Cannot access camera (index 0)")
            print("  Check:")
            print("    1. Camera device is connected")
            print("    2. Camera permissions are granted")
            print("    3. No other app is using the camera")
            return False
        
        ret, frame = cap.read()
        if not ret or frame is None:
            print("✗ Camera is accessible but cannot read frames")
            cap.release()
            return False
        
        height, width = frame.shape[:2]
        print(f"✓ Camera accessible (resolution: {width}x{height})")
        cap.release()
        return True
    except Exception as e:
        print(f"✗ Error accessing camera: {e}")
        return False

def main():
    """Run all diagnostics."""
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " FACE RECOGNITION ATTENDANCE - DIAGNOSTIC TOOL ".center(58) + "║")
    print("╚" + "=" * 58 + "╝")
    
    results = {
        "Python Modules": check_python_modules(),
        "Dataset Folder": check_dataset_folder(),
        "Face Detection": check_face_detection(),
        "Camera Access": check_camera_access(),
    }
    
    print("\n" + "=" * 60)
    print("DIAGNOSTIC SUMMARY")
    print("=" * 60)
    
    for check, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{check:.<50} {status}")
    
    print("\n" + "=" * 60)
    
    if all(results.values()):
        print("✓ Everything looks good! You're ready to use face recognition.")
    else:
        print("⚠ Some issues were found. Please fix them before retrying.")
        print("\nCommon fixes:")
        print("  1. Add face images: python add_student.py <RFID>")
        print("  2. Ensure clear face in photo (not blurry, good lighting)")
        print("  3. Check camera permissions in system settings")
        print("  4. Install missing packages: pip install -r requirements.txt")
    
    print("\n")

if __name__ == "__main__":
    main()
