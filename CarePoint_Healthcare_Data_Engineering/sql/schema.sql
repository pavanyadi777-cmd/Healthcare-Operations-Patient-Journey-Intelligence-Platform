
USE carepoint_healthcare;

-- 1. Department
CREATE TABLE Department (
    department_key INT AUTO_INCREMENT PRIMARY KEY,
    department_id VARCHAR(30) NOT NULL UNIQUE,
    department_name VARCHAR(100),
    department_type VARCHAR(50),
    active_flag VARCHAR(10)
);

-- 2. Patient
CREATE TABLE Patient (
    patient_key INT AUTO_INCREMENT PRIMARY KEY,
    patient_id VARCHAR(30) NOT NULL UNIQUE,
    name_token VARCHAR(100),
    dob DATE,
    gender_code VARCHAR(20),
    phone_token VARCHAR(50),
    city VARCHAR(100),
    registration_date DATE,
    updated_at DATETIME,
    source_system VARCHAR(50)
);

-- 3. Doctor
CREATE TABLE Doctor (
    doctor_key INT AUTO_INCREMENT PRIMARY KEY,
    doctor_id VARCHAR(30) NOT NULL UNIQUE
);

-- 4. Appointment
CREATE TABLE Appointment (
    appointment_key INT AUTO_INCREMENT PRIMARY KEY,
    appointment_id VARCHAR(30) NOT NULL UNIQUE,
    patient_id VARCHAR(30),
    department_id VARCHAR(30),
    doctor_id VARCHAR(30),
    appointment_datetime DATETIME,
    status VARCHAR(50),
    source_system VARCHAR(50),

    FOREIGN KEY (patient_id) REFERENCES Patient(patient_id),
    FOREIGN KEY (department_id) REFERENCES Department(department_id),
    FOREIGN KEY (doctor_id) REFERENCES Doctor(doctor_id)
);

-- 5. Visit
CREATE TABLE Visit (
    visit_key INT AUTO_INCREMENT PRIMARY KEY,
    visit_id VARCHAR(30) NOT NULL UNIQUE,
    appointment_id VARCHAR(30),
    patient_id VARCHAR(30),
    department_id VARCHAR(30),
    checkin_time DATETIME,
    consultation_start DATETIME,
    consultation_end DATETIME,
    visit_status VARCHAR(50),
    source_system VARCHAR(50),

    FOREIGN KEY (appointment_id) REFERENCES Appointment(appointment_id),
    FOREIGN KEY (patient_id) REFERENCES Patient(patient_id),
    FOREIGN KEY (department_id) REFERENCES Department(department_id)
);

-- 6. Lab Order
CREATE TABLE Lab_Order (
    lab_order_key INT AUTO_INCREMENT PRIMARY KEY,
    lab_order_id VARCHAR(30) NOT NULL UNIQUE,
    visit_id VARCHAR(30),
    test_code VARCHAR(50),
    ordered_at DATETIME,
    sample_collected_at DATETIME,
    result_ready_at DATETIME,
    lab_status VARCHAR(50),
    updated_at DATETIME,

    FOREIGN KEY (visit_id) REFERENCES Visit(visit_id)
);

-- 7. Prescription
CREATE TABLE Prescription (
    prescription_key INT AUTO_INCREMENT PRIMARY KEY,
    prescription_id VARCHAR(30) NOT NULL UNIQUE,
    visit_id VARCHAR(30),
    medicine_code VARCHAR(50),
    prescribed_quantity INT,
    prescribed_at DATETIME,
    prescription_status VARCHAR(50),

    FOREIGN KEY (visit_id) REFERENCES Visit(visit_id)
);

-- 8. Pharmacy Dispensing
CREATE TABLE Pharmacy_Dispensing (
    dispense_key INT AUTO_INCREMENT PRIMARY KEY,
    dispense_id VARCHAR(30) NOT NULL UNIQUE,
    prescription_id VARCHAR(30),
    medicine_code VARCHAR(50),
    dispensed_quantity INT,
    dispensed_at DATETIME,
    dispense_status VARCHAR(50),

    FOREIGN KEY (prescription_id) REFERENCES Prescription(prescription_id)
);

-- 9. Admission
CREATE TABLE Admission (
    admission_key INT AUTO_INCREMENT PRIMARY KEY,
    admission_id VARCHAR(30) NOT NULL UNIQUE,
    patient_id VARCHAR(30),
    visit_id VARCHAR(30),
    ward_id VARCHAR(30),
    admitted_at DATETIME,
    discharged_at DATETIME,
    discharge_status VARCHAR(50),

    FOREIGN KEY (patient_id) REFERENCES Patient(patient_id),
    FOREIGN KEY (visit_id) REFERENCES Visit(visit_id)
);

-- 10. Bill
CREATE TABLE Bill (
    bill_key INT AUTO_INCREMENT PRIMARY KEY,
    bill_id VARCHAR(30) NOT NULL UNIQUE,
    visit_id VARCHAR(30),
    bill_date DATE,
    consultation_charge DECIMAL(12,2),
    lab_charge DECIMAL(12,2),
    pharmacy_charge DECIMAL(12,2),
    discount DECIMAL(12,2),
    net_amount DECIMAL(12,2),
    bill_status VARCHAR(50),
    updated_at DATETIME,

    FOREIGN KEY (visit_id) REFERENCES Visit(visit_id)
);

-- 11. Payment
CREATE TABLE Payment (
    payment_key INT AUTO_INCREMENT PRIMARY KEY,
    payment_id VARCHAR(30) NOT NULL UNIQUE,
    bill_id VARCHAR(30),
    payment_datetime DATETIME,
    amount DECIMAL(12,2),
    payment_mode VARCHAR(50),
    payment_status VARCHAR(50),
    transaction_reference VARCHAR(100),

    FOREIGN KEY (bill_id) REFERENCES Bill(bill_id)
);

-- Indexes for frequently used relationship columns
CREATE INDEX idx_visit_patient ON Visit(patient_id);
CREATE INDEX idx_visit_department ON Visit(department_id);
CREATE INDEX idx_lab_visit ON Lab_Order(visit_id);
CREATE INDEX idx_prescription_visit ON Prescription(visit_id);
CREATE INDEX idx_admission_visit ON Admission(visit_id);
CREATE INDEX idx_bill_visit ON Bill(visit_id);
CREATE INDEX idx_payment_bill ON Payment(bill_id);
