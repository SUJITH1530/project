const API = `${window.location.origin}/api`;
let adminStudents = {}; // roll -> name

// Show message helper
function showMessage(msg, isError = false) {
  const msgEl = document.getElementById("message");
  msgEl.innerText = msg;
  msgEl.style.display = "block";
  msgEl.style.background = isError ? "#fee2e2" : "#d1fae5";
  msgEl.style.color = isError ? "#991b1b" : "#065f46";
  setTimeout(() => {
    msgEl.style.display = "none";
  }, 4000);
}

// Load admin3 students into dropdown
async function loadAdminStudents() {
  try {
    const res = await fetch(`${API}/admin3/students`);
    const data = await res.json();
    adminStudents = data.students || {};
    const select = document.getElementById("student-select");
    select.innerHTML = '<option value="">-- Select Student --</option>';
    Object.entries(adminStudents).forEach(([roll, name]) => {
      const opt = document.createElement("option");
      opt.value = roll;
      opt.textContent = `${roll} - ${name}`;
      select.appendChild(opt);
    });
  } catch (err) {
    adminStudents = {};
    console.error("Load admin students error:", err);
    showMessage("Error loading students from Admin3", true);
  }
}

// Load registered face students list (for info)
async function loadFaceStudents() {
  try {
    const res = await fetch(`${API}/face/students`);
    const data = await res.json();
    const list = document.getElementById("student-list");
    
    if (!data.students || data.students.length === 0) {
      list.innerHTML = '<p style="text-align:center;color:#888">No students registered yet</p>';
      return;
    }
    
    list.innerHTML = data.students.map(s => `
      <div class="student-item">
        <div>
          <div><strong>${s.name}</strong> (ID: ${s.id})</div>
          <div style="color:#888;font-size:14px">${s.has_photo ? "✓ Photo Captured" : "⚠ No Photo"}</div>
        </div>
        <div>
          <button onclick="editStudent('${s.id}', '${s.name}')" style="padding:8px 16px;background:#3b82f6;color:white;border:none;border-radius:6px;cursor:pointer;margin-right:5px">Edit</button>
          <button onclick="deleteStudent('${s.id}')" style="padding:8px 16px;background:#ef4444;color:white;border:none;border-radius:6px;cursor:pointer">Delete</button>
        </div>
      </div>
    `).join("");
  } catch (err) {
    console.error("Load students error:", err);
  }
}

// Capture face photo for selected student
async function capturePhoto(selectedId) {
  const roll = selectedId || document.getElementById("student-select").value.trim();
  if (!roll) {
    showMessage("Select a student first", true);
    return;
  }
  
  try {
    showMessage("Opening camera... Press SPACE to capture, ESC to cancel");
    const res = await fetch(`${API}/face/capture`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ student_id: roll })
    });
    const data = await res.json();
    if (data.ok) {
      showMessage("Photo captured successfully!");
      loadFaceStudents();
    } else {
      showMessage(data.error || "Failed to capture photo", true);
    }
  } catch (err) {
    console.error("Capture error:", err);
    showMessage("Error capturing photo", true);
  }
}

// Register student
document.getElementById("register-btn").addEventListener("click", async () => {
  const roll = document.getElementById("student-select").value.trim();
  const name = adminStudents[roll];
  if (!roll || !name) {
    showMessage("Select a student first", true);
    return;
  }
  
  try {
    const res = await fetch(`${API}/face/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ student_id: roll, student_name: name })
    });
    const data = await res.json();
    if (data.ok) {
      showMessage(`Registered ${roll} - ${name}. Now capture their photo.`);
      loadFaceStudents();
    } else {
      showMessage(data.error || "Registration failed", true);
    }
  } catch (err) {
    console.error("Register error:", err);
    showMessage("Error registering student", true);
  }
});

document.getElementById("capture-btn").addEventListener("click", () => {
  capturePhoto();
});

// Edit student
async function editStudent(studentId, currentName) {
  const newName = prompt(`Edit Student Name (ID: ${studentId}):`, currentName);
  if (!newName || newName === currentName) return;
  
  try {
    const res = await fetch(`${API}/face/student`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ student_id: studentId, student_name: newName })
    });
    
    const data = await res.json();
    if (data.ok) {
      showMessage("✓ Student updated successfully!");
      loadFaceStudents();
    } else {
      showMessage(data.error || "Update failed", true);
    }
  } catch (err) {
    console.error("Edit error:", err);
    showMessage("Error updating student", true);
  }
}

// Delete student
async function deleteStudent(studentId) {
  if (!confirm(`Delete student ${studentId} and their photo?`)) return;
  
  try {
    const res = await fetch(`${API}/face/student`, {
      method: "DELETE",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ student_id: studentId })
    });
    
    const data = await res.json();
    if (data.ok) {
      showMessage("✓ Student deleted successfully!");
      loadFaceStudents();
    } else {
      showMessage(data.error || "Delete failed", true);
    }
  } catch (err) {
    console.error("Delete error:", err);
    showMessage("Error deleting student", true);
  }
}

// Logout
document.getElementById("logout").addEventListener("click", (e) => {
  e.preventDefault();
  window.location.href = "/";
});

// Load on page load
loadAdminStudents();
loadFaceStudents();
