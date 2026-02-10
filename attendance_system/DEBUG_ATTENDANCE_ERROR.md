# Quick Debugging Steps for "Attendance Not Marked" Error

## The Error You're Seeing
```
"Attendance not marked. Check camera access and ensure face images exist in dataset folder."
```

## Immediate Action Plan

### Step 1: Run the Diagnostic Tool (5 minutes)
This will identify exactly what's wrong:

```bash
cd attendance_system
python diagnose_face_recognition.py
```

The tool will check:
- ✓ Python packages installed
- ✓ Dataset folder exists
- ✓ Face images can be detected
- ✓ Camera is accessible
- ✓ Detailed error messages

### Step 2: Based on Diagnostic Results

**If it says "No JPG files found in dataset folder":**
```bash
python add_student.py 23951A04M3
```
Then make sure:
1. Your face appears clearly in the captured image
2. Good lighting (no shadows on your face)
3. Face takes up 30-50% of the window

**If it says "No faces detected in image":**
1. Delete the image: `rm dataset/23951A04M3.jpg`
2. Re-capture with better lighting/position
3. Ensure face is visible and clear

**If it says "Camera not accessible":**
- Windows: Run as Administrator, check Device Manager
- Linux: Add to video group: `sudo usermod -aG video $USER`
- Mac: Check System Preferences → Security & Privacy → Camera
- All: Close other apps using camera (Zoom, Teams, etc.)

### Step 3: Test Manually

```bash
python attendance.py
# When prompted, enter: 23951A04M3
# Look at camera
# Press SPACE to capture when face detected
# Press ESC to exit
```

### Step 4: Restart and Try Again

```bash
python server.py
# Then go to web interface and try face recognition again
```

## Still Not Working?

1. **Check the terminal output** where `python server.py` is running
   - Look for `[DEBUG]` and `[ERROR]` messages
   - These tell you exactly what's happening

2. **Read FACE_RECOGNITION_TROUBLESHOOTING.md** in the project root

3. **Verify dataset folder**:
   ```bash
   ls -la dataset/  # Linux/Mac
   dir dataset\     # Windows
   ```
   Should show files like: `23951A04M3.jpg`

## The Most Common Issue

**90% of the time, this is the problem:**
- The JPG file in the dataset folder doesn't have a detectable face
- Either no face in the image, or image is corrupted

**The fix:**
```bash
rm dataset/23951A04M3.jpg
python add_student.py 23951A04M3
```
Follow the on-screen instructions carefully - make sure your face is clearly visible!

## What Works?

✓ Clear, front-facing face image  
✓ Good lighting (indoors is fine)  
✓ Camera working and accessible  
✓ Correct RFID entered in web interface  
✓ Face images saved as `<RFID>.jpg` in dataset folder  

---

**Next Step:** Run `python diagnose_face_recognition.py` right now!
