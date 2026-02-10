"""
Face-only attendance module that works without RFID.
Uses Google Drive for student storage and local dataset as fallback.
"""
import cv2
import numpy as np
import pandas as pd
from datetime import datetime
import os
import json
from typing import List, Tuple, Optional

BASE_DIR = os.path.dirname(__file__)
DATASET_PATH = os.path.join(BASE_DIR, "dataset")
ATTENDANCE_FILE = os.environ.get("ATTENDANCE_ADMIN3_FILE", os.path.join(BASE_DIR, "attendance_admin3.csv"))
STUDENTS_FILE = os.path.join(BASE_DIR, "students.json")

# Initialize OpenCV face detector and recognizer
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
face_recognizer = cv2.face.LBPHFaceRecognizer_create()


def load_students():
    """Load student data from local JSON file and normalize keys to uppercase."""
    if os.path.exists(STUDENTS_FILE):
        with open(STUDENTS_FILE, 'r') as f:
            data = json.load(f)
            return {str(k).strip().upper(): v for k, v in data.items()}
    return {}


def save_students(students):
    """Save student data to local JSON file."""
    with open(STUDENTS_FILE, 'w') as f:
        json.dump(students, f, indent=2)


def ensure_attendance_file(attendance_file: str = ATTENDANCE_FILE) -> None:
    """Create attendance CSV if it does not exist."""
    parent_dir = os.path.dirname(attendance_file)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)
    if not os.path.exists(attendance_file):
        pd.DataFrame(columns=["StudentID", "Name", "Date", "Time", "Period"]).to_csv(attendance_file, index=False)


def load_all_faces(dataset_path: str = DATASET_PATH) -> Tuple[List[np.ndarray], List[str]]:
    """Load all face images and their student IDs from dataset folder."""
    known_faces: List[np.ndarray] = []
    known_ids: List[str] = []

    if not os.path.isdir(dataset_path):
        os.makedirs(dataset_path, exist_ok=True)
        return [], []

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

    return known_faces, known_ids


def scan_faces_continuous(
    period: str = "1",
    camera_index: int = 0,
    expected_student_id: Optional[str] = None,
    stop_on_match: bool = False,
) -> dict:
    """
    Open webcam and continuously scan for faces without needing RFID input.
    Marks attendance when a known face is detected.
    Returns scan results.
    """
    ensure_attendance_file()
    students = load_students()
    expected_normalized = expected_student_id.strip().upper() if expected_student_id else None
    
    try:
        known_faces, known_ids = load_all_faces()
    except Exception as e:
        return {"ok": False, "error": f"Error loading faces: {e}"}

    if not known_faces:
        return {"ok": False, "error": "No students registered. Please register faces first."}

    # Train the face recognizer
    labels = [i for i in range(len(known_ids))]
    try:
        face_recognizer.train(known_faces, np.array(labels))
    except Exception as e:
        return {"ok": False, "error": f"Error training recognizer: {e}"}

    # Try to open camera with fallback to other indices
    cap = None
    tried_indices = []
    
    for idx in [camera_index, 0, 1, 2]:
        if idx in tried_indices:
            continue
        tried_indices.append(idx)
        
        print(f"Trying camera index {idx}...")
        cap = cv2.VideoCapture(idx)
        
        if cap.isOpened():
            # Test if we can actually read from it
            ret, test_frame = cap.read()
            if ret and test_frame is not None:
                print(f"Camera opened successfully at index {idx}")
                break
            else:
                cap.release()
                cap = None
        else:
            cap = None
    
    if cap is None or not cap.isOpened():
        error_msg = (
            "Cannot access camera. Troubleshooting steps:\\n"
            "1. Ensure camera is connected and not used by other apps\\n"
            "2. Check camera permissions in system settings\\n"
            "3. Try the Browser Camera Scanner instead:\\n"
            "   → Click 'Open Browser Camera Scanner' in Admin3\\n"
            f"\\nTried camera indices: {tried_indices}\\n"
            "\\nFor detailed help, see CAMERA_TROUBLESHOOTING.md"
        )
        print(f"[ERROR] {error_msg}")
        return {"ok": False, "error": error_msg}

    marked_students = []
    marked_ids_in_session = set()  # Track IDs marked in this session
    scan_active = True

    try:
        while scan_active:
            ret, frame = cap.read()
            if not ret:
                break
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)

            for (x, y, w, h) in faces:
                face_roi = gray[y:y+h, x:x+w]
                face_roi = cv2.resize(face_roi, (200, 200))
                
                label, confidence = face_recognizer.predict(face_roi)
                
                if confidence < 80 and label < len(known_ids):
                    student_id = known_ids[label]
                    student_name = students.get(student_id, {}).get('name', 'Unknown')
                    
                    # Check if already marked in this session
                    if student_id in marked_ids_in_session:
                        # Draw yellow box for already marked
                        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 255), 3)
                        cv2.putText(frame, f"{student_name}", (x, y-35), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                        cv2.putText(frame, f"ID: {student_id}", (x, y-10), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
                        cv2.putText(frame, "ALREADY MARKED", (x, y+h+25), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                    else:
                        # Require expected match when provided
                        if expected_normalized and student_id != expected_normalized:
                            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 3)
                            cv2.putText(frame, f"MISMATCH: {student_id}", (x, y-10), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                        else:
                            # Draw green box for recognized face
                            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 3)
                            cv2.putText(frame, f"{student_name}", (x, y-35), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
                            cv2.putText(frame, f"ID: {student_id}", (x, y-10), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                            cv2.putText(frame, "MATCHED", (x, y+h+25), 
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                            
                            # Mark attendance
                            now = datetime.now()
                            df = pd.read_csv(ATTENDANCE_FILE)
                            
                            # Check if already marked today in this period
                            today = str(now.date())
                            already_marked = df[(df["StudentID"] == student_id) & 
                                              (df["Date"] == today) & 
                                              (df["Period"] == period)]
                            
                            if len(already_marked) == 0:
                                new_record = {
                                    "StudentID": student_id,
                                    "Name": student_name,
                                    "Date": today,
                                    "Time": now.strftime("%H:%M:%S"),
                                    "Period": period
                                }
                                df = pd.concat([df, pd.DataFrame([new_record])], ignore_index=True)
                                df.to_csv(ATTENDANCE_FILE, index=False)
                                marked_students.append(new_record)
                                marked_ids_in_session.add(student_id)  # Add to session tracking
                                print(f"✓ Attendance marked: {student_name} ({student_id})")
                                if stop_on_match:
                                    scan_active = False
                                    break
                else:
                    # Draw red box for unrecognized face
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 3)
                    cv2.putText(frame, "NOT MATCHED", (x, y-10), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

            # Display instructions
            cv2.putText(frame, f"Period: {period} | ESC to exit", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, f"Marked: {len(marked_students)}", (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            cv2.imshow("Face Attendance Scanner - ESC to exit", frame)
            
            if cv2.waitKey(1) == 27:  # ESC
                scan_active = False

    finally:
        cap.release()
        cv2.destroyAllWindows()

    return {
        "ok": True,
        "marked_count": len(marked_students),
        "students": marked_students
    }
