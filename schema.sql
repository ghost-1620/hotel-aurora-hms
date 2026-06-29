DROP DATABASE IF EXISTS hotel_db;
CREATE DATABASE hotel_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE hotel_db;

-- ============================================================
--  TABLE 1: departments
-- ============================================================
CREATE TABLE departments (
    dept_id   INT AUTO_INCREMENT PRIMARY KEY,
    dept_name VARCHAR(100) NOT NULL UNIQUE
);

-- ============================================================
--  TABLE 2: staff
-- ============================================================
CREATE TABLE staff (
    staff_id   INT AUTO_INCREMENT PRIMARY KEY,
    name         VARCHAR(100) NOT NULL,
    role         VARCHAR(100) NOT NULL,
    dept_id      INT NOT NULL,
    shift_status ENUM('On Time', 'Late', 'On Leave') DEFAULT 'On Time',
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id) ON DELETE CASCADE
);

-- ============================================================
--  TABLE 3: rooms
-- ============================================================
CREATE TABLE rooms (
    room_id         INT AUTO_INCREMENT PRIMARY KEY,
    room_number     VARCHAR(10)  NOT NULL UNIQUE,
    room_type       ENUM('Single', 'Double', 'Suite') NOT NULL,
    price_per_night DECIMAL(8,2) NOT NULL,
    status          ENUM('Available', 'Occupied') DEFAULT 'Available'
);

-- ============================================================
--  TABLE 4: guests
-- ============================================================
CREATE TABLE guests (
    guest_id INT AUTO_INCREMENT PRIMARY KEY,
    name     VARCHAR(100) NOT NULL,
    email    VARCHAR(150) NOT NULL UNIQUE,
    phone    VARCHAR(20),
    password VARCHAR(255) NOT NULL
);

-- ============================================================
--  TABLE 5: bookings
-- ============================================================
CREATE TABLE bookings (
    booking_id  INT AUTO_INCREMENT PRIMARY KEY,
    guest_id    INT  NOT NULL,
    room_id     INT  NOT NULL,
    check_in    DATE NOT NULL,
    check_out   DATE NOT NULL,
    stay_nights INT,
    total_bill  DECIMAL(10,2),
    FOREIGN KEY (guest_id) REFERENCES guests(guest_id)  ON DELETE CASCADE,
    FOREIGN KEY (room_id)  REFERENCES rooms(room_id)    ON DELETE CASCADE
);

-- ============================================================
--  TRIGGER 1: Auto-calculate stay_nights + total_bill on INSERT
-- ============================================================
DELIMITER $$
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
END$$
DELIMITER ;

-- ============================================================
--  TRIGGER 2: Recalculate stay_nights + total_bill on UPDATE
-- ============================================================
DELIMITER $$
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
END$$
DELIMITER ;

-- ============================================================
--  TRIGGER 3: Flip room → 'Occupied' when booking is created
-- ============================================================
DELIMITER $$
CREATE TRIGGER trg_room_occupied
AFTER INSERT ON bookings
FOR EACH ROW
BEGIN
    UPDATE rooms SET status = 'Occupied' WHERE room_id = NEW.room_id;
END$$
DELIMITER ;

-- ============================================================
--  TRIGGER 4: Flip room → 'Available' when booking is deleted
-- ============================================================
DELIMITER $$
CREATE TRIGGER trg_room_freed
AFTER DELETE ON bookings
FOR EACH ROW
BEGIN
    UPDATE rooms SET status = 'Available' WHERE room_id = OLD.room_id;
END$$
DELIMITER ;

-- ============================================================
--  SEED DATA: 5 Departments
-- ============================================================
INSERT INTO departments (dept_name) VALUES
    ('Front Desk'),
    ('Housekeeping'),
    ('Food & Beverage'),
    ('Maintenance'),
    ('Security');

-- ============================================================
--  SEED DATA: 2 Staff per Department (10 total - Pak Names Only)
-- ============================================================
INSERT INTO staff (name, role, dept_id) VALUES
    ('Ayesha Siddiqui',  'Receptionist',      1),
    ('Bilal Chaudhry',   'Receptionist',      1),
    ('Hira Baig',        'Room Attendant',    2),
    ('Usman Tariq',      'Room Attendant',    2),
    ('Nadia Malik',      'Waiter',            3),
    ('Farhan Qureshi',   'Chef',              3),
    ('Sana Rehman',      'Technician',        4),
    ('Zubair Ahmed',     'Technician',        4),
    ('Rabia Hussain',    'Security Officer',  5),
    ('Kamran Shahid',    'Security Officer',  5);

-- ============================================================
--  SEED DATA: 12 Rooms (4× Single, 4× Double, 4× Suite)
-- ============================================================
INSERT INTO rooms (room_number, room_type, price_per_night) VALUES
    ('101', 'Single',  8000),
    ('102', 'Single',  8000),
    ('103', 'Single',  8000),
    ('104', 'Single',  8000),
    ('201', 'Double', 15000),
    ('202', 'Double', 15000),
    ('203', 'Double', 15000),
    ('204', 'Double', 15000),
    ('301', 'Suite',  25000),
    ('302', 'Suite',  25000),
    ('303', 'Suite',  25000),
    ('304', 'Suite',  25000);

-- ============================================================
--  VERIFY: Check everything was created correctly
-- ============================================================
SELECT 'departments' AS table_name, COUNT(*) AS row_count FROM departments
UNION ALL
SELECT 'staff',    COUNT(*) FROM staff
UNION ALL
SELECT 'rooms',    COUNT(*) FROM rooms
UNION ALL
SELECT 'guests',   COUNT(*) FROM guests
UNION ALL
SELECT 'bookings', COUNT(*) FROM bookings;

SHOW TRIGGERS FROM hotel_db;