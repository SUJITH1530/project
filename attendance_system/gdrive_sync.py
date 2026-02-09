"""
Google Drive Sync Manager for Attendance System
Handles uploading student data, syncing attendance logs, and downloading student registry.
"""
import os
import sys
import json
import csv
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(__file__))

try:
    from gdrive_integration import (
        upload_student_data,
        list_students_from_drive,
        download_student_image,
        upload_attendance_log,
        get_drive_service
    )
    GDRIVE_AVAILABLE = True
except Exception as e:
    print(f"⚠️  Google Drive integration not available: {e}")
    print("To enable Google Drive sync, set up OAuth credentials.")
    GDRIVE_AVAILABLE = False


class GDriveManager:
    """Manager for Google Drive operations."""
    
    def __init__(self):
        self.base_path = os.path.dirname(__file__)
        self.dataset_path = os.path.join(self.base_path, "dataset")
        self.students_file = os.path.join(self.base_path, "students.json")
        self.attendance_file = os.environ.get(
            "ATTENDANCE_FILE",
            os.path.join(self.base_path, "attendance.csv"),
        )
        self.attendance_admin3_file = os.environ.get(
            "ATTENDANCE_ADMIN3_FILE",
            os.path.join(self.base_path, "attendance_admin3.csv"),
        )
    
    def check_credentials(self):
        """Check if Google Drive credentials are set up."""
        if not GDRIVE_AVAILABLE:
            return False
        
        credentials_file = os.path.join(self.base_path, "credentials.json")
        if not os.path.exists(credentials_file):
            print("❌ Missing credentials.json file")
            print("\n📋 Setup Instructions:")
            print("1. Go to Google Cloud Console: https://console.cloud.google.com/")
            print("2. Create a new project or select existing")
            print("3. Enable Google Drive API")
            print("4. Create OAuth 2.0 credentials (Desktop app)")
            print("5. Download credentials.json to this folder")
            return False
        
        print("✅ Credentials file found")
        return True
    
    def upload_all_students(self):
        """Upload all student photos and data to Google Drive."""
        print("\n🔄 Uploading Student Photos and Data to Google Drive...")
        print("=" * 60)
        
        if not self.check_credentials():
            return False
        
        # Load students.json
        if not os.path.exists(self.students_file):
            print("❌ No students.json file found")
            return False
        
        with open(self.students_file, 'r') as f:
            students = json.load(f)
        
        if not students:
            print("⚠️  No students registered")
            return False
        
        # Test Google Drive connection
        print("🔐 Authenticating with Google Drive...")
        try:
            service = get_drive_service()
            print("✅ Google Drive connected successfully")
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
        
        success_count = 0
        error_count = 0
        
        for student_id, info in students.items():
            name = info.get('name', 'Unknown')
            image_path = os.path.join(self.dataset_path, f"{student_id}.jpg")
            
            print(f"\n📤 Uploading: {name} (ID: {student_id})")
            
            if not os.path.exists(image_path):
                print(f"   ⚠️  Photo not found: {image_path}")
                error_count += 1
                continue
            
            if upload_student_data(student_id, name, image_path):
                print(f"   ✅ Successfully uploaded")
                success_count += 1
            else:
                print(f"   ❌ Upload failed")
                error_count += 1
        
        print("\n" + "=" * 60)
        print(f"📊 Upload Summary:")
        print(f"   ✅ Success: {success_count}")
        print(f"   ❌ Failed: {error_count}")
        print(f"   📁 Total: {len(students)}")
        
        return success_count > 0
    
    def sync_attendance_logs(self):
        """Sync attendance logs to Google Drive."""
        print("\n🔄 Syncing Attendance Logs to Google Drive...")
        print("=" * 60)
        
        if not self.check_credentials():
            return False
        
        # Test connection
        print("🔐 Authenticating with Google Drive...")
        try:
            service = get_drive_service()
            print("✅ Google Drive connected")
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
        
        sync_count = 0
        
        # Sync RFID attendance
        if os.path.exists(self.attendance_file):
            print("\n📤 Syncing RFID Attendance (attendance.csv)...")
            attendance_data = []
            with open(self.attendance_file, 'r', newline='') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    attendance_data.append(row)
            
            if attendance_data:
                data_package = {
                    'type': 'rfid_attendance',
                    'timestamp': datetime.now().isoformat(),
                    'records': attendance_data,
                    'total_records': len(attendance_data)
                }
                
                if upload_attendance_log(data_package):
                    print(f"   ✅ Uploaded {len(attendance_data)} records")
                    sync_count += 1
                else:
                    print("   ❌ Upload failed")
        else:
            print("⚠️  No RFID attendance file found")
        
        # Sync Admin3 face-only attendance
        if os.path.exists(self.attendance_admin3_file):
            print("\n📤 Syncing Face-Only Attendance (attendance_admin3.csv)...")
            attendance_data = []
            with open(self.attendance_admin3_file, 'r', newline='') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    attendance_data.append(row)
            
            if attendance_data:
                data_package = {
                    'type': 'face_only_attendance',
                    'timestamp': datetime.now().isoformat(),
                    'records': attendance_data,
                    'total_records': len(attendance_data)
                }
                
                if upload_attendance_log(data_package):
                    print(f"   ✅ Uploaded {len(attendance_data)} records")
                    sync_count += 1
                else:
                    print("   ❌ Upload failed")
        else:
            print("⚠️  No face-only attendance file found")
        
        print("\n" + "=" * 60)
        print(f"📊 Sync Summary: {sync_count} file(s) uploaded")
        
        return sync_count > 0
    
    def download_student_registry(self):
        """Download student registry from Google Drive."""
        print("\n🔄 Downloading Student Registry from Google Drive...")
        print("=" * 60)
        
        if not self.check_credentials():
            return False
        
        # Test connection
        print("🔐 Authenticating with Google Drive...")
        try:
            service = get_drive_service()
            print("✅ Google Drive connected")
        except Exception as e:
            print(f"❌ Authentication failed: {e}")
            return False
        
        print("\n📥 Fetching student list from Drive...")
        students_from_drive = list_students_from_drive()
        
        if not students_from_drive:
            print("⚠️  No students found in Google Drive")
            return False
        
        print(f"✅ Found {len(students_from_drive)} student(s)")
        
        # Load local students
        local_students = {}
        if os.path.exists(self.students_file):
            with open(self.students_file, 'r') as f:
                local_students = json.load(f)
        
        # Merge students
        new_count = 0
        updated_count = 0
        download_count = 0
        
        for student in students_from_drive:
            student_id = student.get('student_id')
            name = student.get('name')
            
            if not student_id:
                continue
            
            print(f"\n📥 Processing: {name} (ID: {student_id})")
            
            # Update students.json
            if student_id not in local_students:
                print(f"   🆕 New student - adding to registry")
                local_students[student_id] = {'name': name}
                new_count += 1
            else:
                if local_students[student_id].get('name') != name:
                    print(f"   🔄 Updating name: {local_students[student_id].get('name')} → {name}")
                    local_students[student_id]['name'] = name
                    updated_count += 1
                else:
                    print(f"   ✓ Already in registry")
            
            # Download photo if not exists
            image_path = os.path.join(self.dataset_path, f"{student_id}.jpg")
            if not os.path.exists(image_path):
                print(f"   📷 Downloading photo...")
                if download_student_image(student_id, image_path):
                    print(f"   ✅ Photo downloaded")
                    download_count += 1
                else:
                    print(f"   ⚠️  Photo download failed")
            else:
                print(f"   ✓ Photo already exists locally")
        
        # Save updated students.json
        with open(self.students_file, 'w') as f:
            json.dump(local_students, f, indent=2)
        
        print("\n" + "=" * 60)
        print(f"📊 Download Summary:")
        print(f"   🆕 New students: {new_count}")
        print(f"   🔄 Updated: {updated_count}")
        print(f"   📷 Photos downloaded: {download_count}")
        print(f"   📁 Total in registry: {len(local_students)}")
        
        return True


def main():
    """Main menu for Google Drive operations."""
    manager = GDriveManager()
    
    print("\n" + "=" * 60)
    print("  🌐 SAMVIDHA - Google Drive Sync Manager")
    print("=" * 60)
    
    while True:
        print("\n📋 Available Operations:")
        print("  1️⃣  Upload Student Photos and Data")
        print("  2️⃣  Sync Attendance Logs")
        print("  3️⃣  Download Student Registry")
        print("  4️⃣  Run All Operations")
        print("  5️⃣  Check Credentials")
        print("  0️⃣  Exit")
        
        choice = input("\n👉 Select option (0-5): ").strip()
        
        if choice == '1':
            manager.upload_all_students()
        elif choice == '2':
            manager.sync_attendance_logs()
        elif choice == '3':
            manager.download_student_registry()
        elif choice == '4':
            print("\n🚀 Running All Operations...")
            manager.upload_all_students()
            manager.sync_attendance_logs()
            manager.download_student_registry()
        elif choice == '5':
            manager.check_credentials()
        elif choice == '0':
            print("\n👋 Goodbye!")
            break
        else:
            print("❌ Invalid option")
        
        input("\n⏎ Press Enter to continue...")


if __name__ == "__main__":
    main()
