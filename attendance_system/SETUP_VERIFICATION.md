# Face Recognition Setup Checklist

Use this checklist to ensure your face recognition attendance system is ready to use.

## Prerequisites
- [ ] Python 3.7+ installed
- [ ] `pip` package manager available
- [ ] Webcam connected and working
- [ ] Project files in place

## Installation & Dependencies
- [ ] Run `pip install -r requirements.txt` (installs OpenCV, NumPy, Pandas, etc.)
- [ ] Verify installation with `python diagnose_face_recognition.py`
- [ ] All checks should pass (or show exactly what to fix)

## Dataset Setup
- [ ] `dataset/` folder exists (auto-created if missing)
- [ ] At least one `.jpg` file in `dataset/` folder
- [ ] Each file is named `<RFID>.jpg` (e.g., `23951A04M3.jpg`)
- [ ] Each JPG contains a clear, front-facing face image

## Adding Students
For each RFID you want to add:
```bash
python add_student.py <RFID>
```

Checklist for each student:
- [ ] RFID entered correctly
- [ ] Face is clearly visible in camera
- [ ] Good lighting (no harsh shadows)
- [ ] Face directly facing camera
- [ ] Face takes up 30-50% of image
- [ ] SPACE pressed when "Face Detected" appears
- [ ] Confirmation message shows success

## Camera Testing
- [ ] Camera detected and accessible
- [ ] Run `python diagnose_face_recognition.py` → Camera accessibility test passes
- [ ] No other applications using camera during testing
- [ ] Camera permissions granted in system settings

## Manual Testing
- [ ] Run `python attendance.py`
- [ ] Enter an RFID (e.g., `23951A04M3`)
- [ ] When your face appears on screen, press SPACE
- [ ] System recognizes your face and marks attendance
- [ ] Returns success message

## Server Operation
- [ ] `python server.py` runs without errors
- [ ] Server listens on `http://localhost:5000` (or configured port)
- [ ] Web interface loads at `http://localhost:5000`
- [ ] Login with credentials

## Web Interface Usage
- [ ] Navigate to Admin Dashboard
- [ ] Enter RFID number in "Mark Attendance (Face Recognition)"
- [ ] Click "Start Face Recognition"
- [ ] Look at camera when prompted
- [ ] Face is recognized and attendance is marked
- [ ] Success message appears
- [ ] Attendance records show up in "Attendance Records" table

## Common Failure Scenarios - Verify These

### Scenario 1: "No faces detected in image"
Check:
- [ ] Image file exists and is readable (try opening it manually)
- [ ] Image contains a clear face
- [ ] Face detector can find faces (run `diagnose_face_recognition.py`)
- [ ] If fails: Delete image and re-capture with better conditions

### Scenario 2: "RFID not found in dataset"
Check:
- [ ] RFID file exists: `ls dataset/<RFID>.jpg`
- [ ] Filename matches exactly (case-sensitive on Linux)
- [ ] File has `.jpg` extension (not `.JPG` unless system handles it)
- [ ] If missing: Run `python add_student.py <RFID>`

### Scenario 3: "Camera not accessible"
Check:
- [ ] Camera device is plugged in and powered
- [ ] Device Manager / System Report shows camera
- [ ] No other app using camera (Zoom, Teams, etc.)
- [ ] Application has camera permissions
- [ ] On Linux: `groups $USER` includes `video`
- [ ] Try: Restart application or restart system

### Scenario 4: "Attendance marked but doesn't show in system"
Check:
- [ ] Same RFID not marked twice on same day (expected behavior)
- [ ] `attendance.csv` file exists
- [ ] Attendance record was actually written to file
- [ ] Refresh page to see latest attendance

## Performance Optimization

- [ ] Image quality is good (clear, not blurry)
- [ ] Lighting is consistent
- [ ] Face images are consistently positioned
- [ ] Dataset has <100 students (for reasonable performance)

## Backup & Maintenance

- [ ] Regular backup of `attendance.csv`
- [ ] Backup of `dataset/` folder (contains face images)
- [ ] Outdated/incorrect face images deleted regularly
- [ ] System tested weekly

## Documentation

- [ ] `DEBUG_ATTENDANCE_ERROR.md` - Quick error reference
- [ ] `FACE_RECOGNITION_TROUBLESHOOTING.md` - Detailed troubleshooting
- [ ] This checklist - Setup verification

## Security Considerations

- [ ] Face images stored only on server (not transmitted unnecessarily)
- [ ] Attendance records access controlled by login
- [ ] Database/CSV files protected with appropriate permissions
- [ ] Regular cleanup of old images

## Final Verification

Run the complete diagnostic:
```bash
python diagnose_face_recognition.py
```

Expected output:
```
✓ OpenCV installed
✓ NumPy installed
✓ Pandas installed
✓ Flask installed
✓ Dataset folder exists
✓ JPG files found
✓ Face detected in images
✓ Camera accessible
```

---

### All Done? 

You're ready to use face recognition attendance! 

🎉 Start the server: `python server.py`
🎉 Go to: `http://localhost:5000`
🎉 Login and start marking attendance

**Problem?** Reference `DEBUG_ATTENDANCE_ERROR.md` for quick fixes!
