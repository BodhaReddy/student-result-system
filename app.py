from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import mysql.connector
from mysql.connector import Error
from functools import wraps
import hashlib
import os

app = Flask(__name__)
app.secret_key = 'your_secret_key_change_in_production'

# ─── DB CONFIG ───────────────────────────────────────────────
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '2006may28',       # <-- your MySQL password
    'database': 'student_result_db'
}

def get_db():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        return conn
    except Error as e:
        print(f"DB Error: {e}")
        return None

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ─── AUTH DECORATORS ─────────────────────────────────────────
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash('Admin access required.', 'error')
            return redirect(url_for('student_dashboard'))
        return f(*args, **kwargs)
    return decorated

# ─── ROUTES ──────────────────────────────────────────────────
@app.route('/')
def index():
    if 'user_id' in session:
        if session['role'] == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('student_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = hash_password(request.form['password'])
        conn = get_db()
        if conn:
            cur = conn.cursor(dictionary=True)
            cur.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
            user = cur.fetchone()
            conn.close()
            if user:
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']
                session['name'] = user['full_name']
                if user['role'] == 'admin':
                    return redirect(url_for('admin_dashboard'))
                return redirect(url_for('student_dashboard'))
            flash('Invalid username or password.', 'error')
        else:
            flash('Database connection failed.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# ─── ADMIN ROUTES ────────────────────────────────────────────
@app.route('/admin')
@admin_required
def admin_dashboard():
    conn = get_db()
    stats = {'students': 0, 'subjects': 0, 'results': 0, 'avg_score': 0}
    recent_results = []
    if conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT COUNT(*) AS c FROM users WHERE role='student'")
        stats['students'] = cur.fetchone()['c']
        cur.execute("SELECT COUNT(*) AS c FROM subjects")
        stats['subjects'] = cur.fetchone()['c']
        cur.execute("SELECT COUNT(*) AS c FROM results")
        stats['results'] = cur.fetchone()['c']
        cur.execute("SELECT AVG(marks_obtained) AS avg FROM results")
        avg = cur.fetchone()['avg']
        stats['avg_score'] = round(avg, 1) if avg else 0
        cur.execute("""
            SELECT r.id, u.full_name, s.subject_name, r.marks_obtained, r.max_marks, r.grade, r.exam_date
            FROM results r
            JOIN users u ON r.student_id = u.id
            JOIN subjects s ON r.subject_id = s.id
            ORDER BY r.created_at DESC LIMIT 8
        """)
        recent_results = cur.fetchall()
        conn.close()
    return render_template('admin_dashboard.html', stats=stats, recent_results=recent_results)

@app.route('/admin/students')
@admin_required
def manage_students():
    conn = get_db()
    students = []
    if conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT u.id, u.full_name, u.username, u.email, u.roll_number, u.class_name,
                   COUNT(r.id) AS result_count,
                   COALESCE(AVG(r.marks_obtained), 0) AS avg_marks
            FROM users u
            LEFT JOIN results r ON r.student_id = u.id
            WHERE u.role='student'
            GROUP BY u.id ORDER BY u.full_name
        """)
        students = cur.fetchall()
        conn.close()
    return render_template('manage_students.html', students=students)

@app.route('/admin/students/add', methods=['GET', 'POST'])
@admin_required
def add_student():
    if request.method == 'POST':
        data = {
            'full_name': request.form['full_name'],
            'username': request.form['username'],
            'email': request.form['email'],
            'roll_number': request.form['roll_number'],
            'class_name': request.form['class_name'],
            'password': hash_password(request.form['password'])
        }
        conn = get_db()
        if conn:
            try:
                cur = conn.cursor()
                cur.execute("""INSERT INTO users (full_name, username, email, roll_number, class_name, password, role)
                               VALUES (%(full_name)s, %(username)s, %(email)s, %(roll_number)s, %(class_name)s, %(password)s, 'student')""", data)
                conn.commit()
                flash('Student added successfully!', 'success')
                return redirect(url_for('manage_students'))
            except Error as e:
                flash(f'Error: {e}', 'error')
            finally:
                conn.close()
    return render_template('add_student.html')

@app.route('/admin/students/delete/<int:student_id>', methods=['POST'])
@admin_required
def delete_student(student_id):
    conn = get_db()
    if conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM results WHERE student_id=%s", (student_id,))
        cur.execute("DELETE FROM users WHERE id=%s AND role='student'", (student_id,))
        conn.commit()
        conn.close()
        flash('Student removed.', 'success')
    return redirect(url_for('manage_students'))

@app.route('/admin/subjects')
@admin_required
def manage_subjects():
    conn = get_db()
    subjects = []
    if conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT s.*, COUNT(r.id) as result_count FROM subjects s LEFT JOIN results r ON r.subject_id=s.id GROUP BY s.id ORDER BY s.subject_name")
        subjects = cur.fetchall()
        conn.close()
    return render_template('manage_subjects.html', subjects=subjects)

@app.route('/admin/subjects/add', methods=['POST'])
@admin_required
def add_subject():
    conn = get_db()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute("INSERT INTO subjects (subject_name, subject_code, max_marks) VALUES (%s, %s, %s)",
                        (request.form['subject_name'], request.form['subject_code'], request.form['max_marks']))
            conn.commit()
            flash('Subject added!', 'success')
        except Error as e:
            flash(f'Error: {e}', 'error')
        finally:
            conn.close()
    return redirect(url_for('manage_subjects'))

@app.route('/admin/subjects/delete/<int:sid>', methods=['POST'])
@admin_required
def delete_subject(sid):
    conn = get_db()
    if conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM results WHERE subject_id=%s", (sid,))
        cur.execute("DELETE FROM subjects WHERE id=%s", (sid,))
        conn.commit()
        conn.close()
        flash('Subject deleted.', 'success')
    return redirect(url_for('manage_subjects'))

@app.route('/admin/results')
@admin_required
def manage_results():
    conn = get_db()
    results, students, subjects = [], [], []
    if conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("""
            SELECT r.id, u.full_name, u.roll_number, s.subject_name, r.marks_obtained,
                   COALESCE(NULLIF(r.max_marks, 0), 100) AS max_marks, r.grade, r.exam_date, r.remarks
            FROM results r
            JOIN users u ON r.student_id=u.id
            JOIN subjects s ON r.subject_id=s.id
            ORDER BY r.exam_date DESC
        """)
        results = cur.fetchall()
        cur.execute("SELECT id, full_name, roll_number FROM users WHERE role='student' ORDER BY full_name")
        students = cur.fetchall()
        cur.execute("SELECT id, subject_name, max_marks FROM subjects ORDER BY subject_name")
        subjects = cur.fetchall()
        conn.close()
    return render_template('manage_results.html', results=results, students=students, subjects=subjects)

@app.route('/admin/results/add', methods=['POST'])
@admin_required
def add_result():
    marks = int(request.form['marks_obtained'])
    max_marks = int(request.form['max_marks'])

    # Validate marks
    if max_marks > 100:
        flash('Maximum marks cannot exceed 100.', 'error')
        return redirect(url_for('manage_results'))
    if marks > max_marks:
        flash(f'Marks obtained ({marks}) cannot exceed maximum marks ({max_marks}).', 'error')
        return redirect(url_for('manage_results'))
    if marks < 0:
        flash('Marks cannot be negative.', 'error')
        return redirect(url_for('manage_results'))

    pct = (marks / max_marks) * 100
    grade = 'A+' if pct >= 90 else 'A' if pct >= 80 else 'B' if pct >= 70 else 'C' if pct >= 60 else 'D' if pct >= 50 else 'F'
    conn = get_db()
    if conn:
        try:
            cur = conn.cursor()
            cur.execute("""INSERT INTO results (student_id, subject_id, marks_obtained, max_marks, grade, exam_date, remarks)
                           VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                        (request.form['student_id'], request.form['subject_id'],
                         marks, max_marks, grade, request.form['exam_date'], request.form.get('remarks', '')))
            conn.commit()
            flash('Result added successfully!', 'success')
        except Error as e:
            flash(f'Error: {e}', 'error')
        finally:
            conn.close()
    return redirect(url_for('manage_results'))

@app.route('/admin/results/delete/<int:rid>', methods=['POST'])
@admin_required
def delete_result(rid):
    conn = get_db()
    if conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM results WHERE id=%s", (rid,))
        conn.commit()
        conn.close()
        flash('Result deleted.', 'success')
    return redirect(url_for('manage_results'))

# ─── STUDENT ROUTES ──────────────────────────────────────────
@app.route('/student')
@login_required
def student_dashboard():
    if session['role'] == 'admin':
        return redirect(url_for('admin_dashboard'))
    conn = get_db()
    results, student = [], {}
    if conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM users WHERE id=%s", (session['user_id'],))
        student = cur.fetchone()
        cur.execute("""
            SELECT s.subject_name, r.marks_obtained, r.max_marks, r.grade, r.exam_date, r.remarks
            FROM results r JOIN subjects s ON r.subject_id=s.id
            WHERE r.student_id=%s ORDER BY r.exam_date DESC
        """, (session['user_id'],))
        results = cur.fetchall()
        conn.close()
    total = sum(r['marks_obtained'] for r in results)
    max_total = sum(r['max_marks'] for r in results)
    percentage = round((total / max_total) * 100, 1) if max_total else 0
    return render_template('student_dashboard.html', student=student, results=results,
                           total=total, max_total=max_total, percentage=percentage)

# ─── API: subject max marks ──────────────────────────────────
@app.route('/api/subject/<int:sid>')
@admin_required
def get_subject(sid):
    conn = get_db()
    if conn:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT max_marks FROM subjects WHERE id=%s", (sid,))
        row = cur.fetchone()
        conn.close()
        return jsonify(row or {})
    return jsonify({})

if __name__ == '__main__':
    app.run(debug=True)
