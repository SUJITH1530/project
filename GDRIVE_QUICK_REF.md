# 🌐 Google Drive Sync - Quick Reference

## 🚀 Three Ways to Sync

### 1️⃣ Web UI (Easiest)
```
http://127.0.0.1:5000 → Login → Click "🌐 Google Drive"
```

### 2️⃣ Command Line
```powershell
cd d:\project\attendance_system
python gdrive_sync.py
```

### 3️⃣ API
```powershell
curl -X POST http://127.0.0.1:5000/api/gdrive/upload-students
curl -X POST http://127.0.0.1:5000/api/gdrive/sync-attendance
curl -X POST http://127.0.0.1:5000/api/gdrive/download-registry
```

---

## 📋 Operations

| Operation | What It Does | Files Affected |
|-----------|--------------|----------------|
| **Upload Students** | Send photos + names to Drive | `dataset/*.jpg` → Drive |
| **Sync Attendance** | Backup attendance logs | `*.csv` → Drive JSON |
| **Download Registry** | Get students from Drive | Drive → `students.json` + `dataset/` |
| **Run All** | Execute 1 → 2 → 3 | All of the above |

---

## ⚙️ One-Time Setup (Required First!)

1. **Get credentials.json**:
   - Go to: https://console.cloud.google.com/
   - Create project → Enable Drive API
   - Create OAuth credentials → Download JSON
   - Rename to `credentials.json`
   - Place in: `d:\project\attendance_system\`

2. **First Authentication**:
   - Run any sync operation
   - Browser opens → Login → Allow
   - `token.pickle` created (reused next time)

**Full Guide**: See [GOOGLE_DRIVE_SETUP.md](./GOOGLE_DRIVE_SETUP.md)

---

## 🎯 Quick Test

```powershell
# Check credentials
cd d:\project\attendance_system
python gdrive_sync.py
# Select option 5

# Upload current students
# Select option 1

# Verify on Drive:
# https://drive.google.com/drive/folders/1kGHHhJZ74vG97SZJJhDTF2AcZjOWyZ1D
```

---

## 📁 Files Created

```
attendance_system/
├── credentials.json    ← OAuth credentials (KEEP PRIVATE!)
├── token.pickle        ← Auth token (auto-generated)
├── gdrive_sync.py      ← CLI sync tool ✅
├── gdrive_integration.py ← Drive API wrapper ✅
└── web/
    ├── gdrive.html     ← Web UI ✅
    └── gdrive.js       ← Client logic ✅
```

---

## 🔐 Security

**Keep Private**:
- `credentials.json` - OAuth client secret
- `token.pickle` - Your access token

**Add to .gitignore**:
```gitignore
credentials.json
token.pickle
```

**Revoke Access**: https://myaccount.google.com/permissions

---

## ✅ Status Check

```powershell
# Via CLI
python gdrive_sync.py  # Option 5

# Via API
curl http://127.0.0.1:5000/api/gdrive/status
```

---

## 🐛 Common Issues

| Problem | Solution |
|---------|----------|
| "Missing credentials.json" | Download from Google Cloud Console |
| "Authentication failed" | Delete `token.pickle` and re-auth |
| "Permission denied" | Add email as OAuth test user |
| Web UI says "Not configured" | Check credentials.json location + restart server |

---

## 📊 What's on Drive

After sync, folder contains:

```
<StudentID>.jpg           ← Face photo
<StudentID>_data.json     ← {id, name, image_file_id}
attendance_<timestamp>.json  ← Attendance backup
```

**Folder**: https://drive.google.com/drive/folders/1kGHHhJZ74vG97SZJJhDTF2AcZjOWyZ1D

---

## 🎓 Current Students

Your system has:
- **SUJITH** (23951A04M3) - ✅ Photo exists
- **Sample Student 1** (101)
- **Sample Student 2** (102)

---

## 💡 Pro Tips

1. **Batch Upload**: Register multiple students, then upload all at once
2. **Regular Backups**: Run "Sync Attendance" daily
3. **Team Sync**: Share Drive folder → Each member authenticates once
4. **Offline Work**: System works without Drive (sync when online)

---

**Need Help?** See full docs:
- [GOOGLE_DRIVE_SETUP.md](./GOOGLE_DRIVE_SETUP.md) - Detailed setup
- [GDRIVE_IMPLEMENTATION.md](./GDRIVE_IMPLEMENTATION.md) - Technical details
- [QUICK_START.md](./QUICK_START.md) - System overview

**Ready to sync!** 🚀
