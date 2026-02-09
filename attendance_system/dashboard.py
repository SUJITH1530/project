import os
import tkinter as tk
from tkinter import messagebox, ttk

# Local import of attendance functions
from attendance import mark_attendance_interactive, ATTENDANCE_FILE

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin@123"

class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smart Attendance - Login")
        self.geometry("360x220")
        self.resizable(False, False)

        tk.Label(self, text="Username").pack(pady=(20, 5))
        self.username = tk.Entry(self)
        self.username.pack()

        tk.Label(self, text="Password").pack(pady=(10, 5))
        self.password = tk.Entry(self, show="*")
        self.password.pack()

        tk.Button(self, text="Sign In", command=self.authenticate).pack(pady=15)

    def authenticate(self):
        u = self.username.get().strip()
        p = self.password.get().strip()
        if u == ADMIN_USERNAME and p == ADMIN_PASSWORD:
            self.destroy()
            DashboardWindow()
        else:
            messagebox.showerror("Login Failed", "Invalid credentials")

class DashboardWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smart Attendance - Dashboard")
        self.geometry("560x420")
        self.resizable(False, False)

        tk.Label(self, text="RFID Number").pack(pady=(15, 5))
        self.rfid_entry = tk.Entry(self, width=30)
        self.rfid_entry.pack()

        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="Start Attendance", command=self.start_attendance).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame, text="View Attendance", command=self.view_attendance).grid(row=0, column=1, padx=10)
        tk.Button(btn_frame, text="Exit", command=self.destroy).grid(row=0, column=2, padx=10)

        self.tree = None
        self.mainloop()

    def start_attendance(self):
        rfid = self.rfid_entry.get().strip()
        if not rfid:
            messagebox.showwarning("Missing RFID", "Please enter an RFID number.")
            return
        marked = mark_attendance_interactive(rfid)
        if marked:
            messagebox.showinfo("Success", "Attendance Marked ✔")
        else:
            messagebox.showwarning("Not Marked", "Attendance not marked. Press ESC to close camera.")

    def view_attendance(self):
        if not os.path.exists(ATTENDANCE_FILE):
            messagebox.showinfo("No Data", "Attendance file not found.")
            return
        import csv
        if self.tree:
            self.tree.destroy()
        self.tree = ttk.Treeview(self, columns=("RFID", "Date", "Time"), show="headings")
        for col in ("RFID", "Date", "Time"):
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor="center", width=150)
        with open(ATTENDANCE_FILE, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                self.tree.insert("", tk.END, values=(row["RFID"], row["Date"], row["Time"]))
        self.tree.pack(fill=tk.BOTH, expand=True, pady=10)


if __name__ == "__main__":
    LoginWindow()
