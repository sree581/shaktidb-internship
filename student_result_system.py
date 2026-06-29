#!/usr/bin/env python3
# Student Result Management System
# Author: Sreenandana
# Database: ShaktiDB

import psycopg2
import sys

def connect():
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            database="student_db",
            user="postgres"
        )
        print("Connected to ShaktiDB!")
        return conn
    except Exception as e:
        print(f"Connection Error: {e}")
        sys.exit(1)

conn = connect()
cursor = conn.cursor()

def create_tables():
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            dept_id SERIAL PRIMARY KEY,
            dept_name VARCHAR(100) NOT NULL UNIQUE,
            dept_code VARCHAR(10) NOT NULL UNIQUE
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id SERIAL PRIMARY KEY,
            roll_number VARCHAR(20) NOT NULL UNIQUE,
            name VARCHAR(100) NOT NULL,
            email VARCHAR(100),
            phone VARCHAR(15),
            dept_id INTEGER REFERENCES departments(dept_id),
            semester INTEGER CHECK (semester BETWEEN 1 AND 8),
            batch_year INTEGER
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS results (
            result_id SERIAL PRIMARY KEY,
            student_id INTEGER REFERENCES students(student_id),
            subject VARCHAR(100) NOT NULL,
            marks NUMERIC(5,2) CHECK (marks BETWEEN 0 AND 100),
            grade VARCHAR(3),
            exam_date DATE DEFAULT CURRENT_DATE,
            UNIQUE(student_id, subject)
        )
    """)
    conn.commit()
    print("Tables ready!")

create_tables()

def main_menu():
    while True:
        print("\n===== Student Result Management System =====")
        print("1. Department Management")
        print("2. Student Management")
        print("3. Result Management")
        print("4. Reports")
        print("0. Exit")
        choice = input("Enter choice: ").strip()
        if choice == "1":
            dept_menu()
        elif choice == "2":
            student_menu()
        elif choice == "3":
            result_menu()
        elif choice == "4":
            report_menu()
        elif choice == "0":
            print("Goodbye!")
            conn.close()
            sys.exit(0)
        else:
            print("Invalid choice!")

def dept_menu():
    print("\n-- Department Menu --")
    print("1. Add Department")
    print("2. View Departments")
    choice = input("Choice: ").strip()
    if choice == "1":
        add_department()
    elif choice == "2":
        view_departments()

def add_department():
    name = input("Department Name: ").strip()
    code = input("Department Code: ").strip().upper()
    try:
        cursor.execute("INSERT INTO departments (dept_name, dept_code) VALUES (%s, %s)", (name, code))
        conn.commit()
        print(f"Department '{name}' added!")
    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")

def view_departments():
    cursor.execute("SELECT dept_id, dept_code, dept_name FROM departments ORDER BY dept_name")
    rows = cursor.fetchall()
    if not rows:
        print("No departments found.")
        return
    print(f"\n{'ID':<5} {'Code':<10} {'Name'}")
    print("-" * 40)
    for r in rows:
        print(f"{r[0]:<5} {r[1]:<10} {r[2]}")

def student_menu():
    print("\n-- Student Menu --")
    print("1. Add Student")
    print("2. View All Students")
    print("3. Search Student")
    print("4. Update Student")
    print("5. Delete Student")
    choice = input("Choice: ").strip()
    if choice == "1": add_student()
    elif choice == "2": view_students()
    elif choice == "3": search_student()
    elif choice == "4": update_student()
    elif choice == "5": delete_student()

def add_student():
    view_departments()
    dept_id = input("Department ID: ").strip()
    roll = input("Roll Number: ").strip()
    name = input("Name: ").strip()
    email = input("Email: ").strip()
    phone = input("Phone: ").strip()
    sem = input("Semester (1-8): ").strip()
    batch = input("Batch Year: ").strip()
    try:
        cursor.execute("""
            INSERT INTO students (roll_number, name, email, phone, dept_id, semester, batch_year)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (roll, name, email, phone, int(dept_id), int(sem), int(batch)))
        conn.commit()
        print(f"Student '{name}' added!")
    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")

