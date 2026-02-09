const API = `${window.location.origin}/api`;

const loginCard = document.getElementById("login-card");
const dashboard = document.getElementById("dashboard");

const username = document.getElementById("username");
const password = document.getElementById("password");
const signin = document.getElementById("signin");

const rfid = document.getElementById("rfid");
const start = document.getElementById("start");
const refresh = document.getElementById("refresh");
const gridBody = document.querySelector("#grid tbody");

signin.addEventListener("click", async () => {
  const res = await fetch(`${API}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username: username.value, password: password.value })
  });
  if (res.ok) {
    const data = await res.json();
    if (data.role === "admin1") {
      window.location.href = "/admin1.html";
    } else if (data.role === "admin3") {
      window.location.href = "/admin3.html";
    } else if (data.role === "face") {
      window.location.href = "/face.html";
    } else if (data.role === "attendance") {
      window.location.href = "/attendance.html";
    } else {
      loginCard.classList.add("hidden");
      dashboard.classList.remove("hidden");
    }
  } else {
    alert("Invalid credentials");
  }
});

start.addEventListener("click", async () => {
  const id = rfid.value.trim();
  if (!id) { alert("Please enter RFID number"); return; }
  const res = await fetch(`${API}/attendance`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ rfid: id })
  });
  const data = await res.json();
  if (data.ok) alert("Attendance Marked ✔ (Close camera with ESC)");
  else alert(data.error || "Attendance not marked. Check camera access and ensure face images exist in dataset folder.");
});

refresh.addEventListener("click", async () => {
  const res = await fetch(`${API}/attendance`);
  const rows = await res.json();
  gridBody.innerHTML = "";
  rows.forEach(r => {
    const tr = document.createElement("tr");
    tr.innerHTML = `<td>${r.RFID}</td><td>${r.Date}</td><td>${r.Time}</td>`;
    gridBody.appendChild(tr);
  });
});
