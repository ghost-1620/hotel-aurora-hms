import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "DBMS_023",  # ← change this
    "database": "hotel_db"
}

def get_connection():
    """Return a live MySQL connection or raise an Error."""
    conn = mysql.connector.connect(**DB_CONFIG)
    return conn

def initialize_database():
    """Create schema, tables, and triggers if they don't exist."""
    conn = mysql.connector.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"]
    )
    cursor = conn.cursor()

    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
    cursor.execute(f"USE {DB_CONFIG['database']}")

    # ── Tables ──────────────────────────────────────────────────────────────

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            dept_id   INT AUTO_INCREMENT PRIMARY KEY,
            dept_name VARCHAR(100) NOT NULL UNIQUE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS staff (
            staff_id   INT AUTO_INCREMENT PRIMARY KEY,
            name       VARCHAR(100) NOT NULL,
            role       VARCHAR(100) NOT NULL,
            dept_id    INT NOT NULL,
            shift_status ENUM('On Time', 'Late', 'On Leave') DEFAULT 'On Time',
            FOREIGN KEY (dept_id) REFERENCES departments(dept_id) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            room_id    INT AUTO_INCREMENT PRIMARY KEY,
            room_number VARCHAR(10) NOT NULL UNIQUE,
            room_type  ENUM('Single', 'Double', 'Suite') NOT NULL,
            price_per_night DECIMAL(8,2) NOT NULL,
            status     ENUM('Available', 'Occupied') DEFAULT 'Available'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS guests (
            guest_id   INT AUTO_INCREMENT PRIMARY KEY,
            name       VARCHAR(100) NOT NULL,
            email      VARCHAR(150) NOT NULL UNIQUE,
            phone      VARCHAR(20),
            password   VARCHAR(255) NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            booking_id   INT AUTO_INCREMENT PRIMARY KEY,
            guest_id     INT NOT NULL,
            room_id      INT NOT NULL,
            check_in     DATE NOT NULL,
            check_out    DATE NOT NULL,
            stay_nights  INT,
            total_bill   DECIMAL(10,2),
            FOREIGN KEY (guest_id) REFERENCES guests(guest_id) ON DELETE CASCADE,
            FOREIGN KEY (room_id)  REFERENCES rooms(room_id)   ON DELETE CASCADE
        )
    """)

    # ── Triggers ─────────────────────────────────────────────────────────────

    cursor.execute("DROP TRIGGER IF EXISTS trg_booking_insert")
    cursor.execute("""
        CREATE TRIGGER trg_booking_insert
        BEFORE INSERT ON bookings
        FOR EACH ROW
        BEGIN
            DECLARE nights INT;
            DECLARE rate   DECIMAL(8,2);
            SET nights = DATEDIFF(NEW.check_out, NEW.check_in);
            SELECT price_per_night INTO rate FROM rooms WHERE room_id = NEW.room_id;
            SET NEW.stay_nights = nights;
            SET NEW.total_bill  = nights * rate;
        END
    """)

    cursor.execute("DROP TRIGGER IF EXISTS trg_booking_update")
    cursor.execute("""
        CREATE TRIGGER trg_booking_update
        BEFORE UPDATE ON bookings
        FOR EACH ROW
        BEGIN
            DECLARE nights INT;
            DECLARE rate   DECIMAL(8,2);
            SET nights = DATEDIFF(NEW.check_out, NEW.check_in);
            SELECT price_per_night INTO rate FROM rooms WHERE room_id = NEW.room_id;
            SET NEW.stay_nights = nights;
            SET NEW.total_bill  = nights * rate;
        END
    """)

    cursor.execute("DROP TRIGGER IF EXISTS trg_room_occupied")
    cursor.execute("""
        CREATE TRIGGER trg_room_occupied
        AFTER INSERT ON bookings
        FOR EACH ROW
        UPDATE rooms SET status = 'Occupied' WHERE room_id = NEW.room_id
    """)

    cursor.execute("DROP TRIGGER IF EXISTS trg_room_freed")
    cursor.execute("""
        CREATE TRIGGER trg_room_freed
        AFTER DELETE ON bookings
        FOR EACH ROW
        UPDATE rooms SET status = 'Available' WHERE room_id = OLD.room_id
    """)

    # ── Seed data ─────────────────────────────────────────────────────────────

    dept_names = ["Front Desk", "Housekeeping", "Food & Beverage", "Maintenance", "Security"]
    for d in dept_names:
        cursor.execute(
            "INSERT IGNORE INTO departments (dept_name) VALUES (%s)", (d,)
        )

    # 2 staff per department
    staff_seed = [
        ("Alice Morgan",   "Receptionist",       "Front Desk"),
        ("Brian Cole",     "Receptionist",       "Front Desk"),
        ("Clara Hunt",     "Room Attendant",     "Housekeeping"),
        ("David Noor",     "Room Attendant",     "Housekeeping"),
        ("Eva Santos",     "Waiter",             "Food & Beverage"),
        ("Felix Rao",      "Chef",               "Food & Beverage"),
        ("Grace Kim",      "Technician",         "Maintenance"),
        ("Henry Blake",    "Technician",         "Maintenance"),
        ("Irene Cruz",     "Security Officer",   "Security"),
        ("James Patel",    "Security Officer",   "Security"),
    ]
    for name, role, dept in staff_seed:
        cursor.execute("SELECT dept_id FROM departments WHERE dept_name=%s", (dept,))
        row = cursor.fetchone()
        if row:
            cursor.execute(
                "INSERT IGNORE INTO staff (name, role, dept_id) VALUES (%s,%s,%s)",
                (name, role, row[0])
            )

    # 12 rooms
    room_seed = [
        ("101", "Single", 80.00), ("102", "Single", 80.00),
        ("103", "Single", 80.00), ("104", "Single", 80.00),
        ("201", "Double", 130.00),("202", "Double", 130.00),
        ("203", "Double", 130.00),("204", "Double", 130.00),
        ("301", "Suite",  250.00),("302", "Suite",  250.00),
        ("303", "Suite",  250.00),("304", "Suite",  250.00),
    ]
    for num, rtype, price in room_seed:
        cursor.execute(
            "INSERT IGNORE INTO rooms (room_number, room_type, price_per_night) VALUES (%s,%s,%s)",
            (num, rtype, price)
        )

    conn.commit()
    cursor.close()
    conn.close()
    print("Database initialised successfully.")

if __name__ == "__main__":
    initialize_database()