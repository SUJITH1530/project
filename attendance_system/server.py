from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os

# Lazy import attendance to avoid hard failure when face_recognition/dlib is missing
def _attendance_csv_path():
    csv_path = os.environ.get(
        "ATTENDANCE_FILE",
        os.path.join(os.path.dirname(__file__), "attendance.csv"),
    )
    parent_dir = os.path.dirname(csv_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)
    return csv_path


def _admin3_csv_path():
    csv_path = os.environ.get(
        "ATTENDANCE_ADMIN3_FILE",
        os.path.join(os.path.dirname(__file__), "attendance_admin3.csv"),
    )
    parent_dir = os.path.dirname(csv_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)
    return csv_path


def _import_attendance():
    try:
        from attendance import mark_attendance_interactive, ATTENDANCE_FILE
        return mark_attendance_interactive, ATTENDANCE_FILE, None
    except Exception as e:
        # Fall back to known CSV path and report error
        csv_path = _attendance_csv_path()
        return None, csv_path, e

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin@123"
ADMIN1_USERNAME = "admin1"
ADMIN1_PASSWORD = "admin1@123"
ADMIN3_USERNAME = "admin3"
ADMIN3_PASSWORD = "admin3@123"
FACE_USERNAME = "face"
FACE_PASSWORD = "face123"
ATTENDANCE_USERNAME = "attendance"
ATTENDANCE_PASSWORD = "att@95"

# In-memory selection for click-to-scan workflow
selected_admin3_student = {
    "student_id": None,
    "student_name": None,
    "period": "1",
}

WEB_DIR = os.path.join(os.path.dirname(__file__), "web")
app = Flask(__name__, static_folder=WEB_DIR, static_url_path="/")
CORS(app)

# Serve the web dashboard at root
@app.get("/")
def index():
    return send_from_directory(WEB_DIR, "index.html")

@app.post("/api/login")
def login():
    data = request.get_json(force=True)
    username = data.get("username", "").strip()
    password = data.get("password", "").strip()
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        return jsonify({"ok": True, "role": "admin"}), 200
    if username == ADMIN1_USERNAME and password == ADMIN1_PASSWORD:
        return jsonify({"ok": True, "role": "admin1"}), 200
    if username == ADMIN3_USERNAME and password == ADMIN3_PASSWORD:
        return jsonify({"ok": True, "role": "admin3"}), 200
    if username == FACE_USERNAME and password == FACE_PASSWORD:
        return jsonify({"ok": True, "role": "face"}), 200
    if username == ATTENDANCE_USERNAME and password == ATTENDANCE_PASSWORD:
        return jsonify({"ok": True, "role": "attendance"}), 200
    return jsonify({"ok": False, "error": "Invalid credentials"}), 401

@app.post("/api/attendance")
def start_attendance():
    data = request.get_json(force=True)
    rfid = data.get("rfid", "").strip()
    if not rfid:
        return jsonify({"ok": False, "error": "RFID required"}), 400
    mark_func, _, err = _import_attendance()
    if err or not mark_func:
        error_msg = f"Attendance module error: {str(err)}. Make sure opencv-python is installed."
        print(f"[ERROR] {error_msg}")
        return jsonify({"ok": False, "error": error_msg}), 500
    
    try:
        marked = mark_func(rfid)
        if not marked:
            return jsonify({
                "ok": False, 
                "error": "Face not recognized or attendance already marked for today. Check camera and ensure the correct RFID student face image exists in dataset folder."
            }), 500
        return jsonify({"ok": marked}), 200
    except ValueError as ve:
        error_msg = f"Dataset Issue: {str(ve)}"
        print(f"[ERROR] {error_msg}")
        return jsonify({"ok": False, "error": error_msg}), 500
    except Exception as e:
        error_msg = f"Error during face recognition: {str(e)}"
        print(f"[ERROR] {error_msg}")
        return jsonify({"ok": False, "error": error_msg}), 500

