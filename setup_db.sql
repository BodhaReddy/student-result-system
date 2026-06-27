-- ============================================================
-- Student Result Management System – Database Setup
-- Run this file once: mysql -u root -p < setup_db.sql
-- ============================================================

CREATE DATABASE IF NOT EXISTS student_result_db;
USE student_result_db;

-- Users table (admin + students)
CREATE TABLE IF NOT EXISTS users (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    full_name   VARCHAR(100) NOT NULL,
    username    VARCHAR(50)  NOT NULL UNIQUE,
    email       VARCHAR(120),
    password    VARCHAR(255) NOT NULL,
    role        ENUM('admin','student') DEFAULT 'student',
    roll_number VARCHAR(20),
    class_name  VARCHAR(50),
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Subjects table
CREATE TABLE IF NOT EXISTS subjects (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    subject_name VARCHAR(100) NOT NULL,
    subject_code VARCHAR(20)  NOT NULL UNIQUE,
    max_marks    INT DEFAULT 100,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Results table
CREATE TABLE IF NOT EXISTS results (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    student_id      INT NOT NULL,
    subject_id      INT NOT NULL,
    marks_obtained  INT NOT NULL,
    max_marks       INT NOT NULL DEFAULT 100,
    grade           VARCHAR(5),
    exam_date       DATE,
    remarks         TEXT,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id) REFERENCES users(id),
    FOREIGN KEY (subject_id) REFERENCES subjects(id)
);

-- ── Seed Data ────────────────────────────────────────────────

-- Admin account  (password: admin123)
INSERT INTO users (full_name, username, email, password, role) VALUES
('Admin User', 'admin', 'admin@school.com',
 SHA2('admin123', 256), 'admin');

-- Sample students  (password: student123)
INSERT INTO users (full_name, username, email, password, role, roll_number, class_name) VALUES
('Riya Sharma',   'riya',   'riya@school.com',   SHA2('student123',256), 'student', 'CS2024001', 'CS-A'),
('Arjun Mehta',   'arjun',  'arjun@school.com',  SHA2('student123',256), 'student', 'CS2024002', 'CS-A'),
('Priya Nair',    'priya',  'priya@school.com',  SHA2('student123',256), 'student', 'CS2024003', 'CS-B'),
('Rohan Verma',   'rohan',  'rohan@school.com',  SHA2('student123',256), 'student', 'CS2024004', 'CS-B');

-- Sample subjects
INSERT INTO subjects (subject_name, subject_code, max_marks) VALUES
('Mathematics',          'MATH101', 100),
('Computer Science',     'CS101',   100),
('Physics',              'PHY101',  100),
('English',              'ENG101',  100),
('Data Structures',      'CS201',   100);

-- Sample results
INSERT INTO results (student_id, subject_id, marks_obtained, max_marks, grade, exam_date) VALUES
(2, 1, 88, 100, 'A',  '2024-11-15'),
(2, 2, 95, 100, 'A+', '2024-11-16'),
(2, 3, 74, 100, 'B',  '2024-11-17'),
(2, 4, 81, 100, 'A',  '2024-11-18'),
(3, 1, 62, 100, 'C',  '2024-11-15'),
(3, 2, 78, 100, 'B',  '2024-11-16'),
(3, 3, 55, 100, 'D',  '2024-11-17'),
(4, 1, 91, 100, 'A+', '2024-11-15'),
(4, 2, 87, 100, 'A',  '2024-11-16'),
(4, 5, 79, 100, 'B',  '2024-11-17'),
(5, 1, 70, 100, 'B',  '2024-11-15'),
(5, 3, 66, 100, 'C',  '2024-11-17');