def view_students():
    cursor.execute("""
        SELECT s.student_id, s.roll_number, s.name, d.dept_code, s.semester, s.batch_year
        FROM students s LEFT JOIN departments d ON s.dept_id = d.dept_id
        ORDER BY s.roll_number
    """)
    rows = cursor.fetchall()
    if not rows:
        print("No students found.")
        return
    print(f"\n{'ID':<5} {'Roll':<12} {'Name':<25} {'Dept':<8} {'Sem':<5} {'Batch'}")
    print("-" * 60)
    for r in rows:
        print(f"{r[0]:<5} {r[1]:<12} {r[2]:<25} {r[3]:<8} {r[4]:<5} {r[5]}")

def search_student():
    term = input("Enter Roll Number or Name: ").strip()
    cursor.execute("""
        SELECT s.student_id, s.roll_number, s.name, s.email, s.phone, d.dept_name, s.semester
        FROM students s LEFT JOIN departments d ON s.dept_id = d.dept_id
        WHERE s.roll_number ILIKE %s OR s.name ILIKE %s
    """, (f"%{term}%", f"%{term}%"))
    rows = cursor.fetchall()
    if not rows:
        print("No students found.")
        return
    for r in rows:
        print(f"\nID: {r[0]} | Roll: {r[1]} | Name: {r[2]}")
        print(f"Email: {r[3]} | Phone: {r[4]} | Dept: {r[5]} | Sem: {r[6]}")

def update_student():
    sid = input("Enter Student ID to update: ").strip()
    cursor.execute("SELECT name FROM students WHERE student_id = %s", (sid,))
    row = cursor.fetchone()
    if not row:
        print("Student not found.")
        return
    print(f"Updating: {row[0]}")
    name  = input("New Name (Enter to skip): ").strip()
    email = input("New Email (Enter to skip): ").strip()
    phone = input("New Phone (Enter to skip): ").strip()
    sem   = input("New Semester (Enter to skip): ").strip()
    try:
        if name:  cursor.execute("UPDATE students SET name=%s WHERE student_id=%s", (name, sid))
        if email: cursor.execute("UPDATE students SET email=%s WHERE student_id=%s", (email, sid))
        if phone: cursor.execute("UPDATE students SET phone=%s WHERE student_id=%s", (phone, sid))
        if sem:   cursor.execute("UPDATE students SET semester=%s WHERE student_id=%s", (int(sem), sid))
        conn.commit()
        print("Student updated!")
    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")

def delete_student():
    sid = input("Enter Student ID to delete: ").strip()
    cursor.execute("SELECT name, roll_number FROM students WHERE student_id=%s", (sid,))
    row = cursor.fetchone()
    if not row:
        print("Student not found.")
        return
    confirm = input(f"Delete '{row[0]}' ({row[1]})? (yes/no): ").strip()
    if confirm.lower() == "yes":
        try:
            cursor.execute("DELETE FROM students WHERE student_id=%s", (sid,))
            conn.commit()
            print("Student deleted.")
        except Exception as e:
            conn.rollback()
            print(f"Error: {e}")
    else:
        print("Cancelled.")

def calculate_grade(marks):
    if marks >= 90:   return "O"
    elif marks >= 80: return "A+"
    elif marks >= 70: return "A"
    elif marks >= 60: return "B+"
    elif marks >= 50: return "B"
    elif marks >= 40: return "C"
    else:             return "F"

def result_menu():
    print("\n-- Result Menu --")
    print("1. Add Result")
    print("2. View Student Results")
    print("3. Update Result")
    choice = input("Choice: ").strip()
    if choice == "1": add_result()
    elif choice == "2": view_results()
    elif choice == "3": update_result()

def add_result():
    roll = input("Student Roll Number: ").strip()
    cursor.execute("SELECT student_id, name FROM students WHERE roll_number=%s", (roll,))
    student = cursor.fetchone()
    if not student:
        print("Student not found.")
        return
    print(f"Student: {student[1]}")
    subject = input("Subject Name: ").strip()
    marks = float(input("Marks (0-100): ").strip())
    grade = calculate_grade(marks)
    try:
        cursor.execute("""
            INSERT INTO results (student_id, subject, marks, grade)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (student_id, subject)
            DO UPDATE SET marks=%s, grade=%s, exam_date=CURRENT_DATE
        """, (student[0], subject, marks, grade, marks, grade))
        conn.commit()
        print(f"Result added! Grade: {grade}")
    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")

