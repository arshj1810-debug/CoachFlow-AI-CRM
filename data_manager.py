import sqlite3
import os
from student import Student
import utils

DB_FILE = "coachflow.db"

def get_connection():
    """Establishes and returns a connection to the SQLite database."""
    return sqlite3.connect(DB_FILE)

def load_data():
    """Creates the database table, auto-migrates old schema columns if they exist, and runs JSON migration."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # --- SCHEMA MIGRATION PATCH ---
    # Check if the table exists and inspect its columns
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='students'")
    if cursor.fetchone():
        cursor.execute("PRAGMA table_info(students)")
        columns = [col[1] for col in cursor.fetchall()]
        
        # If the table uses the old 'student_id' column, we safely migrate it to 'id'
        if "student_id" in columns and "id" not in columns:
            print("\n🔄 Legacy database schema detected ('student_id'). Migrating column to 'id'...")
            try:
                # SQLite 3.25.0+ supports renaming columns directly
                cursor.execute("ALTER TABLE students RENAME COLUMN student_id TO id")
                conn.commit()
                print("✅ Database schema updated successfully.")
            except sqlite3.OperationalError:
                # Fallback for older SQLite versions: Recreate table safely
                print("⚠️ Direct rename failed. Rebuilding table structure safely...")
                cursor.execute("SELECT * FROM students")
                old_rows = cursor.fetchall()
                
                cursor.execute("DROP TABLE students")
                cursor.execute("""
                CREATE TABLE students (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    course TEXT NOT NULL,
                    status TEXT NOT NULL,
                    fee_due INTEGER NOT NULL,
                    admission_date TEXT NOT NULL
                )
                """)
                
                for row in old_rows:
                    cursor.execute("""
                    INSERT INTO students (id, name, course, status, fee_due, admission_date)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """, row)
                conn.commit()
                print("✅ Database table rebuilt and structured successfully.")

    # Standard safe table initialization
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        course TEXT NOT NULL,
        status TEXT NOT NULL,
        fee_due INTEGER NOT NULL,
        admission_date TEXT NOT NULL
    )
    """)
    conn.commit()
    
    # Legacy JSON Migration Guard
    if os.path.exists("students.json"):
        cursor.execute("SELECT COUNT(*) FROM students")
        if cursor.fetchone()[0] == 0:
            print("\n📦 Legacy JSON database found. Migrating records to SQLite...")
            import json
            try:
                with open("students.json", "r") as f:
                    raw_data = json.load(f)
                    for old_id, data in raw_data.items():
                        new_id = "STU" + old_id[2:] if old_id.startswith("ID") else old_id
                        
                        raw_date = data.get("admission_date", utils.today_date())
                        parts = raw_date.split("-")
                        if len(parts) == 3 and len(parts[2]) == 2:
                            parts[2] = "20" + parts[2]
                            raw_date = "-".join(parts)
                            
                        fee = int(data.get("fee_due", data.get("fee_pending", 0)))
                        status = Student.normalize_status(data["status"])
                        course = data["course"].strip().upper()
                        
                        cursor.execute("""
                        INSERT OR IGNORE INTO students (id, name, course, status, fee_due, admission_date)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """, (new_id, data["name"], course, status, fee, raw_date))
                conn.commit()
                print("✅ Migration complete! coachflow.db is now active.")
            except Exception as e:
                print(f"⚠️ Migration interrupted: {e}")
                
    conn.close()

