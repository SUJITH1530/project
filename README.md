# SAMVIDHA - Smart Attendance System
## RFID + Face Recognition Multi-Role Attendance Platform

A comprehensive attendance system with multiple user roles, supporting both RFID+Face verification and Face-only scanning. Features a web-based dashboard with Google Drive integration.

## User Roles & Credentials

### 1. **Admin** (Basic RFID + Face Attendance)
- Username: `admin`
- Password: `admin@123`
- Features: Basic RFID + face verification attendance

### 2. **Admin1** (Enhanced College Management)
- Username: `admin1`
- Password: `admin1@123`
- Features:
  - Dashboard with statistics (Total/Today/Unique Students)
  - Date range filtering
  - Student attendance summary
  - CSV export functionality
  - Delete attendance records

### 3. **Admin3** (Face-Only Scanning with Periods)
- Username: `admin3`
- Password: `admin3@123`
- Features:
  - **No RFID required** - Direct face scanning
  - Period-based attendance (1-6 periods)
  - Real-time face detection and matching
  - Student name display
  - Separate attendance log (attendance_admin3.csv)

### 4. **Face Registration Portal**
- Username: `face`
- Password: `face123`
- Features:
  - Register new students with ID and Name
  - Capture face photos via webcam
  - View registered students list
  - Photo status indicator

## Folder Structure

```
attendance_system/
  dataset/                    # Face images: <StudentID>.jpg
  web/                        # Web UI files
    index.html                # Login page
    admin1.html               # Enhanced admin dashboard
    admin3.html               # Face-only scanning UI
    face.html                 # Student registration portal
    *.js, *.css               # Client-side scripts and styles
  attendance.csv              # RFID attendance records
  attendance_admin3.csv       # Face-only attendance with periods
  students.json               # Student ID to Name mapping
  server.py                   # Flask API backend
  attendance.py               # RFID + Face verification module
  attendance_admin3.py        # Face-only scanning module
  gdrive_integration.py       # Google Drive API integration
```

## Setup

### 1. Install Dependencies

```bash
# Activate virtual environment (if using)
.venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

**Key Dependencies:**
- Flask 3.1.2 (API server)
- OpenCV 4.12.0.88 (Face recognition with LBPH)
- Pandas, NumPy (Data management)
- Google API libraries (Drive integration)

### 2. Prepare Face Dataset

Use the face registration portal (face/face123) or manually:
- Place face images in `attendance_system/dataset/`
- Name format: `<StudentID>.jpg` (e.g., `101.jpg`, `102.jpg`)
- Ensure good quality frontal face photos

## Usage

### Start the System

```bash
# Navigate to project directory
cd d:\project\attendance_system

# Start Flask server
python server.py
```

Server runs at: **http://127.0.0.1:5000**

### Access Web Dashboards

Open your browser and go to: **http://127.0.0.1:5000**

#### Login Options:

1. **Admin Dashboard** (admin/admin@123)
   - Basic RFID + Face attendance
   - Enter RFID → Click "Start Attendance" → Camera opens
   - Match face with RFID → Attendance marked

2. **Admin1 Dashboard** (admin1/admin1@123)
   - View attendance statistics
   - Filter by date range or student
   - Export to CSV
   - Delete records

3. **Admin3 Dashboard** (admin3/admin3@123)
   - Select period (1-6)
   - Click "Start Face Scanning"
   - Camera opens and continuously scans faces
   - **No RFID needed** - direct face matching
   - Shows: StudentID, Name, Date, Time, Period

4. **Face Registration** (face/face123)
   - Enter Student ID and Name
   - Click "Register Student"
   - Click "Capture Face Photo"
   - Press SPACE to capture, ESC to cancel

## How Face Recognition Works

- **Technology**: OpenCV LBPH (Local Binary Patterns Histograms) Face Recognizer
- **Training**: Automatically loads faces from `dataset/` folder
- **Detection**: Haar Cascade frontal face classifier
- **Matching**: Confidence threshold < 80 for positive match
- **Student Names**: Loaded from `students.json`

## Google Drive Integration (Optional)

The system includes Google Drive API integration for:
- Uploading student data (photos + metadata)
- Syncing attendance logs
- Sharing student registry across devices

**Drive Folder**: https://drive.google.com/drive/folders/1kGHHhJZ74vG97SZJJhDTF2AcZjOWyZ1D

*Note: OAuth authentication setup required*

## Camera Controls

- **SPACE**: Capture photo (during registration)
- **ESC**: Close camera/cancel operation

## API Endpoints

### Authentication
- `POST /api/login` - User authentication

### Admin/Admin1 (RFID Attendance)
- `GET /api/attendance` - Get all records
- `POST /api/attendance` - Mark attendance (RFID + Face)
- `DELETE /api/attendance` - Delete record
- `GET /api/attendance/stats` - Dashboard statistics
- `GET /api/attendance/filter` - Filter by date/RFID
- `GET /api/attendance/export` - Download CSV

### Admin3 (Face-Only Scanning)
- `POST /api/admin3/scan` - Start face scanning with period
- `GET /api/admin3/attendance` - Get face attendance records
- `GET /api/admin3/stats` - Admin3 statistics

### Face Registration
- `POST /api/face/register` - Register student (ID + Name)
- `POST /api/face/capture` - Capture face photo
- `GET /api/face/students` - List registered students

## Troubleshooting

### Camera Not Opening
- Check webcam permissions
- Ensure no other app is using the camera
- Try different browser (Chrome recommended)

### Face Not Detected
- Ensure good lighting
- Face directly towards camera
- Use high-quality face photos in dataset

### Module Import Errors
```bash
# Reinstall OpenCV
pip uninstall opencv-python opencv-contrib-python
pip install opencv-python==4.12.0.88 opencv-contrib-python==4.12.0.88
```

### Google Drive Authentication
- Requires OAuth credentials setup
- See `gdrive_integration.py` for configuration

## Notes

- Admin3 uses separate CSV file for face-only attendance
- Students must be registered in `students.json` for name display
- Face photos must exist in `dataset/` for recognition
- RFID attendance requires both RFID and face match
- Admin3 attendance only requires face match (no RFID)
- System uses OpenCV instead of dlib (no C++ compiler needed on Windows)

## Development

**Python Version**: 3.11.9  
**Virtual Environment**: D:/project/.venv  
**OS**: Windows  

## License

SAMVIDHA Smart Attendance System © 2024
