from database import get_connection

# 1. PATIENT REGISTRATION
def register_patient():
    print("\n--- Patient Registration ---")
    name = input("Enter Patient Name: ").strip()
    if not name:
        print("Patient name is required.")
        return

    try:
        age = int(input("Enter Age: "))
    except ValueError:
        print("Please enter a valid age.")
        return

    gender = input("Enter Gender (M/F/Other): ").strip()
    phone = input("Enter Phone Number: ").strip()
    medical_history = input("Enter Initial Medical History / Notes: ").strip()

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO patient (name, age, gender, phone, medical_history)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING patient_id
        """, (name, age, gender, phone, medical_history))

        patient_id = cur.fetchone()[0]
        conn.commit()
        print(f"Patient Registered Successfully! Patient ID: {patient_id}")

    except Exception as e:
        conn.rollback()
        print("Error Registering Patient:", e)
    finally:
        if cur is not None:
            cur.close()
        conn.close()


# 2. DOCTOR REGISTRATION
def register_doctor():
    print("\n--- Doctor Registration ---")
    name = input("Enter Doctor Name: ").strip()
    if not name:
        print("Doctor name is required.")
        return

    specialization = input("Enter Specialization (e.g., Cardiology, General): ").strip()
    phone = input("Enter Phone Number: ").strip()

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO doctor (name, specialization, phone)
            VALUES (%s, %s, %s)
            RETURNING doctor_id
        """, (name, specialization, phone))

        doctor_id = cur.fetchone()[0]
        conn.commit()
        print(f"Doctor Registered Successfully! Doctor ID: {doctor_id}")

    except Exception as e:
        conn.rollback()
        print("Error Registering Doctor:", e)
    finally:
        if cur is not None:
            cur.close()
        conn.close()


# 3. APPOINTMENT BOOKING
def book_appointment():
    print("\n--- Book Appointment ---")
    try:
        patient_id = int(input("Enter Patient ID: "))
        doctor_id = int(input("Enter Doctor ID: "))
    except ValueError:
        print("IDs must be valid numbers.")
        return

    appointment_date = input("Enter Appointment Date (YYYY-MM-DD): ").strip()
    diagnosis = input("Enter Reason / Initial Diagnosis: ").strip()

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO appointment (patient_id, doctor_id, appointment_date, diagnosis)
            VALUES (%s, %s, %s, %s)
            RETURNING appointment_id
        """, (patient_id, doctor_id, appointment_date, diagnosis))

        app_id = cur.fetchone()[0]
        conn.commit()
        print(f"Appointment Booked Successfully! Appointment ID: {app_id}")

    except Exception as e:
        conn.rollback()
        print("Error Booking Appointment (Check if Patient/Doctor ID exists):", e)
    finally:
        if cur is not None:
            cur.close()
        conn.close()


# 4. PATIENT MEDICAL RECORDS (View & Update)
def view_medical_records():
    print("\n--- Patient Medical Records ---")
    try:
        patient_id = int(input("Enter Patient ID: "))
    except ValueError:
        print("Please enter a valid Patient ID.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        # Fetch patient details
        cur.execute("SELECT name, age, gender, medical_history FROM patient WHERE patient_id = %s", (patient_id,))
        patient = cur.fetchone()

        if not patient:
            print("Patient Not Found!")
            return

        print(f"\nName: {patient[0]} | Age: {patient[1]} | Gender: {patient[2]}")
        print(f"Medical History: {patient[3]}")

        # Fetch past appointments & diagnoses
        cur.execute("""
            SELECT a.appointment_date, d.name, a.diagnosis
            FROM appointment a
            JOIN doctor d ON a.doctor_id = d.doctor_id
            WHERE a.patient_id = %s
        """, (patient_id,))
        records = cur.fetchall()

        print("\nVisit History:")
        if not records:
            print("No appointment history found.")
        else:
            for rec in records:
                print(f"- Date: {rec[0]} | Doctor: Dr. {rec[1]} | Diagnosis: {rec[2]}")

        # Option to update medical history
        choice = input("\nDo you want to add new notes to Medical History? (y/n): ").strip().lower()
        if choice == 'y':
            new_note = input("Enter new medical note: ").strip()
            updated_history = f"{patient[3]}; {new_note}" if patient[3] else new_note
            cur.execute("UPDATE patient SET medical_history = %s WHERE patient_id = %s", (updated_history, patient_id))
            conn.commit()
            print("Medical history updated!")

    except Exception as e:
        conn.rollback()
        print("Error Fetching Medical Records:", e)
    finally:
        if cur is not None:
            cur.close()
        conn.close()


# 5. BILLING MANAGEMENT
def manage_billing():
    print("\n--- Billing Management ---")
    print("1. Generate New Bill")
    print("2. View All Bills")
    sub_choice = input("Select Option (1 or 2): ").strip()

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        if sub_choice == "1":
            patient_id = int(input("Enter Patient ID: "))
            amount = float(input("Enter Bill Amount: "))
            status = input("Enter Payment Status (Paid/Pending): ").strip()

            cur.execute("""
                INSERT INTO billing (patient_id, amount, payment_status)
                VALUES (%s, %s, %s)
                RETURNING bill_id
            """, (patient_id, amount, status))
            bill_id = cur.fetchone()[0]
            conn.commit()
            print(f"Bill Generated! Bill ID: {bill_id}")

        elif sub_choice == "2":
            cur.execute("""
                SELECT b.bill_id, p.name, b.amount, b.payment_status
                FROM billing b
                JOIN patient p ON b.patient_id = p.patient_id
                ORDER BY b.bill_id
            """)
            bills = cur.fetchall()
            if not bills:
                print("No billing records found.")
            else:
                for b in bills:
                    print(f"Bill ID: {b[0]} | Patient: {b[1]} | Amount: {b[2]} | Status: {b[3]}")
        else:
            print("Invalid option.")

    except Exception as e:
        conn.rollback()
        print("Billing Error:", e)
    finally:
        if cur is not None:
            cur.close()
        conn.close()


# 6. DOCTOR-WISE APPOINTMENT REPORTS
def doctor_appointment_report():
    print("\n--- Doctor-Wise Appointment Report ---")
    try:
        doctor_id = int(input("Enter Doctor ID: "))
    except ValueError:
        print("Please enter a valid Doctor ID.")
        return

    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()
        cur.execute("SELECT name, specialization FROM doctor WHERE doctor_id = %s", (doctor_id,))
        doc = cur.fetchone()

        if not doc:
            print("Doctor Not Found!")
            return

        print(f"\nReport for Dr. {doc[0]} ({doc[1]})")
        print("----------------------------------------")

        cur.execute("""
            SELECT a.appointment_id, p.name, a.appointment_date, a.diagnosis
            FROM appointment a
            JOIN patient p ON a.patient_id = p.patient_id
            WHERE a.doctor_id = %s
            ORDER BY a.appointment_date
        """, (doctor_id,))

        appointments = cur.fetchall()
        if not appointments:
            print("No appointments scheduled for this doctor.")
        else:
            for app in appointments:
                print(f"App ID: {app[0]} | Patient: {app[1]} | Date: {app[2]} | Diagnosis: {app[3]}")
            print(f"\nTotal Appointments: {len(appointments)}")

    except Exception as e:
        print("Error Generating Report:", e)
    finally:
        if cur is not None:
            cur.close()
        conn.close()