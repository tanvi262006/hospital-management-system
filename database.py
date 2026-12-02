import psycopg2

def get_connection():
    try:
        conn = psycopg2.connect(
            host="localhost",
            database="hospital_db",
            user="postgres",
            password="Tanvi2005",  # <-- Replace with your actual PostgreSQL password
            port="5432"
        )
        return conn
    except psycopg2.Error as e:
        print("Database Connection Error:", e)
        return None

def create_tables():
    conn = get_connection()
    if conn is None:
        return

    cur = None
    try:
        cur = conn.cursor()

        # 1. Patient Table (Stores basic info + medical records/diagnosis)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS patient (
                patient_id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                age INT,
                gender VARCHAR(15),
                phone VARCHAR(20),
                medical_history TEXT
            )
        """)

        # 2. Doctor Table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS doctor (
                doctor_id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                specialization VARCHAR(100),
                phone VARCHAR(20)
            )
        """)

        # 3. Appointment Table (Links patient_id and doctor_id)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS appointment (
                appointment_id SERIAL PRIMARY KEY,
                patient_id INT REFERENCES patient(patient_id) ON DELETE CASCADE,
                doctor_id INT REFERENCES doctor(doctor_id) ON DELETE CASCADE,
                appointment_date VARCHAR(20),
                diagnosis TEXT
            )
        """)

        # 4. Billing Table (Links to patient_id)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS billing (
                bill_id SERIAL PRIMARY KEY,
                patient_id INT REFERENCES patient(patient_id) ON DELETE CASCADE,
                amount NUMERIC(10,2),
                payment_status VARCHAR(20)
            )
        """)

        conn.commit()
        print("Hospital database tables are ready.")

    except psycopg2.Error as e:
        conn.rollback()
        print("Table Creation Error:", e)

    finally:
        if cur is not None:
            cur.close()
        conn.close()