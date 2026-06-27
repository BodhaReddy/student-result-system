# 🎓 EduTrack – Student Result Management System

A modern, full-stack web app built with **Flask + MySQL + Bootstrap 5**.

---

## ✅ Features
- **Admin Portal** – Dashboard, manage students, subjects & results
- **Student Portal** – View personal results with grade breakdown
- Role-based login (admin / student)
- Auto grade calculation (A+, A, B, C, D, F)
- Live grade preview when entering results
- Search & filter in all tables
- Responsive modern UI

---

## 🚀 Quick Setup (3 steps)

### 1. Install dependencies
```bash
py -m pip install -r requirements.txt
```

### 2. Set up the database
Make sure MySQL is running, then:
```bash
mysql -u root -p < setup_db.sql
```

### 3. Configure & run
Open `app.py` and update your MySQL password:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YOUR_PASSWORD_HERE',   # ← change this
    'database': 'student_result_db'
}
```
Then run:
```bash
python app.py
```
Open `http://localhost:5000`

---

## 🔑 Demo Login Credentials
| Role    | Username | Password    |
|---------|----------|-------------|
| Admin   | admin    | admin123    |
| Student | riya     | student123  |
| Student | arjun    | student123  |
| Student | priya    | student123  |

---

## 📁 Project Structure
```
student_result_system/
├── app.py              # Flask routes & logic
├── setup_db.sql        # Database + seed data
├── requirements.txt
└── templates/
    ├── base.html           # Sidebar layout
    ├── login.html          # Login page
    ├── admin_dashboard.html
    ├── manage_students.html
    ├── add_student.html
    ├── manage_subjects.html
    ├── manage_results.html
    └── student_dashboard.html
```

---

## 🛠️ Tech Stack
- **Backend**: Python (Flask)
- **Database**: MySQL
- **Frontend**: HTML, CSS, Bootstrap 5, Bootstrap Icons
- **Auth**: Session-based with SHA-256 hashed passwords
