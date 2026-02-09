# SAMVIDHA Smart Attendance System - Quick Start Guide

## 🚀 Starting the System

1. Open terminal in `d:\project\attendance_system`
2. Run: `D:\project\.venv\Scripts\python.exe server.py`
3. Open browser: **http://127.0.0.1:5000**

---

## 👥 User Login Credentials

### 1️⃣ **Admin** - Basic RFID + Face Attendance
```
Username: admin
Password: admin@123
```
**Use Case**: Standard attendance with RFID card verification

**How to Use**:
1. Login with admin credentials
2. Enter student's RFID number
3. Click "Start Attendance"
4. Camera opens → Student shows face
5. System matches face with RFID → Attendance marked
6. Press ESC to close camera

**Data Stored**: `attendance.csv` (RFID, Date, Time)

---

### 2️⃣ **Admin1** - Enhanced College Management Dashboard
```
Username: admin1
Password: admin1@123
```
**Use Case**: Full college attendance management with analytics

**Features**:
- 📊 **Dashboard Statistics**: Total records, Today's count, Unique students
- 🔍 **Advanced Filtering**: By date range, specific student
- 📥 **CSV Export**: Download attendance data
- 🗑️ **Delete Records**: Remove incorrect entries
- 📋 **Student Summary**: Attendance count per student

**How to Use**:
1. Login with admin1 credentials
2. View statistics cards at top
3. Use date pickers to filter records
4. Click student RFID to see their records only
5. Click "Export CSV" to download data
6. Click delete button (🗑️) on any record to remove it

---

### 3️⃣ **Admin3** - Face-Only Scanning (No RFID Required!)
```
Username: admin3
Password: admin3@123
```
**Use Case**: Classroom attendance without RFID cards - just camera scanning

**Key Feature**: 🎥 **NO RFID NEEDED** - Direct face recognition!

**How to Use**:
1. Login with admin3 credentials
2. Select Period (1-6) from dropdown
3. Click "Start Face Scanning"
4. Camera opens automatically
5. System continuously scans and recognizes ALL faces in view
6. Shows StudentID, Name, Time, Date, Period
7. Press ESC when done
8. View attendance table below

**What Happens**:
- Camera detects multiple faces simultaneously
- Matches each face against dataset
- Marks attendance with student name
- Stores: StudentID, Name, Date, Time, Period
- No RFID input needed!

**Data Stored**: `attendance_admin3.csv` (StudentID, Name, Date, Time, Period)

**Example Output**:
```
StudentID | Name            | Date       | Time     | Period
101       | Sample Student 1| 2024-01-15 | 09:30:45 | 1
102       | Sample Student 2| 2024-01-15 | 09:30:47 | 1
```

---

### 4️⃣ **Face** - Student Face Registration Portal
```
Username: face
Password: face123
```
**Use Case**: Register new students and capture their face photos

**How to Use**:

**Step 1: Register Student**
1. Login with face/face123
2. Enter Student ID (e.g., 103)
3. Enter Student Name (e.g., "John Doe")
4. Click "Register Student"
5. Student added to database

**Step 2: Capture Face Photo**
1. Keep the Student ID in the field
2. Click "Capture Face Photo"
3. Camera opens with preview
4. Position face in frame (good lighting!)
5. Press **SPACE** to capture photo
6. Press **ESC** to cancel
7. Photo saved to `dataset/103.jpg`

**Step 3: Verify**
- Check "Registered Students" list
- Should show "✓ Photo Captured"
- Student now available for Admin3 face scanning!

---

## 📁 File Structure

```
attendance_system/
├── dataset/              ← Face photos: 101.jpg, 102.jpg, etc.
├── students.json         ← Student ID → Name mapping
├── attendance.csv        ← Admin/Admin1 RFID attendance
├── attendance_admin3.csv ← Admin3 face-only attendance
└── web/                  ← HTML/CSS/JS dashboards
```

---

## 🔄 Workflow Examples

### Scenario 1: Traditional RFID + Face Attendance
1. **Admin** logs in
2. Student swipes RFID card → Admin enters RFID
3. Camera verifies student's face
4. Attendance marked in `attendance.csv`

