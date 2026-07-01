import sqlite3

# Connect to the database
conn = sqlite3.connect("coachflow.db")
cursor = conn.cursor()

# -------------------------------
# UPDATE Rahul's Status
# -------------------------------
cursor.execute("""
UPDATE Students
SET Status = ?
WHERE Name = ?
""", ("Admission Confirmed", "Rahul"))

conn.commit()
print("✅ Rahul's status updated successfully!")


# -------------------------------
# UPDATE Aman's Fee
# -------------------------------
cursor.execute("""
UPDATE Students
SET Fee_Due = ?
WHERE Name = ?
""", (12000, "Aman"))

conn.commit()
print("✅ Aman's fee updated successfully!")


# -------------------------------
# DELETE Karan
# -------------------------------
cursor.execute("""
DELETE FROM Students
WHERE Name = ?
""", ("Karan",))

conn.commit()
print("✅ Karan deleted successfully!")


# -------------------------------
# Display Updated Students
# -------------------------------
cursor.execute("SELECT * FROM Students")

students = cursor.fetchall()

print("\n===== Updated Students =====")

for student in students:
    print(student)


# -------------------------------
# Find Rahul
# -------------------------------
cursor.execute("""
SELECT * FROM Students
WHERE Name = ?
""", ("Rahul",))

print("\n===== Rahul =====")
print(cursor.fetchall())


# -------------------------------
# Find All JEE Students
# -------------------------------
cursor.execute("""
SELECT * FROM Students
WHERE Course = ?
""", ("JEE",))

print("\n===== JEE Students =====")

students = cursor.fetchall()

for student in students:
    print(student)


# -------------------------------
# Find Fee Pending Students
# -------------------------------
cursor.execute("""
SELECT * FROM Students
WHERE Status = ?
""", ("Fee Pending",))

students = cursor.fetchall()

print("\n===== Fee Pending Students =====")

for student in students:
    print("-" * 35)
    print(f"ID            : {student[0]}")
    print(f"Name          : {student[1]}")
    print(f"Course        : {student[2]}")
    print(f"Status        : {student[3]}")
    print(f"Fee Due       : ₹{student[4]:,}")
    print(f"Admission Date: {student[5]}")