def add_student():
    print("\n--- Add New Student ---")
    name = input("Enter Name: ").strip()
    if not name:
        print("❌ Name cannot be blank.")
        return

    course = input(f"Enter Course {utils.VALID_COURSES}: ").strip()
    if not utils.validate_course(course):
        print("❌ Invalid Course. Selection rejected.")
        return

    status = input("Enter Status (New Lead, Follow-up, Fee Pending, Admission Confirmed): ").strip()
    if not utils.validate_status(status):
        print("❌ Invalid Status. Selection rejected.")
        return

    try:
        fee_due = int(float(input("Enter Fee Due (₹): ") or 0))
    except ValueError:
        print("❌ Invalid numerical amount. Setting to 0.")
        fee_due = 0

    conn = get_connection()
    cursor = conn.cursor()
    
    # Optimized Pure-SQL ID Generation Engine
    cursor.execute("SELECT id FROM students WHERE id LIKE 'STU%'")
    existing_ids = [row[0] for row in cursor.fetchall()]
    
    max_num = 0
    for sid in existing_ids:
        suffix = sid[3:]
        if suffix.isdigit():
            max_num = max(max_num, int(suffix))
            
    new_id = f"STU{max_num + 1:03d}"
    date_str = utils.today_date()

    normalized_status = Student.normalize_status(status)
    normalized_course = course.strip().upper()

    cursor.execute("""
    INSERT INTO students (id, name, course, status, fee_due, admission_date)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (new_id, name, normalized_course, normalized_status, fee_due, date_str))
    
    conn.commit()
    conn.close()
    print(f"\n✅ Student added successfully to database! ID: {new_id} | Date: {date_str}")

def view_students():
    print("\n--- Student Directory ---")
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM students")
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        print("📭 No student records found in database.")
        return
        
    for row in rows:
        student = Student(row[0], row[1], row[2], row[3], row[4], row[5])
        student.display()

def search_student():
    print("\n--- Search Records (Convenience Lookup) ---")
    query = input("Enter Student ID or Name: ").strip()
    
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
    SELECT * FROM students 
    WHERE LOWER(id) = LOWER(?) OR LOWER(name) LIKE LOWER(?)
    """, (query, f"%{query}%"))
    
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        print("❌ No matching student record found.")
        return
        
    for row in rows:
        student = Student(row[0], row[1], row[2], row[3], row[4], row[5])
        student.display()

def update_student():
    print("\n--- Update Student Record (By Name Lookup) ---")
    search_name = input("Enter the Name of the student to update: ").strip()
    
    if not search_name:
        print("❌ Name cannot be blank.")
        return

    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM students WHERE LOWER(name) = LOWER(?)", (search_name,))
    rows = cursor.fetchall()
    
    if not rows:
        print("❌ Error: No student found with that name.")
        conn.close()
        return

    target_row = None

    if len(rows) == 1:
        target_row = rows[0]
        print(f"\n✅ Found record for {target_row[1]} ({target_row[0]})")
    else:
        print(f"\n⚠️ Multiple students found with the name '{rows[0][1]}':")
        for row in rows:
            print(f"  🔹 ID: {row[0]} | Course: {row[2]} | Status: {row[3]}")
        
        print("------------------------------------------------")
        chosen_id = input("Please type the exact Student ID you want to update: ").strip().upper()
        
        cursor.execute("SELECT * FROM students WHERE id = ? AND LOWER(name) = LOWER(?)", (chosen_id, search_name))
        target_row = cursor.fetchone()
        
        if not target_row:
            print("❌ Invalid ID selection. Update cancelled.")
            conn.close()
            return

    sid, current_name, current_course, current_status, current_fee, admission_date = target_row
    print(f"\nModifying record for {current_name} ({sid}):")
    
    name = input(f"New Name [{current_name}]: ").strip() or current_name
    
    course_input = input(f"New Course [{current_course}]: ").strip()
    if course_input and not utils.validate_course(course_input):
        print("❌ Invalid Course. Leaving unchanged.")
        course_input = current_course
    else:
        course_input = course_input.upper() if course_input else current_course

    status_input = input(f"New Status [{current_status}]: ").strip()
    if status_input and not utils.validate_status(status_input):
        print("❌ Invalid Status. Leaving unchanged.")
        status_input = current_status
    else:
        status_input = Student.normalize_status(status_input) if status_input else current_status

    try:
        fee_input = input(f"New Fee Due [₹{current_fee}]: ").strip()
        fee_due = int(float(fee_input)) if fee_input else current_fee
    except ValueError:
        print("❌ Invalid numerical amount. Leaving unchanged.")
        fee_due = current_fee

    cursor.execute("""
    UPDATE students 
    SET name = ?, course = ?, status = ?, fee_due = ? 
    WHERE id = ?
    """, (name, course_input, status_input, fee_due, sid))
    
    conn.commit()
    conn.close()
    print(f"✅ Student record for {name} updated successfully in database!")