def view_results():
    roll = input("Enter Roll Number: ").strip()
    cursor.execute("SELECT student_id, name, semester FROM students WHERE roll_number=%s", (roll,))
    student = cursor.fetchone()
    if not student:
        print("Student not found.")
        return
    cursor.execute("""
        SELECT subject, marks, grade, exam_date
        FROM results WHERE student_id=%s ORDER BY subject
    """, (student[0],))
    rows = cursor.fetchall()
    if not rows:
        print("No results found.")
        return
    print(f"\n===== Result Card: {student[1]} (Sem {student[2]}) =====")
    print(f"{'Subject':<30} {'Marks':<10} {'Grade'}")
    print("-" * 50)
    total = 0
    for r in rows:
        print(f"{r[0]:<30} {r[1]:<10} {r[2]}")
        total += r[1]
    print("-" * 50)
    print(f"Average Marks: {total/len(rows):.2f}")
    failed = [r for r in rows if r[2] == "F"]
    print(f"Result: {'FAIL' if failed else 'PASS'}")

def update_result():
    roll = input("Roll Number: ").strip()
    cursor.execute("SELECT student_id FROM students WHERE roll_number=%s", (roll,))
    student = cursor.fetchone()
    if not student:
        print("Student not found.")
        return
    subject = input("Subject Name: ").strip()
    marks = float(input("New Marks: ").strip())
    grade = calculate_grade(marks)
    try:
        cursor.execute("""
            UPDATE results SET marks=%s, grade=%s, exam_date=CURRENT_DATE
            WHERE student_id=%s AND subject=%s
        """, (marks, grade, student[0], subject))
        conn.commit()
        print(f"Updated! New Grade: {grade}")
    except Exception as e:
        conn.rollback()
        print(f"Error: {e}")

def report_menu():
    print("\n-- Reports --")
    print("1. Class Topper")
    print("2. Failed Students")
    print("3. Subject Average")
    choice = input("Choice: ").strip()
    if choice == "1": class_topper()
    elif choice == "2": failed_students()
    elif choice == "3": subject_average()

def class_topper():
    cursor.execute("""
        SELECT s.roll_number, s.name, ROUND(AVG(r.marks),2) as avg
        FROM students s JOIN results r ON s.student_id = r.student_id
        GROUP BY s.student_id, s.roll_number, s.name
        ORDER BY avg DESC LIMIT 5
    """)
    rows = cursor.fetchall()
    if not rows:
        print("No results found.")
        return
    print(f"\n{'Rank':<6} {'Roll':<12} {'Name':<25} {'Average'}")
    print("-" * 55)
    for i, r in enumerate(rows, 1):
        print(f"{i:<6} {r[0]:<12} {r[1]:<25} {r[2]}")

def failed_students():
    cursor.execute("""
        SELECT DISTINCT s.roll_number, s.name, r.subject
        FROM students s JOIN results r ON s.student_id = r.student_id
        WHERE r.grade = 'F'
        ORDER BY s.roll_number
    """)
    rows = cursor.fetchall()
    if not rows:
        print("No failed students!")
        return
    print(f"\n{'Roll':<12} {'Name':<25} {'Subject'}")
    print("-" * 55)
    for r in rows:
        print(f"{r[0]:<12} {r[1]:<25} {r[2]}")

def subject_average():
    subject = input("Enter Subject Name: ").strip()
    cursor.execute("""
        SELECT COUNT(*), ROUND(AVG(marks),2), MAX(marks), MIN(marks),
               SUM(CASE WHEN grade='F' THEN 1 ELSE 0 END)
        FROM results WHERE subject ILIKE %s
    """, (f"%{subject}%",))
    row = cursor.fetchone()
    if not row or not row[0]:
        print("No data found.")
        return
    print(f"\nSubject: {subject}")
    print(f"Total Students : {row[0]}")
    print(f"Average Marks  : {row[1]}")
    print(f"Highest        : {row[2]}")
    print(f"Lowest         : {row[3]}")
    print(f"Failed         : {row[4]}")

main_menu()
