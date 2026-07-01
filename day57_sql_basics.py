import sqlite3

# Connect to database
conn = sqlite3.connect("coachflow.db")
cursor = conn.cursor()

# List of students
students = [
    ("STU001", "Rahul", "JEE", "New Lead", 20000, "01-07-2026"),
    ("STU002", "Priya", "NEET", "Follow-up", 30000, "01-07-2026"),
    ("STU003", "Aman", "FOUNDATION", "Fee Pending", 7000, "01-07-2026"),
    ("STU004", "Neha", "AI", "Admission Confirmed", 50000, "01-07-2026"),
    ("STU005", "Karan", "PYTHON", "New Lead", 15000, "01-07-2026")
]

try:
    # Insert all students
    cursor.executemany("""
    INSERT INTO Students
    (Student_ID, Name, Course, Status, Fee_Due, Admission_Date)
    VALUES (?, ?, ?, ?, ?, ?)
    """, students)

    conn.commit()
    print("✅ 5 students inserted successfully!")

except sqlite3.IntegrityError:
    print("⚠️ Some student IDs already exist. Data was not inserted.")

# Display all students
print("\n===== All Students =====")
cursor.execute("SELECT * FROM Students")
records = cursor.fetchall()

for record in records:
    print(record)

# Display only Name and Course
print("\n===== Name and Course =====")
cursor.execute("SELECT Name, Course FROM Students")
records = cursor.fetchall()

for record in records:
    print(record)

# Close database
conn.close()