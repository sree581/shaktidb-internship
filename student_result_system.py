#!/usr/bin/env python3

# ============================================================
# Student Result Management System
# Author: Sreenandana
# Database: ShaktiDB (PostgreSQL 17.7)
# Description: A comprehensive student result management
#              system with full CRUD operations, grade
#              calculation, reports, and analytics.
# Version: 1.0
# Date: 2026-06-01
# ============================================================

import psycopg2
import sys
import os
from datetime import datetime

# -------------------- DATABASE CONFIG --------------------

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "student_db",
    "user": "postgres",
}

# -------------------- COLORS --------------------

class Color:
    RED     = "\033[0;31m"
    GREEN   = "\033[0;32m"
    YELLOW  = "\033[1;33m"
    BLUE    = "\033[0;34m"
    CYAN    = "\033[0;36m"
    MAGENTA = "\033[0;35m"
    BOLD    = "\033[1m"
    RESET   = "\033[0m"

def red(text):     return f"{Color.RED}{text}{Color.RESET}"
def green(text):   return f"{Color.GREEN}{text}{Color.RESET}"
def yellow(text):  return f"{Color.YELLOW}{text}{Color.RESET}"
def blue(text):    return f"{Color.BLUE}{text}{Color.RESET}"
def cyan(text):    return f"{Color.CYAN}{text}{Color.RESET}"
def bold(text):    return f"{Color.BOLD}{text}{Color.RESET}"
def magenta(text): return f"{Color.MAGENTA}{text}{Color.RESET}"

# -------------------- UTILITIES --------------------

def clear():
    os.system("clear")

def print_header():
    clear()
    print(cyan("=" * 60))
    print(cyan(bold("     Student Result Management System v1.0")))
    print(cyan(f"     Powered by ShaktiDB (PostgreSQL 17.7)"))
    print(cyan("=" * 60))
    print()

def print_success(msg): print(green(f"[SUCCESS] {msg}"))
def print_error(msg):   print(red(f"[ERROR] {msg}"))
def print_info(msg):    print(blue(f"[INFO] {msg}"))
def print_warning(msg): print(yellow(f"[WARNING] {msg}"))

def divider():
    print(cyan("-" * 60))

def pause():
    input(yellow("\nPress Enter to continue..."))

def get_input(prompt, required=True):
    while True:
        value = input(bold(prompt)).strip()
        if value or not required:
            return value
        print_error("This field cannot be empty.")

def get_int(prompt, min_val=None, max_val=None):
    while True:
        try:
            value = int(input(bold(prompt)).strip())
            if min_val is not None and value < min_val:
                print_error(f"Value must be at least {min_val}.")
                continue
            if max_val is not None and value > max_val:
                print_error(f"Value must be at most {max_val}.")
                continue
            return value
        except ValueError:
            print_error("Please enter a valid number.")

def get_float(prompt, min_val=0.0, max_val=100.0):
    while True:
        try:
            value = float(input(bold(prompt)).strip())
            if value < min_val or value > max_val:
                print_error(f"Value must be between {min_val} and {max_val}.")
                continue
            return value
        except ValueError:
            print_error("Please enter a valid number.")

# -------------------- GRADE LOGIC --------------------

def calculate_grade(marks):
    if marks >= 90:   return "O",  10.0
    elif marks >= 80: return "A+",  9.0
    elif marks >= 70: return "A",   8.0
    elif marks >= 60: return "B+",  7.0
    elif marks >= 50: return "B",   6.0
    elif marks >= 40: return "C",   5.0
    else:             return "F",   0.0

def calculate_cgpa(results):
    if not results:
        return 0.0
    total_points = sum(r["grade_point"] * r["credits"] for r in results)
    total_credits = sum(r["credits"] for r in results)
    return round(total_points / total_credits, 2) if total_credits > 0 else 0.0

def get_result_status(results):
    for r in results:
        if r["grade"] == "F":
            return red("FAIL")
    return green("PASS")

# -------------------- DATABASE --------------------