@app.post("/api/attendance/class-submit")
def submit_class_attendance():
    """Submit class attendance - saves attendance records for both present and absent students"""
    try:
        data = request.get_json(force=True)
        date = data.get("date", "").strip()
        present_students = data.get("presentStudents", [])
        absent_students = data.get("absentStudents", [])
        section = data.get("section", "")
        subject = data.get("subject", "")
        
        if not date:
            return jsonify({"ok": False, "error": "Date is required"}), 400
        
        if not present_students and not absent_students:
            return jsonify({"ok": False, "error": "No student data provided"}), 400
        
        _, csv_path, _ = _import_attendance()
        
        # Generate current time
        from datetime import datetime
        current_time = datetime.now().strftime("%H:%M:%S")
        
        # Append attendance records to CSV
        import csv
        file_exists = os.path.exists(csv_path)
        
        with open(csv_path, 'a', newline='') as f:
            writer = csv.writer(f)
            
            # Write header if file is new
            if not file_exists:
                writer.writerow(['RFID', 'Date', 'Time', 'Status'])
            
            # Write attendance records for PRESENT students
            for rfid in present_students:
                writer.writerow([rfid, date, current_time, 'PRESENT'])
            
            # Write attendance records for ABSENT students
            for rfid in absent_students:
                writer.writerow([rfid, date, current_time, 'ABSENT'])
        
        total_students = len(present_students) + len(absent_students)
        return jsonify({
            "ok": True, 
            "message": f"Attendance submitted for {total_students} students ({len(present_students)} present, {len(absent_students)} absent)",
            "present": len(present_students),
            "absent": len(absent_students),
            "total": total_students
        }), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.get("/api/attendance")
def get_attendance():
    _, csv_path, _ = _import_attendance()
    if not os.path.exists(csv_path):
        return jsonify([])
    import csv
    rows = []
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return jsonify(rows)

