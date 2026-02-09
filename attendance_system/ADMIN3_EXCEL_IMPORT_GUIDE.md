# Admin3 Excel Import Feature Guide

## Overview
The Admin3 panel now supports importing student data from Excel/CSV files. Only registered students can mark attendance via face scanning. The system automatically marks registered students as **Present** when they scan their faces and marks remaining students as **Absent**.

## How to Use

### Step 1: Prepare Your Excel File
Create an Excel file (.xlsx, .xls) or CSV file (.csv) with the following format:

| Roll Number | Name    |
|-------------|---------|
| 23951A04M3  | SUJITH  |
| 23951A04Q3  | VIVEK   |
| 23951A04M4  | JOHN    |
| 23951A04M5  | SARAH   |

**Important Notes:**
- First row should have headers: "Roll Number" and "Name"
- Roll Number is the student ID that will be used for face recognition
- Name is the student's name

### Step 2: Access Admin3 Panel
1. Open your browser and navigate to: `http://127.0.0.1:5000`
2. Login with Admin3 credentials:
   - **Username:** admin3
   - **Password:** admin3@123

### Step 3: Import Students
1. In the **Student Data Management** section (yellow box):
   - Click "Choose File" or "Browse"
   - Select your prepared Excel/CSV file
   - Click "Import Students"
2. Wait for the success message showing how many students were imported
3. View your imported students in the **Student Registry** section below

### Step 4: Scan Student Faces
1. Select the **Period** (1-6) from the dropdown
2. Click "Start Face Scanning"
3. The camera will open
4. Students should face the camera to get their faces scanned
5. Press **ESC** to stop scanning
6. Only students whose faces are successfully recognized will be marked as **Present**

### Step 5: View Attendance Summary
1. Click the "Present/Absent Summary" button
2. This will show:
   - **✓ Present**: Students who scanned their faces
   - **✗ Absent**: Students who did not scan

## Features

### Student Registry Management
- **View All Students**: See all registered students
- **Delete Individual Student**: Remove a specific student from the registry
- **Clear Student Registry**: Delete all students at once

### Attendance Records
- **Edit**: Modify student name or period for an attendance record
- **Delete**: Remove a specific attendance record
- **Reset All Records**: Clear all attendance data

## Sample CSV Template
A sample template is available at:
```
d:\project\attendance_system\students_template.csv
```

You can copy this template and modify it with your student data.

## Excel File Format Examples

### CSV Format (students.csv):
```csv
Roll Number,Name
23951A04M3,SUJITH
23951A04Q3,VIVEK
23951A04M4,JOHN
23951A04M5,SARAH
```

### Excel Format:
- Column A: Roll Number
- Column B: Name
- Row 1: Headers
- Row 2+: Student data

## Troubleshooting

### Issue: "No valid students found"
- **Solution**: Ensure your Excel file has:
  - Headers in the first row
  - "Roll Number" and "Name" columns
  - At least one student record below the header

### Issue: "Please import students first"
- **Solution**: Import at least one student before starting face scanning

### Issue: Excel file not recognized
- **Solution**: 
  - Use .xlsx, .xls, or .csv format
  - Try converting to CSV format
  - Ensure the file is not corrupted

## API Endpoints (for developers)

- `POST /api/admin3/students/import` - Import students from Excel
- `GET /api/admin3/students` - Get all registered students
- `DELETE /api/admin3/students/<roll_no>` - Delete a student
- `DELETE /api/admin3/students/clear/all` - Clear all students
- `POST /api/admin3/scan` - Start face scanning
- `GET /api/admin3/attendance` - Get attendance records
- `GET /api/admin3/stats` - Get attendance statistics

## Security Notes
- Student data is stored locally in `admin3_students.json`
- Attendance records are stored in `attendance_admin3.csv`
- Only users with admin3 credentials can access this panel

## Tips for Best Results
1. **Import First**: Always import students before starting face scanning
2. **Good Lighting**: Ensure adequate lighting for face recognition
3. **Face the Camera**: Students should look directly at the camera
4. **One at a Time**: For best results, scan one student at a time
5. **Check Summary**: Use the Present/Absent Summary to verify attendance

---

**Need Help?** Contact your system administrator.
