# Google Drive Integration Setup Guide

## Overview
This guide will help you set up Google Drive integration for SAMVIDHA Attendance System to enable:
- ✅ Upload student photos and data to Google Drive
- ✅ Sync attendance logs automatically
- ✅ Download student registry from shared Drive folder

**Drive Folder**: https://drive.google.com/drive/folders/1kGHHhJZ74vG97SZJJhDTF2AcZjOWyZ1D

---

## Prerequisites
- Google Account with access to the shared Drive folder
- Python environment with required packages installed
- Admin access to attendance system

---

## Setup Steps

### Step 1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **"Select a project"** at the top
3. Click **"NEW PROJECT"**
4. Enter project name: `SAMVIDHA Attendance`
5. Click **"CREATE"**

### Step 2: Enable Google Drive API

1. In the Cloud Console, ensure your project is selected
2. Click **"☰ Menu"** → **"APIs & Services"** → **"Library"**
3. Search for **"Google Drive API"**
4. Click on it and click **"ENABLE"**
5. Wait for activation (takes a few seconds)

### Step 3: Configure OAuth Consent Screen

1. Go to **"☰ Menu"** → **"APIs & Services"** → **"OAuth consent screen"**
2. Select **"External"** user type
3. Click **"CREATE"**
4. Fill in the form:
   - **App name**: `SAMVIDHA Attendance System`
   - **User support email**: Your email
   - **Developer contact**: Your email
5. Click **"SAVE AND CONTINUE"**
6. On "Scopes" page, click **"ADD OR REMOVE SCOPES"**
7. Filter for "Google Drive API"
8. Check the box for: `https://www.googleapis.com/auth/drive.file`
9. Click **"UPDATE"** → **"SAVE AND CONTINUE"**
10. On "Test users" page, click **"ADD USERS"**
11. Add your Google account email
12. Click **"SAVE AND CONTINUE"**
13. Review and click **"BACK TO DASHBOARD"**

### Step 4: Create OAuth 2.0 Credentials

1. Go to **"☰ Menu"** → **"APIs & Services"** → **"Credentials"**
2. Click **"+ CREATE CREDENTIALS"** → **"OAuth client ID"**
3. Select application type: **"Desktop app"**
4. Name: `SAMVIDHA Desktop Client`
5. Click **"CREATE"**
6. A dialog appears with Client ID and Client Secret
7. Click **"DOWNLOAD JSON"** button
8. Save the file (it will have a long name like `client_secret_xxx.json`)

### Step 5: Install Credentials

1. Rename the downloaded file to: `credentials.json`
2. Copy it to your attendance system folder:
   ```
   d:\project\attendance_system\credentials.json
   ```
3. Verify the file is in the correct location

---

## First-Time Authentication

### Option A: Using Web Interface

1. Start the Flask server:
   ```powershell
   cd d:\project\attendance_system
   D:\project\.venv\Scripts\python.exe server.py
   ```

2. Open browser: http://127.0.0.1:5000

3. Login with any admin account (admin, admin1, admin3, or face)

4. Click **"🌐 Google Drive"** in the navigation

5. Click any sync button (e.g., "Upload to Drive")

6. A browser window will open for Google authentication

7. Steps in browser:
   - Select your Google account
   - Click **"Continue"** (if you see "Google hasn't verified this app" warning)
   - Click **"Continue"** again
   - Review permissions: "See, edit, create, and delete only the specific Google Drive files"
   - Click **"Allow"**

8. Browser will show "The authentication flow has completed"

9. Return to the attendance system - operation should proceed

10. A `token.pickle` file will be created (stores your credentials)

### Option B: Using Command Line

1. Navigate to attendance system folder:
   ```powershell
   cd d:\project\attendance_system
   ```

2. Activate virtual environment:
   ```powershell
   D:\project\.venv\Scripts\Activate.ps1
   ```

3. Run sync script:
   ```powershell
   python gdrive_sync.py
   ```

4. Follow the menu:
   ```
   📋 Available Operations:
     1️⃣  Upload Student Photos and Data
     2️⃣  Sync Attendance Logs
     3️⃣  Download Student Registry
     4️⃣  Run All Operations
     5️⃣  Check Credentials
     0️⃣  Exit
   
   👉 Select option (0-5):
   ```