def fee_reminders():
    print("\n--- 💰 Fee Reminders ---")
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT name, id, fee_due FROM students WHERE status = 'Fee Pending' AND fee_due > 0")
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        print("✅ Awesome! No active accounts match target criteria.")
        return
        
    for row in rows:
        print(f"⚠️ Reminder: {row[0]} ({row[1]}) has an outstanding balance of ₹{row[2]:,}")

def delete_student():
    print("\n--- Delete Student (Strict ID Match) ---")
    sid = input("Enter Unique Student ID to drop (e.g., STU001): ").strip().upper()
    
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT name FROM students WHERE id = ?", (sid,))
    row = cursor.fetchone()
    
    if row:
        confirm = input(f"Are you sure you want to permanently delete {row[0]}? (y/n): ").lower()
        if confirm == 'y':
            cursor.execute("DELETE FROM students WHERE id = ?", (sid,))
            conn.commit()
            print("🗑️ Record purged successfully from database.")
    else:
        print("❌ Error: Student ID matching that entry does not exist.")
        
    conn.close()

def dashboard():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM students WHERE status = 'New Lead'")
    new_leads = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM students WHERE status = 'Follow-up'")
    follow_ups = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM students WHERE status = 'Fee Pending'")
    fee_pending_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM students WHERE status = 'Admission Confirmed'")
    admissions = cursor.fetchone()[0]
    
    cursor.execute("SELECT TOTAL(fee_due) FROM students")
    outstanding_fees = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM students WHERE fee_due > 0")
    debtor_count = cursor.fetchone()[0]
    
    conn.close()

    avg_fee_due = (outstanding_fees / debtor_count) if debtor_count > 0 else 0
    admission_rate = (admissions / total_students * 100) if total_students > 0 else 0

    print("\n============== DASHBOARD ==============")
    print(f"👨‍🎓 Total Students        : {total_students}")
    print(f"🆕 New Leads             : {new_leads}")
    print(f"📞 Follow-ups            : {follow_ups}")
    print(f"💰 Fee Pending           : {fee_pending_count}")
    print(f"✅ Admissions            : {admissions}")
    print("---------------------------------------")
    print(f"💵 Outstanding Fees      : ₹{int(outstanding_fees):,}")
    print(f"📊 Average Fee Due       : ₹{int(avg_fee_due):,}")
    print(f"📈 Admissions Rate       : {admission_rate:.0f}%")
    print("=======================================")

def search_by_course():
    print("\n--- Filter By Course ---")
    course_query = input("Enter course name: ").strip().upper()
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE course = ?", (course_query,))
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        print(f"ℹ️ No students are currently enrolled in '{course_query}'.")
        return
        
    for row in rows:
        student = Student(row[0], row[1], row[2], row[3], row[4], row[5])
        student.display()

def search_by_status():
    print("\n--- Filter By Status ---")
    status_query = input("Enter Status: ").strip()
    normalized_query = Student.normalize_status(status_query)
    
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE status = ?", (normalized_query,))
    rows = cursor.fetchall()
    conn.close()
    
    if not rows:
        print(f"ℹ️ No students found matching status state: '{normalized_query}'")
        return
        
    for row in rows:
        student = Student(row[0], row[1], row[2], row[3], row[4], row[5])
        student.display()

def save_data():
    pass