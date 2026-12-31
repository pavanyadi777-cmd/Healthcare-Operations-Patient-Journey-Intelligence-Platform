
# CarePoint Healthcare Data Warehouse
## Data Dictionary and Table Grain

### 1. Patient
**Grain:** One record per patient.
- patient_key: Surrogate primary key.
- patient_id: Original source patient identifier; unique.
- name_token: Tokenized patient name.
- dob: Date of birth.
- gender_code: Gender code.
- phone_token: Tokenized phone number.
- city: Patient city.
- registration_date: Registration date.
- updated_at: Last update timestamp.
- source_system: Originating source system.

### 2. Department
**Grain:** One record per department.
- department_key: Surrogate primary key.
- department_id: Original department identifier; unique.
- department_name: Department name.
- department_type: Department category.
- active_flag: Department active status.

### 3. Doctor
**Grain:** One record per distinct doctor identifier.
- doctor_key: Surrogate primary key.
- doctor_id: Original doctor identifier; unique.

### 4. Appointment
**Grain:** One record per appointment.
- appointment_key: Surrogate primary key.
- appointment_id: Original appointment identifier; unique.
- patient_id: Associated patient.
- department_id: Associated department.
- doctor_id: Associated doctor.
- appointment_datetime: Scheduled appointment time.
- status: Appointment status.
- source_system: Originating source system.

### 5. Visit
**Grain:** One record per patient visit.
- visit_key: Surrogate primary key.
- visit_id: Original visit identifier; unique.
- appointment_id: Associated appointment.
- patient_id: Associated patient.
- department_id: Associated department.
- checkin_time: Patient check-in time.
- consultation_start: Consultation start time.
- consultation_end: Consultation end time.
- visit_status: Visit status.
- source_system: Originating source system.

### 6. Lab_Order
**Grain:** One record per laboratory order.
- lab_order_key: Surrogate primary key.
- lab_order_id: Original laboratory order identifier; unique.
- visit_id: Associated visit.
- test_code: Laboratory test code.
- ordered_at: Order timestamp.
- sample_collected_at: Sample collection timestamp.
- result_ready_at: Result availability timestamp.
- lab_status: Laboratory order status.
- updated_at: Last update timestamp.

### 7. Prescription
**Grain:** One record per prescription.
- prescription_key: Surrogate primary key.
- prescription_id: Original prescription identifier; unique.
- visit_id: Associated visit.
- medicine_code: Medicine identifier.
- prescribed_quantity: Prescribed quantity.
- prescribed_at: Prescription timestamp.
- prescription_status: Prescription status.

### 8. Pharmacy_Dispensing
**Grain:** One record per medicine dispensing event.
- dispense_key: Surrogate primary key.
- dispense_id: Original dispensing identifier; unique.
- prescription_id: Associated prescription.
- medicine_code: Medicine identifier.
- dispensed_quantity: Quantity dispensed.
- dispensed_at: Dispensing timestamp.
- dispense_status: Dispensing status.

### 9. Admission
**Grain:** One record per hospital admission.
- admission_key: Surrogate primary key.
- admission_id: Original admission identifier; unique.
- patient_id: Associated patient.
- visit_id: Associated visit.
- ward_id: Ward identifier.
- admitted_at: Admission timestamp.
- discharged_at: Discharge timestamp.
- discharge_status: Discharge status.

### 10. Bill
**Grain:** One record per bill.
- bill_key: Surrogate primary key.
- bill_id: Original bill identifier; unique.
- visit_id: Associated visit.
- bill_date: Bill date.
- consultation_charge: Consultation charges.
- lab_charge: Laboratory charges.
- pharmacy_charge: Pharmacy charges.
- discount: Discount amount.
- net_amount: Final bill amount.
- bill_status: Bill status.
- updated_at: Last update timestamp.

### 11. Payment
**Grain:** One record per payment transaction.
- payment_key: Surrogate primary key.
- payment_id: Original payment identifier; unique.
- bill_id: Associated bill.
- payment_datetime: Payment timestamp.
- amount: Payment amount.
- payment_mode: Payment method.
- payment_status: Payment status.
- transaction_reference: External transaction reference.

## Relationships

1. Patient → Appointment: One-to-many.
2. Department → Appointment: One-to-many.
3. Doctor → Appointment: One-to-many.
4. Appointment → Visit: One-to-many.
5. Patient → Visit: One-to-many.
6. Department → Visit: One-to-many.
7. Visit → Lab_Order: One-to-many.
8. Visit → Prescription: One-to-many.
9. Prescription → Pharmacy_Dispensing: One-to-many.
10. Patient → Admission: One-to-many.
11. Visit → Admission: One-to-many.
12. Visit → Bill: One-to-many.
13. Bill → Payment: One-to-many.

## Source Identifier Strategy

Surrogate keys are used as warehouse primary keys.
Original source identifiers are preserved in their corresponding source ID columns.
Source-system columns are retained where provided by the source datasets.
