const API = `${window.location.origin}/api`;

// Load stats
async function loadStats() {
  const res = await fetch(`${API}/attendance/stats`);
  const stats = await res.json();
  document.getElementById("stat-total").textContent = stats.total || 0;
  document.getElementById("stat-today").textContent = stats.today || 0;
  document.getElementById("stat-unique").textContent = stats.unique_students || 0;
}

// Load attendance records
async function loadAttendance(url = `${API}/attendance`) {
  const res = await fetch(url);
  const rows = await res.json();
  const tbody = document.querySelector("#grid tbody");
  tbody.innerHTML = "";
  rows.forEach(r => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${r.RFID}</td>
      <td>${r.Date}</td>
      <td>${r.Time}</td>
      <td><button class="delete-btn" data-rfid="${r.RFID}" data-date="${r.Date}" data-time="${r.Time}">Delete</button></td>
    `;
    tbody.appendChild(tr);
  });
  
  // Add delete event listeners
  document.querySelectorAll(".delete-btn").forEach(btn => {
    btn.addEventListener("click", async (e) => {
      const rfid = e.target.getAttribute("data-rfid");
      const date = e.target.getAttribute("data-date");
      const time = e.target.getAttribute("data-time");
      
      if (confirm(`Delete attendance for RFID ${rfid} on ${date} at ${time}?`)) {
        const res = await fetch(`${API}/attendance`, {
          method: "DELETE",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ rfid, date, time })
        });
        const result = await res.json();
        if (result.ok) {
          alert("Attendance deleted successfully");
          loadStats();
          loadAttendance();
          loadStudents();
        } else {
          alert(result.error || "Failed to delete attendance");
        }
      }
    });
  });
}

// Load student summary
async function loadStudents() {
  const res = await fetch(`${API}/students`);
  const students = await res.json();
  const grid = document.getElementById("student-grid");
  grid.innerHTML = "";
  students.forEach(s => {
    const card = document.createElement("div");
    card.className = "student-card";
    card.innerHTML = `
      <h4>RFID: ${s.rfid}</h4>
      <p>Total Attendance: <strong>${s.total_attendance}</strong></p>
      <p>Last Attendance: ${s.last_attendance || "N/A"}</p>
    `;
    grid.appendChild(card);
  });
}

// Mark attendance
document.getElementById("start").addEventListener("click", async () => {
  const rfid = document.getElementById("rfid").value.trim();
  if (!rfid) {
    alert("Please enter RFID number");
    return;
  }
  const res = await fetch(`${API}/attendance`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ rfid })
  });
  const data = await res.json();
  if (data.ok) {
    alert("✓ Attendance Marked Successfully (Close camera with ESC)");
    loadStats();
    loadAttendance();
    loadStudents();
  } else {
    const errorMsg = data.error || "Attendance not marked. Check camera access and ensure face images exist in dataset folder.";
    alert("⚠ Attendance Not Marked:\n\n" + errorMsg + "\n\nTip: Run 'python diagnose_face_recognition.py' for detailed diagnostics.");
  }
});

// Apply filter
document.getElementById("apply-filter").addEventListener("click", async () => {
  const start = document.getElementById("start-date").value;
  const end = document.getElementById("end-date").value;
  const rfid = document.getElementById("filter-rfid").value.trim();
  const params = new URLSearchParams();
  if (start) params.append("start", start);
  if (end) params.append("end", end);
  if (rfid) params.append("rfid", rfid);
  loadAttendance(`${API}/attendance/filter?${params.toString()}`);
});

// Clear filter
document.getElementById("clear-filter").addEventListener("click", () => {
  document.getElementById("start-date").value = "";
  document.getElementById("end-date").value = "";
  document.getElementById("filter-rfid").value = "";
  loadAttendance();
});

// Export CSV
document.getElementById("export-btn").addEventListener("click", () => {
  window.location.href = `${API}/attendance/export`;
});

// Logout
document.getElementById("logout").addEventListener("click", (e) => {
  e.preventDefault();
  if (confirm("Are you sure you want to logout?")) {
    window.location.href = "/";
  }
});

// Initial load
loadStats();
loadAttendance();
loadStudents();