class Database:
    def __init__(self):
        self.conn = None
        self.cursor = None

    def connect(self):
        try:
            self.conn = psycopg2.connect(**DB_CONFIG)
            self.cursor = self.conn.cursor()
            print_success("Connected to ShaktiDB successfully.")
            return True
        except psycopg2.OperationalError as e:
            print_error(f"Could not connect to ShaktiDB: {e}")
            print_info("Make sure ShaktiDB is running and 'student_db' exists.")
            return False

    def disconnect(self):
        if self.cursor: self.cursor.close()
        if self.conn:   self.conn.close()

    def commit(self):
        self.conn.commit()

    def rollback(self):
        self.conn.rollback()

    def execute(self, query, params=None):
        self.cursor.execute(query, params)

    def fetchall(self):
        return self.cursor.fetchall()

    def fetchone(self):
        return self.cursor.fetchone()

    def setup_tables(self):
        queries = [
            """
            CREATE TABLE IF NOT EXISTS departments (
                dept_id   SERIAL PRIMARY KEY,
                dept_name VARCHAR(100) NOT NULL UNIQUE,
                dept_code VARCHAR(10)  NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT NOW()
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS students (
                student_id   SERIAL PRIMARY KEY,
                roll_number  VARCHAR(20)  NOT NULL UNIQUE,
                name         VARCHAR(100) NOT NULL,
                email        VARCHAR(100) UNIQUE,
                phone        VARCHAR(15),
                dept_id      INTEGER REFERENCES departments(dept_id),
                semester     INTEGER NOT NULL CHECK (semester BETWEEN 1 AND 8),
                batch_year   INTEGER NOT NULL,
                created_at   TIMESTAMP DEFAULT NOW()
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS subjects (
                subject_id   SERIAL PRIMARY KEY,
                subject_code VARCHAR(20)  NOT NULL UNIQUE,
                subject_name VARCHAR(100) NOT NULL,
                credits      INTEGER NOT NULL CHECK (credits BETWEEN 1 AND 5),
                dept_id      INTEGER REFERENCES departments(dept_id),
                semester     INTEGER NOT NULL CHECK (semester BETWEEN 1 AND 8)
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS results (
                result_id   SERIAL PRIMARY KEY,
                student_id  INTEGER REFERENCES students(student_id) ON DELETE CASCADE,
                subject_id  INTEGER REFERENCES subjects(subject_id) ON DELETE CASCADE,
                marks       NUMERIC(5,2) NOT NULL CHECK (marks BETWEEN 0 AND 100),
                grade       VARCHAR(3),
                grade_point NUMERIC(3,1),
                exam_date   DATE DEFAULT CURRENT_DATE,
                created_at  TIMESTAMP DEFAULT NOW(),
                UNIQUE(student_id, subject_id)
            )
            """
        ]
        try:
            for q in queries:
                self.execute(q)
            self.commit()
            print_success("Database tables initialized.")
        except Exception as e:
            self.rollback()
            print_error(f"Table setup failed: {e}")

# -------------------- DEPARTMENT OPERATIONS --------------------

def add_department(db):
    print_header()
    print(bold("--- Add Department ---\n"))
    name = get_input("Department Name: ")
    code = get_input("Department Code (e.g. CSE): ").upper()
    try:
        db.execute(
            "INSERT INTO departments (dept_name, dept_code) VALUES (%s, %s)",
            (name, code)
        )
        db.commit()
        print_success(f"Department '{name}' added successfully.")
    except Exception as e:
        db.rollback()
        print_error(f"Failed: {e}")
    pause()

def list_departments(db):
    db.execute("SELECT dept_id, dept_name, dept_code FROM departments ORDER BY dept_name")
    rows = db.fetchall()
    if not rows:
        print_warning("No departments found.")
        return []
    print(f"\n{'ID':<5} {'Code':<10} {'Department Name':<30}")
    divider()
    for r in rows:
        print(f"{r[0]:<5} {r[2]:<10} {r[1]:<30}")
    return rows

# -------------------- STUDENT OPERATIONS --------------------

