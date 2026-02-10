const API = `${window.location.origin}/api`;
let studentRegistry = {}; // Store registered students

async function loadStats() {
  const res = await fetch(`${API}/admin3/stats`);
  const stats = await res.json();
  document.getElementById("stat-total").textContent = stats.total_students || 0;
  document.getElementById("stat-today").textContent = stats.today || 0;
  document.getElementById("stat-unique").textContent = stats.unique_students || 0;
}

async function loadStudentRegistry() {
  try {
    const res = await fetch(`${API}/admin3/students`);
    if (!res.ok) return;
    const data = await res.json();
    studentRegistry = data.students || {};
    loadStudentTable();
  } catch (e) {
    console.error("Error loading student registry:", e);
  }
}

function loadStudentTable() {
  const tbody = document.getElementById("student-records");
  tbody.innerHTML = "";
  
  if (Object.keys(studentRegistry).length === 0) {
    tbody.innerHTML = "<tr><td colspan='4' style='text-align:center;padding:20px;color:#999'>No students imported yet. Upload an Excel file to get started.</td></tr>";
    return;
  }
  
  Object.entries(studentRegistry).forEach(([rollNo, name]) => {
    const tr = document.createElement("tr");
    tr.dataset.roll = rollNo;
    tr.dataset.name = name;
    tr.style.cursor = "pointer";
    tr.title = "Click to scan this student";
    tr.addEventListener("click", () => startFaceScanFromAdmin3(rollNo, name));
    tr.innerHTML = `
      <td>${rollNo}</td>
      <td>${name}</td>
      <td><span style="color:#10b981;font-weight:bold">✓ Registered</span></td>
      <td>
        <button onclick="event.stopPropagation(); deleteStudent('${rollNo}')" style="padding:6px 12px;background:#ef4444;color:white;border:none;border-radius:6px;cursor:pointer">Delete</button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

async function deleteStudent(rollNo) {
  if (!confirm(`Delete student ${rollNo}?`)) return;
  
  try {
    const res = await fetch(`${API}/admin3/students/${rollNo}`, {
      method: "DELETE"
    });
    const data = await res.json();
    
    if (data.ok) {
      alert("✓ Student deleted");
      loadStudentRegistry();
    } else {
      alert("✗ Error: " + data.error);
    }
  } catch (e) {
    alert("✗ Error: " + e.message);
  }
}

async function importExcel() {
  const fileInput = document.getElementById("excel-file");
  if (!fileInput.files.length) {
    alert("Please select an Excel file");
    return;
  }
  
  const file = fileInput.files[0];
  const reader = new FileReader();
  
  reader.onload = async (e) => {
    try {
      const content = e.target.result;
      let students = [];
      
      // Handle CSV
      if (file.name.endsWith(".csv")) {
        const lines = content.split("\n").slice(1); // Skip header
        students = lines
          .filter(line => line.trim())
          .map(line => {
            const cols = line.split(",");
            return {
              rollNo: cols[0]?.trim(),
              name: cols[1]?.trim()
            };
          })
          .filter(s => s.rollNo && s.name);
      } else {
        // Handle XLSX/XLS
        const XLSX = window.XLSX;
        if (!XLSX) {
          alert("XLSX library not loaded. Using CSV import instead.");
          return;
        }
        
        const workbook = XLSX.read(content, { type: "binary" });
        const worksheet = workbook.Sheets[workbook.SheetNames[0]];
        const data = XLSX.utils.sheet_to_json(worksheet);
        
        // Helper function to find column value with flexible matching
        const getColumnValue = (row, possibleNames) => {
          // First try exact matches
          for (let name of possibleNames) {
            if (row[name] !== undefined && row[name] !== null && row[name] !== "") {
              return String(row[name]).trim();
            }
          }
          // Try case-insensitive match
          const keys = Object.keys(row);
          for (let name of possibleNames) {
            const found = keys.find(k => k.toLowerCase() === name.toLowerCase());
            if (found && row[found] !== undefined && row[found] !== null && row[found] !== "") {
              return String(row[found]).trim();
            }
          }
          return "";
        };
        
        students = data.map(row => ({
          rollNo: getColumnValue(row, [
            "Roll Number", "RollNumber", "Roll_Number", "rollNo", "roll_no", 
            "StudentID", "Student ID", "Student_ID", "student_id", "ID", "id",
            "Roll No", "Roll no", "roll number", "ROLL NUMBER"
          ]),
          name: getColumnValue(row, [
            "Name", "name", "NAME", "Student Name", "StudentName", "student_name",
            "Full Name", "FullName", "full_name", "STUDENT NAME"
          ])
        })).filter(s => s.rollNo && s.name);
      }
      
      if (!students.length) {
        alert("No valid students found.\n\nExpected format:\n• Column 1: Roll Number (or RollNumber, StudentID, ID, etc.)\n• Column 2: Name (or Student Name, etc.)\n\nMake sure:\n✓ First row contains headers\n✓ At least one student row with both values filled");
        return;
      }
      
      // Upload to server
      const res = await fetch(`${API}/admin3/students/import`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ students })
      });
      
      const data = await res.json();
      if (data.ok) {
        alert(`✓ Successfully imported ${data.count} students`);
        fileInput.value = "";
        loadStudentRegistry();
      } else {
        alert("✗ Error: " + data.error);
      }
    } catch (e) {
      alert("✗ Error parsing file: " + e.message);
    }
  };
  
  reader.readAsBinaryString(file);
}


async function loadRecords() {
  const res = await fetch(`${API}/admin3/attendance`);
  const rows = await res.json();
  const tbody = document.getElementById("records");
  tbody.innerHTML = "";
  rows.forEach(r => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td>${r.StudentID}</td>
      <td>${r.Name}</td>
      <td>${r.Date}</td>
      <td>${r.Time}</td>
      <td>${r.Period}</td>
      <td>
        <button class="edit-btn" onclick="editRecord('${r.StudentID}', '${r.Date}', '${r.Time}', '${r.Period}')" style="padding:6px 12px;background:#3b82f6;color:white;border:none;border-radius:6px;cursor:pointer;margin-right:5px">Edit</button>
        <button class="delete-btn" onclick="deleteRecord('${r.StudentID}', '${r.Date}', '${r.Time}', '${r.Period}')" style="padding:6px 12px;background:#ef4444;color:white;border:none;border-radius:6px;cursor:pointer">Delete</button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

async function generateSummary() {
  const res = await fetch(`${API}/admin3/attendance`);
  const attendanceRows = await res.json();
  
  // Get today's date in local timezone (YYYY-MM-DD)
  const today = new Date().toLocaleDateString('en-CA');
  const todayAttendance = attendanceRows.filter(r => r.Date === today);
  
  // Get all registered students
  const presentStudents = new Set(todayAttendance.map(r => r.StudentID));
  
  const tbody = document.getElementById("summary-records");
  tbody.innerHTML = "";
  
  // Show each student with their status
  Object.entries(studentRegistry).forEach(([rollNo, name]) => {
    const tr = document.createElement("tr");
    const status = presentStudents.has(rollNo) ? "✓ Present" : "✗ Absent";
    const statusColor = presentStudents.has(rollNo) ? "#10b981" : "#ef4444";
    tr.innerHTML = `
      <td>${rollNo}</td>
      <td>${name}</td>
      <td style="color:${statusColor};font-weight:bold">${status}</td>
    `;
    tbody.appendChild(tr);
  });
  
  document.getElementById("summary-section").style.display = "block";
}

async function editRecord(studentId, date, time, period) {
  const newName = prompt(`Edit Student Name for ${studentId}:`, "");
  if (!newName) return;
  
  const newPeriod = prompt(`Edit Period (current: ${period}):`, period);
  if (!newPeriod) return;
  
  try {
    const res = await fetch(`${API}/admin3/attendance`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ 
        student_id: studentId, 
        date: date, 
        time: time,
        old_period: period,
        new_name: newName,
        new_period: newPeriod
      })
    });
    const data = await res.json();
    
    if (data.ok) {
      alert("✓ Record updated successfully");
      loadStats();
      loadRecords();
    } else {
      alert("✗ Error: " + (data.error || "Update failed"));
    }
  } catch (e) {
    alert("✗ Error: " + e.message);
  }
}

async function deleteRecord(studentId, date, time, period) {
  if (!confirm(`Delete attendance for ${studentId} on ${date} at ${time}?`)) return;
  
  try {
    const res = await fetch(`${API}/admin3/attendance`, {
      method: "DELETE",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ student_id: studentId, date: date, time: time, period: period })
    });
    const data = await res.json();
    
    if (data.ok) {
      alert("✓ Record deleted successfully");
      loadStats();
      loadRecords();
    } else {
      alert("✗ Error: " + (data.error || "Delete failed"));
    }
  } catch (e) {
    alert("✗ Error: " + e.message);
  }
}

async function resetAllRecords() {
  if (!confirm("⚠️ WARNING: This will delete ALL attendance records! Are you sure?")) return;
  if (!confirm("This action cannot be undone. Continue?")) return;
  
  try {
    const res = await fetch(`${API}/admin3/attendance/reset`, {
      method: "DELETE"
    });
    const data = await res.json();
    
    if (data.ok) {
      alert("✓ All records have been reset");
      loadStats();
      loadRecords();
    } else {
      alert("✗ Error: " + (data.error || "Reset failed"));
    }
  } catch (e) {
    alert("✗ Error: " + e.message);
  }
}

async function startFaceScanFromAdmin3(rollNo, name) {
  try {
    const periodSelect = document.getElementById("period");
    const period = (periodSelect?.value || "1").trim() || "1";
    const res = await fetch(`${API}/admin3/select-student`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ student_id: rollNo.trim(), student_name: name.trim(), period })
    });
    const data = await res.json();
    if (data.ok) {
      window.location.href = "/face.html?from=admin3";
    } else {
      alert(data.error || "Could not start face scan");
    }
  } catch (e) {
    alert("✗ Error starting face scan: " + e.message);
  }
}

document.getElementById("start-scan").addEventListener("click", async () => {
  const period = document.getElementById("period").value;
  
  if (Object.keys(studentRegistry).length === 0) {
    alert("⚠️ No students registered yet. Please import students first.");
    return;
  }
  
  const results = document.getElementById("results");
  results.style.display = "block";
  results.innerHTML = "<strong>Scanner starting...</strong><br>Opening camera on server... This may take a moment.<br><small style='color:#666'>If camera doesn't open, use Browser Camera Scanner instead.</small>";
  
  try {
    const res = await fetch(`${API}/admin3/scan`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ period })
    });
    const data = await res.json();
    
    if (data.ok) {
      results.innerHTML = `<strong>✓ Scan Complete!</strong><br>Marked Present: ${data.marked_count} students<br>${data.students.map(s => `- ${s.Name} (${s.StudentID})`).join('<br>')}`;
      loadStats();
      loadRecords();
    } else {
      // Enhanced error message with actionable steps
      const errorMsg = data.error || "Unknown error occurred";
      const isCameraError = errorMsg.toLowerCase().includes("camera");
      
      results.innerHTML = `
        <div style="background:#fee2e2;border-left:4px solid #ef4444;padding:15px;border-radius:8px;">
          <strong style="color:#991b1b;">✗ Error:</strong>
          <p style="margin:10px 0;color:#7f1d1d;">${errorMsg}</p>
          ${isCameraError ? `
            <div style="background:#fef3c7;padding:12px;border-radius:6px;margin-top:12px;">
              <p style="margin:0 0 10px;color:#92400e;font-weight:600;">💡 Solution: Use Browser Camera Scanner</p>
              <p style="margin:0 0 10px;color:#92400e;font-size:14px;">
                The Browser Camera Scanner works more reliably for web applications and can access cameras remotely.
              </p>
              <a href="/camera-scanner.html" 
                 style="display:inline-block;padding:10px 20px;background:#3b82f6;color:white;border-radius:8px;text-decoration:none;font-weight:600;margin-top:8px;">
                🌐 Open Browser Camera Scanner
              </a>
            </div>
          ` : ''}
        </div>
      `;
    }
  } catch (e) {
    results.innerHTML = `
      <div style="background:#fee2e2;border-left:4px solid #ef4444;padding:15px;border-radius:8px;">
        <strong style="color:#991b1b;">✗ Connection Error:</strong>
        <p style="margin:10px 0;color:#7f1d1d;">${e.message}</p>
        <p style="margin:10px 0;color:#7f1d1d;font-size:14px;">Try using the Browser Camera Scanner for better reliability.</p>
        <a href="/camera-scanner.html" 
           style="display:inline-block;padding:10px 20px;background:#3b82f6;color:white;border-radius:8px;text-decoration:none;font-weight:600;margin-top:8px;">
          🌐 Open Browser Camera Scanner
        </a>
      </div>
    `;
  }
});

document.getElementById("import-btn").addEventListener("click", importExcel);

document.getElementById("view-students-btn").addEventListener("click", () => {
  const tbody = document.getElementById("student-records");
  if (tbody.style.display === "none") {
    tbody.style.display = "";
  }
});

document.getElementById("show-summary-btn").addEventListener("click", generateSummary);

document.getElementById("clear-students-btn").addEventListener("click", async () => {
  if (!confirm("⚠️ Delete all students? This action cannot be undone.")) return;
  
  try {
    const res = await fetch(`${API}/admin3/students/clear/all`, {
      method: "DELETE"
    });
    const data = await res.json();
    
    if (data.ok) {
      alert("✓ All students cleared");
      loadStudentRegistry();
    } else {
      alert("✗ Error: " + data.error);
    }
  } catch (e) {
    alert("✗ Error: " + e.message);
  }
});


document.getElementById("logout").addEventListener("click", (e) => {
  e.preventDefault();
  window.location.href = "/";
});

function exportTableToPDF() {
  const summaryTable = document.getElementById("summary-records");
  if (!summaryTable || summaryTable.innerHTML.trim() === "") {
    alert("Please generate the Present/Absent Summary first!");
    return;
  }
  
  // Get today's date in local timezone
  const today = new Date().toLocaleDateString('en-CA');
  const todayDate = new Date().toLocaleDateString('en-IN', { year: 'numeric', month: '2-digit', day: '2-digit' });
  
  // Collect student data
  let presentCount = 0;
  let absentCount = 0;
  let tableData = [];
  let statusList = [];
  
  const rows = summaryTable.querySelectorAll("tr");
  let sNo = 1;
  
  rows.forEach(row => {
    const rollNo = row.querySelector("td:nth-child(1)")?.textContent.trim() || "";
    const name = row.querySelector("td:nth-child(2)")?.textContent.trim() || "";
    const statusCell = row.querySelector("td:nth-child(3)");
    const statusText = statusCell?.textContent.trim() || "";
    const isPresent = statusText.includes("Present");
    
    if (isPresent) {
      presentCount++;
    } else {
      absentCount++;
    }
    
    tableData.push([String(sNo++), rollNo, name, ""]);
    statusList.push(isPresent);
  });
  
  // Use jsPDF
  const { jsPDF } = window.jspdf;
  const doc = new jsPDF();
  
  // Add header
  doc.setFont(undefined, "bold");
  doc.setFontSize(14);
  doc.text("Institute of Aeronautical Engineering", 105, 15, { align: "center" });
  
  doc.setFont(undefined, "normal");
  doc.setFontSize(11);
  doc.text("ECE-B", 105, 22, { align: "center" });
  
  doc.setFont(undefined, "bold");
  doc.setFontSize(13);
  doc.text("Face-Only Attendance Summary", 105, 30, { align: "center" });
  
  doc.setFont(undefined, "normal");
  doc.setFontSize(10);
  doc.text(`Date: ${todayDate}`, 105, 37, { align: "center" });
  
  // Add table with color styling
  doc.autoTable({
    startY: 45,
    head: [["S.No", "Roll No", "Name", "Status"]],
    body: tableData,
    headStyles: {
      fillColor: [31, 41, 55],
      textColor: [255, 255, 255],
      fontStyle: "bold",
      halign: "center"
    },
    bodyStyles: {
      textColor: [0, 0, 0],
      fontSize: 10
    },
    columnStyles: {
      0: { halign: "center", cellWidth: 15 },
      1: { halign: "left", cellWidth: 35 },
      2: { halign: "left" },
      3: { halign: "center", cellWidth: 30 }
    },
    didDrawCell: function(data) {
      // Draw status with color in column 3
      if (data.column.index === 3 && data.row.section === 'body') {
        const rowIndex = data.row.index;
        if (rowIndex < statusList.length) {
          const isPresent = statusList[rowIndex];
          const statusText = isPresent ? "✓ Present" : "✗ Absent";
          
          // Set text color based on status
          if (isPresent) {
            doc.setTextColor(16, 185, 129); // Green for Present
          } else {
            doc.setTextColor(239, 68, 68); // Red for Absent
          }
          
          // Write the text in the cell center
          const cellX = data.cell.x + data.cell.width / 2;
          const cellY = data.cell.y + data.cell.height / 2 + 2;
          doc.setFontSize(10);
          doc.text(statusText, cellX, cellY, { align: "center", maxWidth: data.cell.width - 2 });
          
          // Reset color
          doc.setTextColor(0, 0, 0);
        }
      }
    },
    didDrawPage: function(data) {
      // Reset text color
      doc.setTextColor(0, 0, 0);
      
      // Footer
      const pageSize = doc.internal.pageSize;
      const pageHeight = pageSize.getHeight();
      
      doc.setFontSize(9);
      doc.setFont(undefined, "normal");
      doc.text(`Total Students: ${presentCount + absentCount} | Present: ${presentCount} | Absent: ${absentCount} | Percentage: ${((presentCount / (presentCount + absentCount)) * 100).toFixed(2)}%`, 10, pageHeight - 10);
    }
  });
  
  // Save PDF
  doc.save(`Face_Attendance_Summary_${today}.pdf`);
}

document.getElementById("reset-btn").addEventListener("click", resetAllRecords);
document.getElementById("export-pdf-btn").addEventListener("click", exportTableToPDF);

loadStats();
loadRecords();
loadStudentRegistry();