5. Select option **5** to check credentials

6. If valid, select option **4** to run all operations

---

## Usage

### Web Interface

**Access**: http://127.0.0.1:5000 → Login → Click "🌐 Google Drive"

**Operations Available**:

1. **Upload Student Photos and Data**
   - Uploads all registered students to Drive
   - Includes: `<StudentID>.jpg` + `<StudentID>_data.json`
   - Shows count of successful uploads

2. **Sync Attendance Logs**
   - Backs up `attendance.csv` (RFID attendance)
   - Backs up `attendance_admin3.csv` (face-only attendance)
   - Timestamped JSON files created in Drive

3. **Download Student Registry**
   - Fetches student list from Drive
   - Downloads missing photos
   - Merges with local `students.json`
   - Shows new/updated student count

4. **Run All**
   - Executes all three operations in sequence
   - Automatic delays between steps

### Command Line

```powershell
cd d:\project\attendance_system
python gdrive_sync.py
```

Interactive menu with 5 options. Select by number.

### API Endpoints

Can be called programmatically:

- `POST /api/gdrive/upload-students` - Upload students
- `POST /api/gdrive/sync-attendance` - Sync logs
- `POST /api/gdrive/download-registry` - Download registry
- `GET /api/gdrive/status` - Check integration status

---

## Troubleshooting

### "Missing credentials.json"
- Ensure file is in `attendance_system/` folder
- Check filename is exactly `credentials.json` (case-sensitive)
- Verify JSON format is valid

### "Google hasn't verified this app" Warning
- Normal for test projects
- Click "Advanced" → "Go to SAMVIDHA Attendance (unsafe)"
- This warning only appears once during first authentication

### "Access denied" or "Forbidden"
- Check that your Google account is added as test user
- Verify Drive API is enabled
- Ensure OAuth consent screen is configured

### "Invalid credentials" or Token Expired
- Delete `token.pickle` file
- Re-authenticate by running any sync operation
- Browser window will reopen for auth

### Files Not Uploading to Drive
- Check internet connection
- Verify Drive folder ID is correct in `gdrive_integration.py`
- Ensure your account has write access to the shared folder

### "Module not found" Errors
```powershell
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

---

## File Structure

After setup, you should have:

```
attendance_system/
├── credentials.json      ← OAuth client credentials (keep private!)
├── token.pickle          ← Auth token (auto-generated)
├── gdrive_integration.py ← Google Drive API wrapper
├── gdrive_sync.py        ← Sync management script
└── web/
    ├── gdrive.html       ← Web UI for sync
    └── gdrive.js         ← Client-side logic
```

---

## Security Notes

⚠️ **Important**:
- **NEVER** commit `credentials.json` or `token.pickle` to version control
- Add to `.gitignore`:
  ```
  credentials.json
  token.pickle
  ```
- Keep credentials secure - they provide access to your Google Drive
- Only share with trusted team members
- Can revoke access anytime in [Google Account Settings](https://myaccount.google.com/permissions)

---

## Testing the Integration

### Quick Test

1. Open terminal:
   ```powershell
   cd d:\project\attendance_system
   python gdrive_sync.py
   ```

2. Select option **5** (Check Credentials)
   - Should show: ✅ Credentials file found

3. Select option **1** (Upload Students)
   - Should authenticate (first time only)
   - Should show upload progress

4. Go to Google Drive folder: https://drive.google.com/drive/folders/1kGHHhJZ74vG97SZJJhDTF2AcZjOWyZ1D

5. Verify files uploaded:
   - `23951A04M3.jpg`
   - `23951A04M3_data.json`
   - etc.

---

## Advanced: Folder Permissions

To allow other users to sync:

1. Go to the Drive folder
2. Click **"Share"**
3. Add user emails
4. Set permission: **"Editor"**
5. Click **"Send"**

Each user must:
- Have their own `credentials.json` (from separate OAuth client)
- Authenticate once on their system
- Can then sync independently

---

## Support

- **Google Cloud Console**: https://console.cloud.google.com/
- **Drive API Documentation**: https://developers.google.com/drive/api/guides/about-sdk
- **OAuth 2.0 Guide**: https://developers.google.com/identity/protocols/oauth2

---

**Setup Complete!** 🎉

You can now sync student data and attendance logs with Google Drive automatically.