### Scenario 2: Modern Face-Only Attendance
1. **Admin3** logs in
2. Selects Period 1
3. Clicks "Start Face Scanning"
4. All students in classroom get scanned automatically
5. No RFID cards needed!
6. Attendance marked in `attendance_admin3.csv` with names and period

### Scenario 3: New Student Registration
1. **Face user** logs in
2. Registers Student ID 105 with name "Jane Smith"
3. Captures face photo
4. Student now appears in Admin3 scanning system
5. Can mark attendance immediately

---

## 🎯 Key Differences

| Feature | Admin | Admin1 | Admin3 | Face |
|---------|-------|--------|--------|------|
| RFID Required | ✅ Yes | ✅ Yes | ❌ No | N/A |
| Face Scan | ✅ Yes | ✅ Yes | ✅ Yes | ✅ Capture |
| Statistics | ❌ No | ✅ Yes | ✅ Yes | ❌ No |
| Period Tracking | ❌ No | ❌ No | ✅ Yes | N/A |
| Student Names | ❌ No | ❌ No | ✅ Yes | ✅ Register |
| Delete Records | ❌ No | ✅ Yes | ❌ No | ❌ No |
| CSV Export | ❌ No | ✅ Yes | ❌ No | ❌ No |
| Register Students | ❌ No | ❌ No | ❌ No | ✅ Yes |

---

## 🔧 Testing the System

### Test Admin3 Face Scanning:
1. Ensure sample students exist in `students.json`
2. Place sample face images in `dataset/` (101.jpg, 102.jpg)
3. Login as admin3/admin3@123
4. Select Period 1
5. Click "Start Face Scanning"
6. Show your face to camera (if it matches any dataset image)
7. See attendance marked with your Student ID and Name!

### Test Face Registration:
1. Login as face/face123
2. Register Student ID: 999
3. Student Name: "Test User"
4. Capture face photo
5. Check dataset folder for 999.jpg
6. Now login as admin3 and scan - should recognize Student 999!

---

## 📞 Google Drive Integration

**Folder Link**: https://drive.google.com/drive/folders/1kGHHhJZ74vG97SZJJhDTF2AcZjOWyZ1D

**Module**: `gdrive_integration.py`

**Functions Available**:
- `upload_student_data(id, name, image_path)` - Upload to Drive
- `list_students_from_drive()` - Fetch registered students
- `download_student_image(student_id)` - Sync photos
- `upload_attendance_log(csv_path)` - Backup attendance

*OAuth setup required - see gdrive_integration.py for configuration*

---

## 🎨 UI Features

- **SAMVIDHA Branding**: Professional gradient theme
- **Responsive Cards**: Statistics and info cards
- **Data Tables**: Sortable attendance records
- **Real-time Updates**: Instant feedback on actions
- **Color-coded Messages**: Success (green), Error (red)

---

## 🐛 Common Issues

**Camera won't open**:
- Check if another app is using webcam
- Grant browser camera permissions
- Try Chrome browser

**Face not recognized**:
- Ensure good lighting
- Face directly toward camera
- Check if face photo exists in dataset/

**Students not showing names**:
- Verify entry in students.json
- Format: `{"101": {"name": "Student Name"}}`

**Server won't start**:
- Check if port 5000 is available
- Kill any existing Flask processes
- Reinstall dependencies: `pip install -r requirements.txt`

---

## 📚 API Endpoints Reference

### Authentication
- POST `/api/login` - Returns role-based access

### RFID Attendance (Admin/Admin1)
- POST `/api/attendance` - Mark attendance with RFID+Face
- GET `/api/attendance` - Get all records
- DELETE `/api/attendance` - Delete record
- GET `/api/attendance/stats` - Dashboard stats
- GET `/api/attendance/filter` - Filter by date/RFID
- GET `/api/attendance/export` - Download CSV

### Face-Only Attendance (Admin3)
- POST `/api/admin3/scan` - Start face scanning with period
- GET `/api/admin3/attendance` - Get face records
- GET `/api/admin3/stats` - Admin3 statistics

### Student Registration (Face)
- POST `/api/face/register` - Register student (ID+Name)
- POST `/api/face/capture` - Capture face photo
- GET `/api/face/students` - List registered students

---

**System Status**: ✅ Running on http://127.0.0.1:5000

**Enjoy SAMVIDHA Smart Attendance System! 🎓**
