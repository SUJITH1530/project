import cv2
import numpy as np
import pandas as pd
from datetime import datetime
import os
from typing import List, Tuple

BASE_DIR = os.path.dirname(__file__)
DATASET_PATH = os.path.join(BASE_DIR, "dataset")
ATTENDANCE_FILE = os.environ.get("ATTENDANCE_FILE", os.path.join(BASE_DIR, "attendance.csv"))

# Initialize OpenCV face detector and recognizer
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
face_recognizer = cv2.face.LBPHFaceRecognizer_create()


def load_known_faces(dataset_path: str = DATASET_PATH) -> Tuple[List[np.ndarray], List[str]]:
    """Load known face images and their IDs from dataset folder.

    Expects files named <RFID>.jpg. Returns (faces, ids).
    """
    known_faces: List[np.ndarray] = []
    known_ids: List[str] = []

    if not os.path.isdir(dataset_path):
        raise FileNotFoundError(f"Dataset folder not found: {dataset_path}")

    files_in_dataset = os.listdir(dataset_path)
    jpg_files = [f for f in files_in_dataset if f.lower().endswith(".jpg")]
    
    print(f"[DEBUG] Dataset path: {dataset_path}")
    print(f"[DEBUG] Total files: {len(files_in_dataset)}, JPG files: {len(jpg_files)}")
    
    if not jpg_files:
        raise ValueError(f"No .jpg files found in dataset folder: {dataset_path}")

    loaded_count = 0
    failed_count = 0
    
    for file in jpg_files:
        path = os.path.join(dataset_path, file)
        rfid = file.replace(".jpg", "")
        
        img = cv2.imread(path)
        if img is None:
            print(f"[DEBUG] Could not read image: {file}")
            failed_count += 1
            continue
            
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) == 0:
            # Skip images with no detectable face
            print(f"[DEBUG] No face detected in: {file}")
            failed_count += 1
            continue
            
        # Get the first face detected
        (x, y, w, h) = faces[0]
        face_roi = gray[y:y+h, x:x+w]
        face_roi = cv2.resize(face_roi, (200, 200))
        known_faces.append(face_roi)
        known_ids.append(rfid)
        print(f"[DEBUG] Loaded face for RFID: {rfid}")
        loaded_count += 1

    print(f"[DEBUG] Total loaded: {loaded_count}, Failed: {failed_count}")
    
    if not known_faces:
        raise ValueError(
            f"No valid faces loaded from dataset. "
            f"Processed {len(jpg_files)} JPG files but {len(jpg_files) - loaded_count} had no detectable faces. "
            f"Check that images contain clear face images."
        )

    return known_faces, known_ids


def ensure_attendance_file(attendance_file: str = ATTENDANCE_FILE) -> None:
    """Create attendance CSV if it does not exist."""
    parent_dir = os.path.dirname(attendance_file)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)
    if not os.path.exists(attendance_file):
        pd.DataFrame(columns=["RFID", "Date", "Time"]).to_csv(attendance_file, index=False)


def mark_attendance_interactive(
    rfid: str,
    dataset_path: str = DATASET_PATH,
    attendance_file: str = ATTENDANCE_FILE,
    camera_index: int = 0,
) -> bool:
    """Open webcam, perform face match with given RFID, and mark attendance.

    Returns True if attendance was marked; False otherwise.
    """
    ensure_attendance_file(attendance_file)
    
    try:
        known_faces, known_ids = load_known_faces(dataset_path)
    except Exception as e:
        error_msg = f"Error loading faces: {e}"
        print(f"[ERROR] {error_msg}")
        raise ValueError(error_msg) from e

    if not known_faces:
        error_msg = f"No known faces available in dataset folder: {dataset_path}. Please add face images using: python add_student.py <RFID>"
        print(f"[ERROR] {error_msg}")
        raise ValueError(error_msg)

    # Check if the RFID exists in dataset
    if rfid not in known_ids:
        error_msg = f"RFID '{rfid}' not found in dataset. Available RFIDs: {', '.join(known_ids)}"
        print(f"[ERROR] {error_msg}")
        raise ValueError(error_msg)

    # Train the face recognizer with known faces
    labels = [i for i in range(len(known_ids))]
    try:
        face_recognizer.train(known_faces, np.array(labels))
    except Exception as e:
        error_msg = f"Error training face recognizer: {e}"
        print(f"[ERROR] {error_msg}")
        raise RuntimeError(error_msg) from e

    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        error_msg = f"Camera not accessible (camera index: {camera_index}). Check camera permissions and that the device is available."
        print(f"[ERROR] {error_msg}")
        raise RuntimeError(error_msg)

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)

            for (x, y, w, h) in faces:
                face_roi = gray[y:y+h, x:x+w]
                face_roi = cv2.resize(face_roi, (200, 200))
                
                # Predict the face
                label, confidence = face_recognizer.predict(face_roi)
                
                # Lower confidence means better match (0 is perfect)
                if confidence < 80 and label < len(known_ids):
                    if known_ids[label] == rfid:
                        now = datetime.now()
                        df = pd.read_csv(attendance_file)
                        if rfid not in df["RFID"].values:
                            df.loc[len(df)] = [rfid, now.date(), now.strftime("%H:%M:%S")]
                            df.to_csv(attendance_file, index=False)
                            print("Attendance Marked ✔")
                        cap.release()
                        cv2.destroyAllWindows()
                        return True
                    
                # Draw rectangle around face
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                if label < len(known_ids):
                    cv2.putText(frame, f"ID: {known_ids[label]}", (x, y-10), 
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            cv2.imshow("Face Recognition - Press ESC to exit", frame)
            # ESC to quit
            if cv2.waitKey(1) == 27:
                break

    finally:
        cap.release()
        cv2.destroyAllWindows()

    return False


if __name__ == "__main__":
    print("Enter RFID Card Number:")
    user_rfid = input().strip()
    success = mark_attendance_interactive(user_rfid)
    if not success:
        print("Attendance not marked.")
