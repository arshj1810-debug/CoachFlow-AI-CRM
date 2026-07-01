import sqlite3

# Connect to database (creates it if it doesn't exist)
conn = sqlite3.connect("coachflow.db")

# Create a cursor
cursor = conn.cursor()

# Create Students table
cursor.execute("""
CREATE TABLE IF NOT EXISTS Students (
    student_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    course TEXT NOT NULL,
    status TEXT NOT NULL,
    fee_due INTEGER,
    admission_date TEXT
)
""")

# Save changes
conn.commit()

# Close connection
conn.close()

print("✅ Database created successfully!")
print("✅ Students table created successfully!")