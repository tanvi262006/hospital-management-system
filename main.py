from database import create_tables
from hospital import (
    register_patient,
    register_doctor,
    book_appointment,
    view_medical_records,
    manage_billing,
    doctor_appointment_report
)

def main():
    create_tables()

    while True:
        print("\n================================")
        print("   HOSPITAL MANAGEMENT SYSTEM")
        print("================================")
        print("1. Patient Registration")
        print("2. Doctor Registration")
        print("3. Book Appointment")
        print("4. Patient Medical Records")
        print("5. Billing Management")
        print("6. Doctor-Wise Appointment Report")
        print("7. Exit")

        choice = input("Enter Your Choice (1-7): ").strip()

        if choice == "1":
            register_patient()
        elif choice == "2":
            register_doctor()
        elif choice == "3":
            book_appointment()
        elif choice == "4":
            view_medical_records()
        elif choice == "5":
            manage_billing()
        elif choice == "6":
            doctor_appointment_report()
        elif choice == "7":
            print("Thank You for Using the Hospital Management System!")
            break
        else:
            print("Invalid Choice! Please select 1 to 7.")

if __name__ == "__main__":
    main()