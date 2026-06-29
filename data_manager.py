import json
import os
from student import Student
import utils

DATA_FILE = "students.json"
students = {}

def save_data():
    try:
        serialized_data = {sid: obj.to_dict() for sid, obj in students.items()}
        with open(DATA_FILE, 'w') as f:
            json.dump(serialized_data, f, indent=4)
        print("\n💾 Data automatically saved to database.")
    except IOError as e:
        print(f"\n❌ Error auto-saving data: {e}")

def load_data():
    global students
    if not os.path.exists(DATA_FILE):
        print("\n📂 No database found. Creating a new database...")
        students = {}
        return

    try:
        with open(DATA_FILE, 'r') as f:
            raw_data = json.load(f)
            
            migrated_data = {}
            for old_id, data in raw_data.items():
                # 1. ID Migration (ID001 -> STU001)
                new_id = old_id
                if old_id.startswith("ID"):
                    new_id = "STU" + old_id[2:]
                
                # 2. Year Format Migration (29-06-06 -> 29-06-2026)
                raw_date = data.get("admission_date", utils.today_date())
                parts = raw_date.split("-")
                if len(parts) == 3 and len(parts[2]) == 2:
                    parts[2] = "20" + parts[2]  # Transforms '06' to '2006' (or '26' to '2026')
                    raw_date = "-".join(parts)

                migrated_data[new_id] = Student(
                    id=new_id,
                    name=data["name"],
                    course=data["course"],
                    status=data["status"],
                    fee_due=int(data.get("fee_due", data.get("fee_pending", 0))),
                    admission_date=raw_date
                )
            students = migrated_data
            
    except (json.JSONDecodeError, KeyError):
        print("\n⚠️ Database file corrupted. Initializing empty dataset.")
        students = {}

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

    new_id = utils.generate_student_id(students)
    date_str = utils.today_date()

    new_student = Student(new_id, name, course, status, fee_due, date_str)
    students[new_id] = new_student
    print(f"\n✅ Student added successfully! ID: {new_id} | Date: {date_str}")
    save_data()

def view_students():
    print("\n--- Student Directory ---")
    if not students:
        print("📭 No student records found.")
        return
    for student in students.values():
        student.display()

def search_student():
    print("\n--- Search Records (Convenience Lookup) ---")
    query = input("Enter Student ID or Name: ").strip().lower()
    found = False
    for student in students.values():
        if query == student.id.lower() or query in student.name.lower():
            student.display()
            found = True
    if not found:
        print("❌ No matching student record found.")

def update_student():
    print("\n--- Update Student Record (By Name Lookup) ---")
    search_name = input("Enter the Name of the student to update: ").strip().lower()
    
    if not search_name:
        print("❌ Name cannot be blank.")
        return

    # Find all matching students by name
    matches = [s for s in students.values() if s.name.lower() == search_name]

    if not matches:
        print("❌ Error: No student found with that name.")
        return

    target_student = None

    # Scenario A: Single unique name found
    if len(matches) == 1:
        target_student = matches[0]
        print(f"\n✅ Found record for {target_student.name} ({target_student.id})")
        
    # Scenario B: Multiple students share the same name
    else:
        print(f"\n⚠️ Multiple students found with the name '{matches[0].name}':")
        for match in matches:
            print(f"  🔹 ID: {match.id} | Course: {match.course} | Status: {match.status}")
        
        print("------------------------------------------------")
        chosen_id = input("Please type the exact Student ID you want to update: ").strip().upper()
        
        if chosen_id in students and students[chosen_id].name.lower() == search_name:
            target_student = students[chosen_id]
        else:
            print("❌ Invalid ID selection. Update cancelled.")
            return

    # Update logic using chosen student reference object
    sid = target_student.id
    print(f"\nModifying record for {target_student.name} ({sid}):")
    
    name = input(f"New Name [{target_student.name}]: ").strip() or target_student.name
    
    course_input = input(f"New Course [{target_student.course}]: ").strip()
    if course_input and not utils.validate_course(course_input):
        print("❌ Invalid Course. Leaving unchanged.")
        course_input = target_student.course
    else:
        course_input = course_input or target_student.course

    status_input = input(f"New Status [{target_student.status}]: ").strip()
    if status_input and not utils.validate_status(status_input):
        print("❌ Invalid Status. Leaving unchanged.")
        status_input = target_student.status
    else:
        status_input = status_input or target_student.status

    try:
        fee_input = input(f"New Fee Due [₹{target_student.fee_due}]: ").strip()
        fee_due = int(float(fee_input)) if fee_input else target_student.fee_due
    except ValueError:
        print("❌ Invalid numerical amount. Leaving unchanged.")
        fee_due = target_student.fee_due

    students[sid] = Student(sid, name, course_input, status_input, fee_due, target_student.admission_date)
    print(f"✅ Student record for {name} updated successfully!")
    save_data()

def fee_reminders():
    print("\n--- 💰 Fee Reminders ---")
    found = False
    for student in students.values():
        if student.status == "Fee Pending" and student.fee_due > 0:
            print(f"⚠️ Reminder: {student.name} ({student.id}) has an outstanding balance of ₹{student.fee_due:,}")
            found = True
    if not found:
        print("✅ Awesome! No active accounts match target criteria.")

def delete_student():
    print("\n--- Delete Student (Strict ID Match) ---")
    sid = input("Enter Unique Student ID to drop (e.g., STU001): ").strip().upper()
    if sid in students:
        confirm = input(f"Are you sure you want to permanently delete {students[sid].name}? (y/n): ").lower()
        if confirm == 'y':
            del students[sid]
            print("🗑️ Record purged successfully.")
            save_data()
    else:
        print("❌ Error: Student ID matching that entry does not exist.")

def dashboard():
    total_students = len(students)
    new_leads = sum(1 for s in students.values() if s.status == "New Lead")
    follow_ups = sum(1 for s in students.values() if s.status == "Follow-up")
    fee_pending_count = sum(1 for s in students.values() if s.status == "Fee Pending")
    admissions = sum(1 for s in students.values() if s.status == "Admission Confirmed")
    outstanding_fees = sum(s.fee_due for s in students.values())

    # FIX: Count how many unique students actually have a balance greater than 0
    debtor_count = sum(1 for s in students.values() if s.fee_due > 0)

    # FIX: Divide by the actual debtor count to get the true business average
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
    found = False
    for student in students.values():
        if course_query == student.course:
            student.display()
            found = True
    if not found:
        print(f"ℹ️ No students are currently enrolled in '{course_query}'.")

def search_by_status():
    print("\n--- Filter By Status ---")
    status_query = input("Enter Status: ").strip()
    normalized_query = Student.normalize_status(status_query)
    found = False
    for student in students.values():
        if student.status == normalized_query:
            student.display()
            found = True
    if not found:
        print(f"ℹ️ No students found matching status state: '{normalized_query}'")