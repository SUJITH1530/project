"""
Google Drive integration for attendance system.
Uses the shared Google Drive folder to store student data and attendance records.
"""
import os
import json
import io
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload
import pickle

# Google Drive folder ID from the shared link
DRIVE_FOLDER_ID = "1kGHHhJZ74vG97SZJJhDTF2AcZjOWyZ1D"

# Scopes
SCOPES = ['https://www.googleapis.com/auth/drive.file']

# Token file
TOKEN_FILE = os.path.join(os.path.dirname(__file__), 'token.pickle')
CREDENTIALS_FILE = os.path.join(os.path.dirname(__file__), 'credentials.json')


def get_drive_service():
    """Get authenticated Google Drive service."""
    creds = None
    
    # Load token if exists
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, 'rb') as token:
            creds = pickle.load(token)
    
    # If no valid credentials, authenticate
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_FILE):
                raise FileNotFoundError(
                    f"Missing {CREDENTIALS_FILE}. Please download it from Google Cloud Console."
                )
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save token
        with open(TOKEN_FILE, 'wb') as token:
            pickle.dump(creds, token)
    
    return build('drive', 'v3', credentials=creds)


def upload_student_data(student_id, name, image_path):
    """Upload student face image and data to Google Drive."""
    try:
        service = get_drive_service()
        
        # Upload image
        file_metadata = {
            'name': f"{student_id}.jpg",
            'parents': [DRIVE_FOLDER_ID],
            'description': name
        }
        media = MediaFileUpload(image_path, mimetype='image/jpeg')
        file = service.files().create(
            body=file_metadata,
            media_body=media,
            fields='id, name'
        ).execute()
        
        # Upload student metadata JSON
        student_data = {
            'student_id': student_id,
            'name': name,
            'image_file_id': file.get('id')
        }
        
        json_metadata = {
            'name': f"{student_id}_data.json",
            'parents': [DRIVE_FOLDER_ID],
            'mimeType': 'application/json'
        }
        
        media = MediaIoBaseUpload(
            io.BytesIO(json.dumps(student_data).encode()),
            mimetype='application/json'
        )
        
        service.files().create(
            body=json_metadata,
            media_body=media,
            fields='id'
        ).execute()
        
        return True
    except Exception as e:
        print(f"Error uploading to Google Drive: {e}")
        return False


def list_students_from_drive():
    """List all students from Google Drive."""
    try:
        service = get_drive_service()
        
        query = f"'{DRIVE_FOLDER_ID}' in parents and name contains '_data.json'"
        results = service.files().list(
            q=query,
            fields="files(id, name)"
        ).execute()
        
        students = []
        for file in results.get('files', []):
            # Download JSON data
            request = service.files().get_media(fileId=file['id'])
            fh = io.BytesIO()
            downloader = MediaIoBaseDownload(fh, request)
            done = False
            while not done:
                _, done = downloader.next_chunk()
            
            fh.seek(0)
            data = json.loads(fh.read().decode())
            students.append(data)
        
        return students
    except Exception as e:
        print(f"Error listing students from Google Drive: {e}")
        return []


def download_student_image(student_id, output_path):
    """Download student face image from Google Drive."""
    try:
        service = get_drive_service()
        
        query = f"'{DRIVE_FOLDER_ID}' in parents and name = '{student_id}.jpg'"
        results = service.files().list(
            q=query,
            fields="files(id, name)"
        ).execute()
        
        files = results.get('files', [])
        if not files:
            return False
        
        file_id = files[0]['id']
        request = service.files().get_media(fileId=file_id)
        
        with open(output_path, 'wb') as fh:
            downloader = MediaIoBaseDownload(fh, request)
            done = False
            while not done:
                _, done = downloader.next_chunk()
        
        return True
    except Exception as e:
        print(f"Error downloading from Google Drive: {e}")
        return False


def upload_attendance_log(attendance_data):
    """Upload attendance log to Google Drive."""
    try:
        service = get_drive_service()
        
        from datetime import datetime
        filename = f"attendance_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        file_metadata = {
            'name': filename,
            'parents': [DRIVE_FOLDER_ID],
            'mimeType': 'application/json'
        }
        
        media = MediaIoBaseUpload(
            io.BytesIO(json.dumps(attendance_data).encode()),
            mimetype='application/json'
        )
        
        service.files().create(
            body=file_metadata,
            media_body=media,
            fields='id'
        ).execute()
        
        return True
    except Exception as e:
        print(f"Error uploading attendance to Google Drive: {e}")
        return False
