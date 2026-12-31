-- Q1: Daily appointments by department and status

SELECT
    DATE(a.appointment_datetime) AS appointment_date,
    d.department_name,
    a.status AS appointment_status,
    COUNT(*) AS total_appointments
FROM Appointment a
LEFT JOIN Department d
    ON a.department_id = d.department_id
GROUP BY
    DATE(a.appointment_datetime),
    d.department_name,
    a.status
ORDER BY
    appointment_date,
    d.department_name;