def add_student(db):
    print_header()
    print(bold("--- Add Student ---\n"))
    list_departments(db)
    dept_id = get_int("\nEnter Department ID: ", min_val=1)
    roll    = get_input("Roll Number: ")
    name    = get_input("Student Name: ")
    email   = get_input("Email: ", required=False)
    phone   = get_input("Phone: ", required=False)
    sem     = get_int("Semester (1-8): ", 1, 8)
    batch   = get_int("Batch Year (e.g. 2023): ", 2000, 2100)
    try:
        db.execute(
            """INSERT INTO students
               (roll_number, name, email, phone, dept_id, semester, batch_year)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (roll, name, email or None, phone or None, dept_id, sem, batch)
        )
        db.commit()
        print_success(f"Student '{name}' added successfully.")
    except Exception as e:
        db.rollback()
        print_error(f"Failed: {e}")
    pause()

def view_students(db):
    print_header()
    print(bold("--- All Students ---\n"))
    db.execute("""
        SELECT s.student_id, s.roll_number, s.name, d.dept_code, s.semester, s.batch_year
        FROM students s
        LEFT JOIN departments d ON s.dept_id = d.dept_id
        ORDER BY s.roll_number
    """)
    rows = db.fetchall()
    if not rows:
        print_warning("No students found.")
        pause()
        return
    print(f"{'ID':<5} {'Roll No':<12} {'Name':<25} {'Dept':<8} {'Sem':<5} {'Batch'}")
    divider()
    for r in rows:
        print(f"{r[0]:<5} {r[1]:<12} {r[2]:<25} {r[3]:<8} {r[4]:<5} {r[5]}")
    pause()

def search_student(db):
    print_header()
    print(bold("--- Search Student ---\n"))
    term = get_input("Enter Roll Number or Name: ")
    db.execute("""
        SELECT s.student_id, s.roll_number, s.name, s.email, s.phone,
               d.dept_name, s.semester, s.batch_year
        FROM students s
        LEFT JOIN departments d ON s.dept_id = d.dept_id
        WHERE s.roll_number ILIKE %s OR s.name ILIKE %s
    """, (f"%{term}%", f"%{term}%"))
    rows = db.fetchall()
    if not rows:
        print_warning("No students found.")
        pause()
        return
    for r in rows:
        print(f"\n{bold('ID:')} {r[0]}  {bold('Roll:')} {r[1]}")
        print(f"{bold('Name:')} {r[2]}  {bold('Email:')} {r[3]}  {bold('Phone:')} {r[4]}")
        print(f"{bold('Dept:')} {r[5]}  {bold('Semester:')} {r[6]}  {bold('Batch:')} {r[7]}")
    pause()

def update_student(db):
    print_header()
    print(bold("--- Update Student ---\n"))
    sid = get_int("Enter Student ID to update: ", min_val=1)
    db.execute("SELECT name FROM students WHERE student_id = %s", (sid,))
    row = db.fetchone()
    if not row:
        print_error("Student not found.")
        pause()
        return
    print_info(f"Updating: {row[0]}")
    name  = get_input("New Name (or press Enter to skip): ", required=False)
    email = get_input("New Email (or press Enter to skip): ", required=False)
    phone = get_input("New Phone (or press Enter to skip): ", required=False)
    sem   = input(bold("New Semester (or press Enter to skip): ")).strip()
    try:
        if name:  db.execute("UPDATE students SET name=%s WHERE student_id=%s",  (name, sid))
        if email: db.execute("UPDATE students SET email=%s WHERE student_id=%s", (email, sid))
        if phone: db.execute("UPDATE students SET phone=%s WHERE student_id=%s", (phone, sid))
        if sem:   db.execute("UPDATE students SET semester=%s WHERE student_id=%s", (int(sem), sid))
        db.commit()
        print_success("Student updated successfully.")
    except Exception as e:
        db.rollback()
        print_error(f"Failed: {e}")
    pause()

def delete_student(db):
    print_header()
    print(bold("--- Delete Student ---\n"))
    sid = get_int("Enter Student ID to delete: ", min_val=1)
    db.execute("SELECT name, roll_number FROM students WHERE student_id = %s", (sid,))
    row = db.fetchone()
    if not row:
        print_error("Student not found.")
        pause()
        return
    confirm = get_input(f"Delete '{row[0]}' ({row[1]})? (yes/no): ")
    if confirm.lower() == "yes":
        try:
            db.execute("DELETE FROM students WHERE student_id = %s", (sid,))
            db.commit()
            print_success("Student deleted.")
        except Exception as e:
            db.rollback()
            print_error(f"Failed: {e}")
    else:
        print_info("Cancelled.")
    pause()

# -------------------- SUBJECT OPERATIONS --------------------

def add_subject(db):
    print_header()
    print(bold("--- Add Subject ---\n"))
    list_departments(db)
    dept_id = get_int("\nDepartment ID: ", min_val=1)
    code    = get_input("Subject Code: ").upper()
    name    = get_input("Subject Name: ")
    credits = get_int("Credits (1-5): ", 1, 5)
    sem     = get_int("Semester (1-8): ", 1, 8)
    try:
        db.execute(
            "INSERT INTO subjects (subject_code, subject_name, credits, dept_id, semester) VALUES (%s,%s,%s,%s,%s)",
            (code, name, credits, dept_id, sem)
        )
        db.commit()
        print_success(f"Subject '{name}' added.")
    except Exception as e:
        db.rollback()
        print_error(f"Failed: {e}")
    pause()

def list_subjects(db):
    db.execute("""
        SELECT s.subject_id, s.subject_code, s.subject_name, s.credits, s.semester, d.dept_code
        FROM subjects s LEFT JOIN departments d ON s.dept_id = d.dept_id
        ORDER BY s.semester, s.subject_code
    """)
    rows = db.fetchall()
    if not rows:
        print_warning("No subjects found.")
        return []
    print(f"\n{'ID':<5} {'Code':<12} {'Subject Name':<30} {'Credits':<8} {'Sem':<5} {'Dept'}")
    divider()
    for r in rows:
        print(f"{r[0]:<5} {r[1]:<12} {r[2]:<30} {r[3]:<8} {r[4]:<5} {r[5]}")
    return rows

# -------------------- RESULT OPERATIONS --------------------

def add_result(db):
    print_header()
    print(bold("--- Add Result ---\n"))
    roll = get_input("Student Roll Number: ")
    db.execute("SELECT student_id, name FROM students WHERE roll_number = %s", (roll,))
    student = db.fetchone()
    if not student:
        print_error("Student not found.")
        pause()
        return
    print_info(f"Student: {student[1]}")
    list_subjects(db)
    sub_id = get_int("\nSubject ID: ", min_val=1)
    marks  = get_float("Marks (0-100): ")
    grade, grade_point = calculate_grade(marks)
    try:
        db.execute("""
            INSERT INTO results (student_id, subject_id, marks, grade, grade_point)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (student_id, subject_id)
            DO UPDATE SET marks=%s, grade=%s, grade_point=%s, exam_date=CURRENT_DATE
        """, (student[0], sub_id, marks, grade, grade_point, marks, grade, grade_point))
        db.commit()
        print_success(f"Result saved. Grade: {grade} ({grade_point})")
    except Exception as e:
        db.rollback()
        print_error(f"Failed: {e}")
    pause()

def view_student_result(db):
    print_header()
    print(bold("--- View Student Result ---\n"))
    roll = get_input("Enter Roll Number: ")
    db.execute("""
        SELECT s.name, s.roll_number, d.dept_name, s.semester, s.batch_year
        FROM students s LEFT JOIN departments d ON s.dept_id = d.dept_id
        WHERE s.roll_number = %s
    """, (roll,))
    student = db.fetchone()
    if not student:
        print_error("Student not found.")
        pause()
        return
    db.execute("""
        SELECT sub.subject_code, sub.subject_name, sub.credits,
               r.marks, r.grade, r.grade_point, r.exam_date
        FROM results r
        JOIN subjects sub ON r.subject_id = sub.subject_id
        JOIN students s ON r.student_id = s.student_id
        WHERE s.roll_number = %s
        ORDER BY sub.subject_code
    """, (roll,))
    results = db.fetchall()

    print(cyan("\n" + "=" * 60))
    print(cyan(bold(f"  RESULT CARD")))
    print(cyan("=" * 60))
    print(f"  {bold('Name:')}     {student[0]}")
    print(f"  {bold('Roll No:')}  {student[1]}")
    print(f"  {bold('Dept:')}     {student[2]}")
    print(f"  {bold('Semester:')} {student[3]}   {bold('Batch:')} {student[4]}")
    print(cyan("-" * 60))

    if not results:
        print_warning("  No results found for this student.")
        pause()
        return

    print(f"  {'Code':<12} {'Subject':<25} {'Cr':<4} {'Marks':<8} {'Grade':<6} {'GP'}")
    print(cyan("-" * 60))
    result_list = []
    for r in results:
        grade_colored = green(r[4]) if r[4] != "F" else red(r[4])
        print(f"  {r[0]:<12} {r[1]:<25} {r[2]:<4} {r[3]:<8} {grade_colored:<6} {r[5]}")
        result_list.append({"grade": r[4], "grade_point": r[5], "credits": r[2]})

    cgpa = calculate_cgpa(result_list)
    status = get_result_status(result_list)
    total_marks = sum(r[3] for r in results)
    avg_marks = total_marks / len(results)

    print(cyan("-" * 60))
    print(f"  {bold('Total Subjects:')} {len(results)}")
    print(f"  {bold('Average Marks:')}  {avg_marks:.2f}")
    print(f"  {bold('CGPA:')}           {cgpa}")
    print(f"  {bold('Result:')}         {status}")
    print(cyan("=" * 60))
    pause()

def class_topper(db):
    print_header()
    print(bold("--- Class Topper Report ---\n"))
    sem = get_int("Enter Semester: ", 1, 8)
    db.execute("""
        SELECT s.roll_number, s.name, d.dept_code,
               ROUND(AVG(r.grade_point * sub.credits) / NULLIF(SUM(sub.credits),0), 2) AS cgpa,
               COUNT(r.result_id) AS subjects
        FROM students s
        JOIN results r ON s.student_id = r.student_id
        JOIN subjects sub ON r.subject_id = sub.subject_id
        JOIN departments d ON s.dept_id = d.dept_id
        WHERE s.semester = %s
        GROUP BY s.student_id, s.roll_number, s.name, d.dept_code
        ORDER BY cgpa DESC
        LIMIT 10
    """, (sem,))
    rows = db.fetchall()
    if not rows:
        print_warning("No results found for this semester.")
        pause()
        return
    print(f"\n{'Rank':<6} {'Roll':<12} {'Name':<25} {'Dept':<8} {'CGPA':<8} {'Subjects'}")
    divider()
    for i, r in enumerate(rows, 1):
        rank = f"#{i}"
        if i == 1: rank = green(f"#{i} 🏆")
        print(f"{rank:<6} {r[0]:<12} {r[1]:<25} {r[2]:<8} {r[3]:<8} {r[4]}")
    pause()

def subject_analysis(db):
    print_header()
    print(bold("--- Subject-wise Analysis ---\n"))
    list_subjects(db)
    sub_id = get_int("\nEnter Subject ID: ", min_val=1)
    db.execute("""
        SELECT sub.subject_name,
               COUNT(r.result_id) AS total,
               ROUND(AVG(r.marks), 2) AS avg_marks,
               MAX(r.marks) AS highest,
               MIN(r.marks) AS lowest,
               SUM(CASE WHEN r.grade = 'F' THEN 1 ELSE 0 END) AS failures
        FROM results r
        JOIN subjects sub ON r.subject_id = sub.subject_id
        WHERE r.subject_id = %s
        GROUP BY sub.subject_name
    """, (sub_id,))
    row = db.fetchone()
    if not row:
        print_warning("No results found for this subject.")
        pause()
        return
    pass_count = row[1] - row[5]
    pass_pct = (pass_count / row[1] * 100) if row[1] > 0 else 0
    print(f"\n{bold('Subject:')}   {row[0]}")
    print(f"{bold('Students:')}  {row[1]}")
    print(f"{bold('Average:')}   {row[2]}")
    print(f"{bold('Highest:')}   {green(str(row[3]))}")
    print(f"{bold('Lowest:')}    {red(str(row[4]))}")
    print(f"{bold('Pass:')}      {pass_count} ({pass_pct:.1f}%)")
    print(f"{bold('Fail:')}      {red(str(row[5]))}")
    pause()

def department_report(db):
    print_header()
    print(bold("--- Department-wise Report ---\n"))
    db.execute("""
        SELECT d.dept_name, d.dept_code,
               COUNT(DISTINCT s.student_id) AS students,
               ROUND(AVG(r.marks), 2) AS avg_marks,
               ROUND(AVG(r.grade_point * sub.credits) / NULLIF(AVG(sub.credits),0), 2) AS avg_cgpa
        FROM departments d
        LEFT JOIN students s ON d.dept_id = s.dept_id
        LEFT JOIN results r ON s.student_id = r.student_id
        LEFT JOIN subjects sub ON r.subject_id = sub.subject_id
        GROUP BY d.dept_id, d.dept_name, d.dept_code
        ORDER BY d.dept_name
    """)
    rows = db.fetchall()
    if not rows:
        print_warning("No data found.")
        pause()
        return
    print(f"\n{'Department':<30} {'Code':<8} {'Students':<10} {'Avg Marks':<12} {'Avg CGPA'}")
    divider()
    for r in rows:
        print(f"{r[0]:<30} {r[1]:<8} {r[2]:<10} {str(r[3]):<12} {r[4]}")
    pause()

# -------------------- MENUS --------------------

def student_menu(db):
    while True:
        print_header()
        print(bold("  STUDENT MANAGEMENT"))
        divider()
        print("  1. Add Student")
        print("  2. View All Students")
        print("  3. Search Student")
        print("  4. Update Student")
        print("  5. Delete Student")
        print("  0. Back")
        divider()
        choice = get_input("Choice: ")
        if   choice == "1": add_student(db)
        elif choice == "2": view_students(db)
        elif choice == "3": search_student(db)
        elif choice == "4": update_student(db)
        elif choice == "5": delete_student(db)
        elif choice == "0": break
        else: print_error("Invalid choice.")

def subject_menu(db):
    while True:
        print_header()
        print(bold("  SUBJECT MANAGEMENT"))
        divider()
        print("  1. Add Subject")
        print("  2. View All Subjects")
        print("  0. Back")
        divider()
        choice = get_input("Choice: ")
        if   choice == "1": add_subject(db)
        elif choice == "2": view_all_subjects(db)
        elif choice == "0": break
        else: print_error("Invalid choice.")

def view_all_subjects(db):
    print_header()
    print(bold("--- All Subjects ---\n"))
    list_subjects(db)
    pause()

def result_menu(db):
    while True:
        print_header()
        print(bold("  RESULT MANAGEMENT"))
        divider()
        print("  1. Add / Update Result")
        print("  2. View Student Result Card")
        print("  0. Back")
        divider()
        choice = get_input("Choice: ")
        if   choice == "1": add_result(db)
        elif choice == "2": view_student_result(db)
        elif choice == "0": break
        else: print_error("Invalid choice.")

def reports_menu(db):
    while True:
        print_header()
        print(bold("  REPORTS & ANALYTICS"))
        divider()
        print("  1. Class Topper (by Semester)")
        print("  2. Subject-wise Analysis")
        print("  3. Department-wise Report")
        print("  0. Back")
        divider()
        choice = get_input("Choice: ")
        if   choice == "1": class_topper(db)
        elif choice == "2": subject_analysis(db)
        elif choice == "3": department_report(db)
        elif choice == "0": break
        else: print_error("Invalid choice.")

def setup_menu(db):
    while True:
        print_header()
        print(bold("  SETUP"))
        divider()
        print("  1. Add Department")
        print("  2. View Departments")
        print("  0. Back")
        divider()
        choice = get_input("Choice: ")
        if   choice == "1": add_department(db)
        elif choice == "2": view_depts(db)
        elif choice == "0": break
        else: print_error("Invalid choice.")

def view_depts(db):
    print_header()
    print(bold("--- Departments ---\n"))
    list_departments(db)
    pause()

def main_menu(db):
    while True:
        print_header()
        print(bold("  MAIN MENU"))
        divider()
        print("  1. Student Management")
        print("  2. Subject Management")
        print("  3. Result Management")
        print("  4. Reports & Analytics")
        print("  5. Setup (Departments)")
        print("  0. Exit")
        divider()
        choice = get_input("Choice: ")
        if   choice == "1": student_menu(db)
        elif choice == "2": subject_menu(db)
        elif choice == "3": result_menu(db)
        elif choice == "4": reports_menu(db)
        elif choice == "5": setup_menu(db)
        elif choice == "0":
            print_info("Thank you for using Student Result Management System!")
            break
        else:
            print_error("Invalid choice.")

# -------------------- MAIN --------------------

def main():
    print_header()
    print_info("Connecting to ShaktiDB...")
    db = Database()
    if not db.connect():
        sys.exit(1)
    db.setup_tables()
    pause()
    try:
        main_menu(db)
    except KeyboardInterrupt:
        print_info("\nExiting...")
    finally:
        db.disconnect()
        print_info("Disconnected from ShaktiDB.")

if __name__ == "__main__":
    main()
