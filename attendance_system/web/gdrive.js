const API_URL = "http://127.0.0.1:5000";

// Show message helper
function showMessage(elementId, msg, type = 'info') {
  const el = document.getElementById(elementId);
  el.innerText = msg;
  el.className = 'message-box message-' + type;
  el.style.display = 'block';
  
  if (type !== 'error') {
    setTimeout(() => {
      el.style.display = 'none';
    }, 5000);
  }
}

// Check Google Drive status
async function checkStatus() {
  try {
    const res = await fetch(`${API_URL}/api/gdrive/status`);
    const data = await res.json();
    
    if (!data.available || !data.credentials) {
      document.getElementById('credentials-warning').style.display = 'block';
      showMessage('status-message', 
        '⚠️ Google Drive not configured. See setup instructions below.', 
        'error');
    } else {
      showMessage('status-message', 
        '✅ Google Drive connected and ready', 
        'success');
    }
  } catch (err) {
    console.error('Status check error:', err);
  }
}

// Get student count
async function loadStudentCount() {
  try {
    const res = await fetch(`${API_URL}/api/face/students`);
    const data = await res.json();
    const count = data.students ? data.students.length : 0;
    document.getElementById('student-count').innerText = count + ' student(s)';
  } catch (err) {
    document.getElementById('student-count').innerText = 'Error loading';
  }
}

// Upload students to Google Drive
async function uploadStudents() {
  const btn = document.getElementById('btn-upload');
  btn.disabled = true;
  btn.innerText = 'Uploading...';
  showMessage('msg-upload', '📤 Uploading student photos and data...', 'info');
  
  try {
    const res = await fetch(`${API_URL}/api/gdrive/upload-students`, {
      method: 'POST'
    });
    const data = await res.json();
    
    if (data.ok) {
      showMessage('msg-upload', '✅ ' + data.message, 'success');
    } else {
      showMessage('msg-upload', '❌ ' + (data.error || 'Upload failed'), 'error');
    }
  } catch (err) {
    showMessage('msg-upload', '❌ Error: ' + err.message, 'error');
  } finally {
    btn.disabled = false;
    btn.innerText = 'Upload to Drive';
  }
}

// Sync attendance logs
async function syncAttendance() {
  const btn = document.getElementById('btn-sync');
  btn.disabled = true;
  btn.innerText = 'Syncing...';
  showMessage('msg-sync', '📊 Syncing attendance logs...', 'info');
  
  try {
    const res = await fetch(`${API_URL}/api/gdrive/sync-attendance`, {
      method: 'POST'
    });
    const data = await res.json();
    
    if (data.ok) {
      showMessage('msg-sync', '✅ ' + data.message, 'success');
    } else {
      showMessage('msg-sync', '❌ ' + (data.error || 'Sync failed'), 'error');
    }
  } catch (err) {
    showMessage('msg-sync', '❌ Error: ' + err.message, 'error');
  } finally {
    btn.disabled = false;
    btn.innerText = 'Sync Logs';
  }
}

// Download student registry
async function downloadRegistry() {
  const btn = document.getElementById('btn-download');
  btn.disabled = true;
  btn.innerText = 'Downloading...';
  showMessage('msg-download', '📥 Downloading student registry...', 'info');
  
  try {
    const res = await fetch(`${API_URL}/api/gdrive/download-registry`, {
      method: 'POST'
    });
    const data = await res.json();
    
    if (data.ok) {
      showMessage('msg-download', '✅ ' + data.message, 'success');
      loadStudentCount(); // Refresh count
    } else {
      showMessage('msg-download', '❌ ' + (data.error || 'Download failed'), 'error');
    }
  } catch (err) {
    showMessage('msg-download', '❌ Error: ' + err.message, 'error');
  } finally {
    btn.disabled = false;
    btn.innerText = 'Download Registry';
  }
}

// Run all operations
async function runAll() {
  const btn = document.getElementById('btn-all');
  btn.disabled = true;
  btn.innerText = 'Running...';
  
  showMessage('msg-all', '🚀 Step 1/3: Uploading students...', 'info');
  await uploadStudents();
  
  await new Promise(r => setTimeout(r, 2000)); // Wait 2s
  
  showMessage('msg-all', '🚀 Step 2/3: Syncing attendance...', 'info');
  await syncAttendance();
  
  await new Promise(r => setTimeout(r, 2000)); // Wait 2s
  
  showMessage('msg-all', '🚀 Step 3/3: Downloading registry...', 'info');
  await downloadRegistry();
  
  showMessage('msg-all', '✅ All operations completed!', 'success');
  btn.disabled = false;
  btn.innerText = 'Run All';
}

// Logout
document.getElementById('logout').addEventListener('click', (e) => {
  e.preventDefault();
  window.location.href = '/';
});

// Load on page load
checkStatus();
loadStudentCount();