@app.post("/api/attendance/update")
def update_attendance():
    """Update attendance record status"""
    try:
        data = request.get_json(force=True)
        rfid = data.get("rfid", "").strip()
        date = data.get("date", "").strip()
        new_status = data.get("status", "").strip().upper()
        
        if not rfid or not date or new_status not in ['PRESENT', 'ABSENT']:
            return jsonify({"ok": False, "error": "Invalid data"}), 400
        
        _, csv_path, _ = _import_attendance()
        
        # Read all records
        import csv
        rows = []
        with open(csv_path, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get('RFID') == rfid and row.get('Date') == date:
                    row['Status'] = new_status
                rows.append(row)
        
        # Write back
        with open(csv_path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['RFID', 'Date', 'Time', 'Status'])
            writer.writeheader()
            writer.writerows(rows)
        
        return jsonify({"ok": True, "message": "Attendance updated"}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.post("/api/attendance/delete")
def delete_attendance():
    """Delete attendance record"""
    try:
        data = request.get_json(force=True)
        rfid = data.get("rfid", "").strip()
        date = data.get("date", "").strip()
        
        if not rfid or not date:
            return jsonify({"ok": False, "error": "RFID and Date required"}), 400
        
        _, csv_path, _ = _import_attendance()
        
        # Read all records except the one to delete
        import csv
        rows = []
        deleted = False
        with open(csv_path, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get('RFID') == rfid and row.get('Date') == date:
                    deleted = True
                else:
                    rows.append(row)
        
        if not deleted:
            return jsonify({"ok": False, "error": "Record not found"}), 404
        
        # Write back
        with open(csv_path, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['RFID', 'Date', 'Time', 'Status'])
            writer.writeheader()
            writer.writerows(rows)
        
        return jsonify({"ok": True, "message": "Attendance deleted"}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.get("/api/attendance/stats")
def get_attendance_stats():
    _, csv_path, _ = _import_attendance()
    if not os.path.exists(csv_path):
        return jsonify({"total": 0, "today": 0, "unique_students": 0})
    import csv
    from datetime import date
    rows = []
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    today_str = str(date.today())
    today_count = sum(1 for r in rows if r.get("Date") == today_str)
    unique = len(set(r.get("RFID") for r in rows if r.get("RFID")))
    return jsonify({"total": len(rows), "today": today_count, "unique_students": unique})

@app.get("/api/attendance/filter")
def filter_attendance():
    start_date = request.args.get("start")
    end_date = request.args.get("end")
    rfid = request.args.get("rfid")
    _, csv_path, _ = _import_attendance()
    if not os.path.exists(csv_path):
        return jsonify([])
    import csv
    rows = []
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            date_match = True
            rfid_match = True
            if start_date and row.get("Date") < start_date:
                date_match = False
            if end_date and row.get("Date") > end_date:
                date_match = False
            if rfid and row.get("RFID") != rfid:
                rfid_match = False
            if date_match and rfid_match:
                rows.append(row)
    return jsonify(rows)

@app.get("/api/attendance/export")
def export_attendance():
    _, csv_path, _ = _import_attendance()
    if not os.path.exists(csv_path):
        return jsonify({"error": "No data"}), 404
    return send_from_directory(os.path.dirname(csv_path), os.path.basename(csv_path), as_attachment=True)

@app.get("/api/students")
def get_students():
    _, csv_path, _ = _import_attendance()
    if not os.path.exists(csv_path):
        return jsonify([])
    import csv
    from collections import defaultdict
    student_data = defaultdict(list)
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rfid = row.get("RFID")
            if rfid:
                student_data[rfid].append(row)
    students = []
    for rfid, records in student_data.items():
        students.append({
            "rfid": rfid,
            "total_attendance": len(records),
            "last_attendance": records[-1].get("Date") if records else None
        })
    return jsonify(students)

@app.delete("/api/attendance")
def delete_attendance_record():
    data = request.get_json(force=True)
    rfid = data.get("rfid")
    date = data.get("date")
    time = data.get("time")
    
    if not all([rfid, date, time]):
        return jsonify({"ok": False, "error": "RFID, date, and time required"}), 400
    
    _, csv_path, _ = _import_attendance()
    if not os.path.exists(csv_path):
        return jsonify({"ok": False, "error": "No attendance records found"}), 404
    
    import csv
    rows = []
    deleted = False
    
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("RFID") == rfid and row.get("Date") == date and row.get("Time") == time:
                deleted = True
                continue
            rows.append(row)
    
    if deleted:
        with open(csv_path, "w", newline="") as f:
            if rows:
                writer = csv.DictWriter(f, fieldnames=["RFID", "Date", "Time"])
                writer.writeheader()
                writer.writerows(rows)
            else:
                f.write("RFID,Date,Time\n")
        return jsonify({"ok": True}), 200
    
    return jsonify({"ok": False, "error": "Record not found"}), 404

# Admin3 endpoints - Face-only scanning
@app.post("/api/admin3/scan")
def admin3_scan():
    data = request.get_json(force=True)
    period = data.get("period", "1")
    expected_student_id = data.get("expected_student_id")
    stop_on_match = bool(data.get("stop_on_match", False))
    
    try:
        from attendance_admin3 import scan_faces_continuous
        result = scan_faces_continuous(period=period, expected_student_id=expected_student_id, stop_on_match=stop_on_match)
        return jsonify(result), 200 if result.get("ok") else 500
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.get("/api/admin3/attendance")
def get_admin3_attendance():
    csv_path = _admin3_csv_path()
    if not os.path.exists(csv_path):
        return jsonify([])
    import csv
    rows = []
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return jsonify(rows)

@app.get("/api/admin3/stats")
def get_admin3_stats():
    csv_path = _admin3_csv_path()
    students_file = os.path.join(os.path.dirname(__file__), "admin3_students.json")
    
    # Get total registered students
    total_students = 0
    if os.path.exists(students_file):
        import json
        with open(students_file, 'r') as f:
            students = json.load(f)
            total_students = len(students)
    
    if not os.path.exists(csv_path):
        return jsonify({"total": 0, "today": 0, "unique_students": 0, "total_students": total_students})
    
    import csv
    from datetime import date
    rows = []
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    today_str = str(date.today())
    today_count = sum(1 for r in rows if r.get("Date") == today_str)
    unique = len(set(r.get("StudentID") for r in rows if r.get("StudentID")))
    return jsonify({"total": len(rows), "today": today_count, "unique_students": unique, "total_students": total_students})

@app.post("/api/admin3/select-student")
def select_admin3_student():
    data = request.get_json(force=True)
    student_id = str(data.get("student_id", "")).strip()
    student_name = str(data.get("student_name", "")).strip()
    period = str(data.get("period", "1")).strip() or "1"

    if not student_id or not student_name:
        return jsonify({"ok": False, "error": "Student ID and name are required"}), 400

    # Normalize to uppercase for consistent matching
    student_id_norm = student_id.upper()
    global selected_admin3_student
    selected_admin3_student = {
        "student_id": student_id_norm,
        "student_name": student_name,
        "period": period,
    }
    return jsonify({"ok": True, "selected": selected_admin3_student}), 200

@app.get("/api/admin3/selected-student")
def get_selected_admin3_student():
    if not selected_admin3_student.get("student_id"):
        return jsonify({"ok": False, "error": "No student selected"}), 404
    return jsonify({"ok": True, **selected_admin3_student}), 200

@app.post("/api/admin3/scan-browser")
def admin3_scan_browser():
    """Browser-based face scanning endpoint - receives base64 image from browser camera."""
    data = request.get_json(force=True)
    image_data = data.get("image", "")
    period = data.get("period", "1")
    
    if not image_data:
        return jsonify({"ok": False, "error": "No image data provided"}), 400
    
    try:
        import cv2
        import numpy as np
        import base64
        import json
        from datetime import datetime
        import pandas as pd
        
        # Decode base64 image
        image_data = image_data.split(',')[1] if ',' in image_data else image_data
        image_bytes = base64.b64decode(image_data)
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return jsonify({"ok": False, "error": "Invalid image data"}), 400
        
        # Load students registry
        students_file = os.path.join(os.path.dirname(__file__), "admin3_students.json")
        students = {}
        if os.path.exists(students_file):
            with open(students_file, 'r') as f:
                students = json.load(f)
        
        if not students:
            return jsonify({"ok": False, "error": "No students registered. Import students first."}), 400
        
        # Load face dataset and train recognizer
        dataset_path = os.path.join(os.path.dirname(__file__), "dataset")
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        face_recognizer = cv2.face.LBPHFaceRecognizer_create()
        
        known_faces = []
        known_ids = []
        
        if not os.path.isdir(dataset_path):
            return jsonify({"ok": False, "error": "No face dataset found. Register student faces first."}), 400
        
        for file in os.listdir(dataset_path):
            if file.lower().endswith(".jpg"):
                path = os.path.join(dataset_path, file)
                img = cv2.imread(path)
                if img is None:
                    continue
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(gray, 1.3, 5)
                if len(faces) == 0:
                    continue
                (x, y, w, h) = faces[0]
                face_roi = gray[y:y+h, x:x+w]
                face_roi = cv2.resize(face_roi, (200, 200))
                known_faces.append(face_roi)
                known_ids.append(file.replace(".jpg", "").strip().upper())
        
        if not known_faces:
            return jsonify({"ok": False, "error": "No trained faces found in dataset"}), 400
        
        # Train recognizer
        labels = [i for i in range(len(known_ids))]
        face_recognizer.train(known_faces, np.array(labels))
        
        # Detect and recognize face in the frame
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) == 0:
            return jsonify({"ok": True, "student": None, "message": "No face detected"}), 200
        
        # Process the first detected face
        (x, y, w, h) = faces[0]
        face_roi = gray[y:y+h, x:x+w]
        face_roi = cv2.resize(face_roi, (200, 200))
        
        label, confidence = face_recognizer.predict(face_roi)
        
        if confidence >= 80 or label >= len(known_ids):
            return jsonify({"ok": True, "student": None, "message": "Face not recognized"}), 200
        
        student_id = known_ids[label]
        student_name = students.get(student_id, "Unknown")
        
        # Mark attendance
        csv_path = _admin3_csv_path()
        ensure_attendance_file = True
        parent_dir = os.path.dirname(csv_path)
        if parent_dir:
            os.makedirs(parent_dir, exist_ok=True)
        if not os.path.exists(csv_path):
            pd.DataFrame(columns=["StudentID", "Name", "Date", "Time", "Period"]).to_csv(csv_path, index=False)
        
        now = datetime.now()
        df = pd.read_csv(csv_path)
        
        # Check if already marked today in this period
        today = str(now.date())
        already_marked = df[(df["StudentID"] == student_id) & 
                          (df["Date"] == today) & 
                          (df["Period"] == period)]
        
        if len(already_marked) > 0:
            return jsonify({
                "ok": True, 
                "student": {"id": student_id, "name": student_name},
                "already_marked": True,
                "message": f"Already marked for Period {period} today"
            }), 200
        
        # Add new attendance record
        new_record = {
            "StudentID": student_id,
            "Name": student_name,
            "Date": today,
            "Time": now.strftime("%H:%M:%S"),
            "Period": period
        }
        df = pd.concat([df, pd.DataFrame([new_record])], ignore_index=True)
        df.to_csv(csv_path, index=False)
        
        return jsonify({
            "ok": True,
            "student": {"id": student_id, "name": student_name},
            "marked": True,
            "confidence": float(100 - confidence),
            "message": f"Attendance marked successfully"
        }), 200
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"ok": False, "error": str(e)}), 500

@app.put("/api/admin3/attendance")
def update_admin3_attendance():
    data = request.get_json(force=True)
    student_id = data.get("student_id")
    date = data.get("date")
    time = data.get("time")
    old_period = data.get("old_period")
    new_name = data.get("new_name")
    new_period = data.get("new_period")
    
    if not all([student_id, date, time, old_period, new_name, new_period]):
        return jsonify({"ok": False, "error": "All fields required"}), 400
    
    csv_path = _admin3_csv_path()
    if not os.path.exists(csv_path):
        return jsonify({"ok": False, "error": "No attendance records found"}), 404
    
    import csv
    rows = []
    updated = False
    
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if (row.get("StudentID") == student_id and 
                row.get("Date") == date and 
                row.get("Time") == time and 
                row.get("Period") == old_period):
                row["Name"] = new_name
                row["Period"] = new_period
                updated = True
            rows.append(row)
    
    if updated:
        with open(csv_path, "w", newline="") as f:
            if rows:
                writer = csv.DictWriter(f, fieldnames=["StudentID", "Name", "Date", "Time", "Period"])
                writer.writeheader()
                writer.writerows(rows)
        return jsonify({"ok": True}), 200
    
    return jsonify({"ok": False, "error": "Record not found"}), 404

@app.delete("/api/admin3/attendance")
def delete_admin3_attendance():
    data = request.get_json(force=True)
    student_id = data.get("student_id")
    date = data.get("date")
    time = data.get("time")
    period = data.get("period")
    
    if not all([student_id, date, time, period]):
        return jsonify({"ok": False, "error": "All fields required"}), 400
    
    csv_path = _admin3_csv_path()
    if not os.path.exists(csv_path):
        return jsonify({"ok": False, "error": "No attendance records found"}), 404
    
    import csv
    rows = []
    deleted = False
    
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if (row.get("StudentID") == student_id and 
                row.get("Date") == date and 
                row.get("Time") == time and 
                row.get("Period") == period):
                deleted = True
                continue
            rows.append(row)
    
    if deleted:
        with open(csv_path, "w", newline="") as f:
            if rows:
                writer = csv.DictWriter(f, fieldnames=["StudentID", "Name", "Date", "Time", "Period"])
                writer.writeheader()
                writer.writerows(rows)
            else:
                f.write("StudentID,Name,Date,Time,Period\n")
        return jsonify({"ok": True}), 200
    
    return jsonify({"ok": False, "error": "Record not found"}), 404

@app.delete("/api/admin3/attendance/reset")
def reset_admin3_attendance():
    csv_path = _admin3_csv_path()
    
    try:
        with open(csv_path, "w", newline="") as f:
            f.write("StudentID,Name,Date,Time,Period\n")
        return jsonify({"ok": True, "message": "All records deleted"}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

# Admin3 Student Registry endpoints
@app.post("/api/admin3/students/import")
def import_students():
    """Import students from Excel/CSV file"""
    data = request.get_json(force=True)
    students = data.get("students", [])
    
    if not students:
        return jsonify({"ok": False, "error": "No students provided"}), 400
    
    try:
        import json
        students_file = os.path.join(os.path.dirname(__file__), "admin3_students.json")
        
        # Load existing students
        existing = {}
        if os.path.exists(students_file):
            with open(students_file, 'r') as f:
                existing = json.load(f)
        
        # Add new students
        for student in students:
            roll_no = str(student.get("rollNo", "")).strip()
            name = str(student.get("name", "")).strip()
            if roll_no and name:
                existing[roll_no] = name
        
        # Save to file
        with open(students_file, 'w') as f:
            json.dump(existing, f, indent=2)
        
        return jsonify({"ok": True, "count": len(students)}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.get("/api/admin3/students")
def get_admin3_students():
    """Get all registered students"""
    try:
        import json
        students_file = os.path.join(os.path.dirname(__file__), "admin3_students.json")
        
        students = {}
        if os.path.exists(students_file):
            with open(students_file, 'r') as f:
                students = json.load(f)
        
        return jsonify({"students": students}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.delete("/api/admin3/students/<roll_no>")
def delete_admin3_student(roll_no):
    """Delete a student from registry"""
    try:
        import json
        students_file = os.path.join(os.path.dirname(__file__), "admin3_students.json")
        
        students = {}
        if os.path.exists(students_file):
            with open(students_file, 'r') as f:
                students = json.load(f)
        
        if roll_no in students:
            del students[roll_no]
            with open(students_file, 'w') as f:
                json.dump(students, f, indent=2)
            return jsonify({"ok": True}), 200
        
        return jsonify({"ok": False, "error": "Student not found"}), 404
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.delete("/api/admin3/students/clear/all")
def clear_all_students():
    """Clear all students from registry"""
    try:
        import json
        students_file = os.path.join(os.path.dirname(__file__), "admin3_students.json")
        
        with open(students_file, 'w') as f:
            json.dump({}, f, indent=2)
        
        return jsonify({"ok": True}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

# Face registration endpoints
@app.post("/api/face/register")
def register_face():
    data = request.get_json(force=True)
    student_id = data.get("student_id")
    student_name = data.get("student_name")
    
    if not all([student_id, student_name]):
        return jsonify({"ok": False, "error": "Student ID and name required"}), 400
    
    try:
        import json
        dataset_path = os.path.join(os.path.dirname(__file__), "dataset")
        students_file = os.path.join(os.path.dirname(__file__), "students.json")
        
        # Load existing students
        students = {}
        if os.path.exists(students_file):
            with open(students_file, 'r') as f:
                students = json.load(f)
        
        # Add new student
        students[student_id] = {"name": student_name}
        with open(students_file, 'w') as f:
            json.dump(students, f, indent=2)
        
        return jsonify({"ok": True, "message": f"Student {student_name} registered. Please capture face photo manually."}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.post("/api/face/capture")
def capture_face_photo():
    data = request.get_json(force=True)
    student_id = data.get("student_id")
    
    if not student_id:
        return jsonify({"ok": False, "error": "Student ID required"}), 400
    
    try:
        import cv2
        dataset_path = os.path.join(os.path.dirname(__file__), "dataset")
        os.makedirs(dataset_path, exist_ok=True)
        photo_path = os.path.join(dataset_path, f"{student_id}.jpg")
        
        # Open webcam
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return jsonify({"ok": False, "error": "Cannot open camera"}), 500
        
        print(f"Opening camera for student {student_id}. Press SPACE to capture, ESC to cancel.")
        captured = False
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Show preview
            cv2.putText(frame, f"Capturing for Student: {student_id}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, "Press SPACE to capture, ESC to cancel", (10, 70), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.imshow("Face Capture", frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == 32:  # SPACE key
                cv2.imwrite(photo_path, frame)
                captured = True
                break
            elif key == 27:  # ESC key
                break
        
        cap.release()
        cv2.destroyAllWindows()
        
        if captured:
            return jsonify({"ok": True, "message": "Photo captured successfully"}), 200
        else:
            return jsonify({"ok": False, "error": "Capture cancelled"}), 400
            
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.get("/api/face/students")
def get_registered_students():
    import json
    students_file = os.path.join(os.path.dirname(__file__), "students.json")
    dataset_path = os.path.join(os.path.dirname(__file__), "dataset")
    
    if not os.path.exists(students_file):
        return jsonify({"students": []})
    
    with open(students_file, 'r') as f:
        students = json.load(f)
    
    result = []
    for student_id, info in students.items():
        photo_path = os.path.join(dataset_path, f"{student_id}.jpg")
        has_photo = os.path.exists(photo_path)
        result.append({
            "id": student_id,
            "name": info.get("name"),
            "has_photo": has_photo
        })
    
    return jsonify({"students": result})

@app.put("/api/face/student")
def update_student():
    data = request.get_json(force=True)
    student_id = data.get("student_id")
    student_name = data.get("student_name")
    
    if not all([student_id, student_name]):
        return jsonify({"ok": False, "error": "Student ID and name required"}), 400
    
    try:
        import json
        students_file = os.path.join(os.path.dirname(__file__), "students.json")
        
        if not os.path.exists(students_file):
            return jsonify({"ok": False, "error": "No students found"}), 404
        
        with open(students_file, 'r') as f:
            students = json.load(f)
        
        if student_id not in students:
            return jsonify({"ok": False, "error": "Student not found"}), 404
        
        students[student_id]["name"] = student_name
        
        with open(students_file, 'w') as f:
            json.dump(students, f, indent=2)
        
        return jsonify({"ok": True, "message": "Student updated"}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.delete("/api/face/student")
def delete_student():
    data = request.get_json(force=True)
    student_id = data.get("student_id")
    
    if not student_id:
        return jsonify({"ok": False, "error": "Student ID required"}), 400
    
    try:
        import json
        students_file = os.path.join(os.path.dirname(__file__), "students.json")
        dataset_path = os.path.join(os.path.dirname(__file__), "dataset")
        
        # Remove from students.json
        if os.path.exists(students_file):
            with open(students_file, 'r') as f:
                students = json.load(f)
            
            if student_id in students:
                del students[student_id]
                
                with open(students_file, 'w') as f:
                    json.dump(students, f, indent=2)
        
        # Remove photo
        photo_path = os.path.join(dataset_path, f"{student_id}.jpg")
        if os.path.exists(photo_path):
            os.remove(photo_path)
        
        return jsonify({"ok": True, "message": "Student deleted"}), 200
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

# Google Drive Sync endpoints
@app.post("/api/gdrive/upload-students")
def gdrive_upload_students():
    """Upload all student photos and data to Google Drive."""
    try:
        from gdrive_sync import GDriveManager
        manager = GDriveManager()
        
        if manager.upload_all_students():
            return jsonify({"ok": True, "message": "Students uploaded to Google Drive"}), 200
        else:
            return jsonify({"ok": False, "error": "Upload failed. Check credentials."}), 500
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.post("/api/gdrive/sync-attendance")
def gdrive_sync_attendance():
    """Sync attendance logs to Google Drive."""
    try:
        from gdrive_sync import GDriveManager
        manager = GDriveManager()
        
        if manager.sync_attendance_logs():
            return jsonify({"ok": True, "message": "Attendance logs synced to Google Drive"}), 200
        else:
            return jsonify({"ok": False, "error": "Sync failed. Check credentials."}), 500
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.post("/api/gdrive/download-registry")
def gdrive_download_registry():
    """Download student registry from Google Drive."""
    try:
        from gdrive_sync import GDriveManager
        manager = GDriveManager()
        
        if manager.download_student_registry():
            return jsonify({"ok": True, "message": "Student registry downloaded from Google Drive"}), 200
        else:
            return jsonify({"ok": False, "error": "Download failed. Check credentials."}), 500
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

@app.get("/api/gdrive/status")
def gdrive_status():
    """Check Google Drive integration status."""
    try:
        from gdrive_sync import GDriveManager, GDRIVE_AVAILABLE
        
        if not GDRIVE_AVAILABLE:
            return jsonify({
                "ok": False,
                "available": False,
                "message": "Google Drive integration not configured"
            })
        
        manager = GDriveManager()
        has_credentials = manager.check_credentials()
        
        return jsonify({
            "ok": True,
            "available": True,
            "credentials": has_credentials,
            "message": "Ready" if has_credentials else "Credentials not found"
        })
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

if __name__ == "__main__":
    # Use Fly.io/production-friendly defaults with optional overrides.
    port = int(os.environ.get("PORT", "5000"))
    debug = os.environ.get("FLASK_DEBUG", "0") == "1"
    app.run(host="0.0.0.0", port=port, debug=debug)
