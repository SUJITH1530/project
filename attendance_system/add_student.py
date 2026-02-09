import cv2
import os
import sys

def capture_face_for_rfid(rfid, output_dir="dataset"):
    """Capture a face image from webcam and save it with RFID as filename."""
    if not rfid:
        print("Error: RFID is required")
        return False
    
    # Ensure dataset directory exists
    script_dir = os.path.dirname(os.path.abspath(__file__))
    dataset_path = os.path.join(script_dir, output_dir)
    os.makedirs(dataset_path, exist_ok=True)
    
    output_path = os.path.join(dataset_path, f"{rfid}.jpg")
    
    # Initialize webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Cannot access webcam")
        return False
    
    # Load face detector
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    
    print(f"\n=== Capturing Face for RFID: {rfid} ===")
    print("Instructions:")
    print("- Look at the camera")
    print("- Press SPACE to capture when face is detected (green box)")
    print("- Press ESC to cancel")
    print("\nWaiting for face detection...")
    
    face_captured = False
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Error: Cannot read from webcam")
                break
            
            # Detect faces
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            
            # Draw rectangles around faces
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
                cv2.putText(frame, "Face Detected - Press SPACE", (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            
            # Show status
            status = f"RFID: {rfid} | Faces: {len(faces)} | SPACE=Capture ESC=Cancel"
            cv2.putText(frame, status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            cv2.imshow("Capture Face - SPACE to save, ESC to cancel", frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            # SPACE key - capture
            if key == 32 and len(faces) > 0:
                cv2.imwrite(output_path, frame)
                print(f"\n✓ Face image saved: {output_path}")
                face_captured = True
                break
            
            # ESC key - cancel
            elif key == 27:
                print("\nCapture cancelled")
                break
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
    
    return face_captured

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python add_student.py <RFID>")
        print("Example: python add_student.py 12345")
        sys.exit(1)
    
    rfid = sys.argv[1].strip()
    success = capture_face_for_rfid(rfid)
    
    if success:
        print("\n✓ Student face added successfully!")
        print(f"  RFID: {rfid}")
        print(f"  You can now use this RFID for attendance marking")
    else:
        print("\n✗ Failed to capture face")
        sys.exit(1)
