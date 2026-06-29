from data_manager import (
    load_data, save_data, add_student, view_students, search_student,
    update_student, fee_reminders, delete_student, dashboard,
    search_by_course, search_by_status
)
from utils import menu

def main():
    print("=" * 48)
    print("      🎓 CoachFlow AI CRM Pro")
    print("=" * 48)

    load_data()

    while True:
        menu()
        choice = input("Choose an option (1-10): ").strip()

        if choice == "1":
            add_student()
        elif choice == "2":
            view_students()
        elif choice == "3":
            search_student()
        elif choice == "4":
            update_student()
        elif choice == "5":
            fee_reminders()
        elif choice == "6":
            delete_student()
        elif choice == "7":
            dashboard()
        elif choice == "8":
            search_by_course()
        elif choice == "9":
            search_by_status()
        elif choice == "10":
            save_data()
            print("\n👋 Thank you for using CoachFlow AI CRM Pro!")
            break
        else:
            print("❌ Invalid option. Please enter a number from 1 to 10.")

if __name__ == "__main__":
    main()