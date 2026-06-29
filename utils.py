from datetime import datetime

VALID_COURSES = ["JEE", "NEET", "FOUNDATION", "AI", "PYTHON"]
VALID_STATUSES = ["new lead", "follow up", "follow-up", "fee pending", "admission confirmed"]

def menu():
    print("\n================================================")
    print("          🎓 CoachFlow AI CRM Pro")
    print("================================================")
    print("       Student Management System")
    print("================================================")
    print("1. ➕ Add Student")
    print("2. 📋 View Students")
    print("3. 🔍 Search Student")
    print("4. ✏ Update Student")
    print("5. 💰 Fee Reminders")
    print("6. 🗑 Delete Student")
    print("7. 📊 Dashboard")
    print("8. 📚 Search by Course")
    print("9. 📌 Search by Status")
    print("10. 🚪 Exit")
    print("----------------------------------------")

def generate_student_id(current_students):
    """Generates sequential STU### formats cleanly."""
    if not current_students:
        return "STU001"
    
    ids = []
    for sid in current_students.keys():
        if sid.startswith("STU") and sid[3:].isdigit():
            ids.append(int(sid[3:]))
            
    next_num = max(ids) + 1 if ids else 1
    return f"STU{next_num:03d}"

def today_date():
    """Returns date format ensuring full 4-digit year rendering."""
    return datetime.today().strftime('%d-%m-%Y')

def validate_course(course):
    return course.strip().upper() in VALID_COURSES

def validate_status(status):
    return status.strip().lower() in VALID_STATUSES