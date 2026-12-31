-- Q2: Completed appointment to visit conversion rate

SELECT
    COUNT(DISTINCT a.appointment_id) AS completed_appointments,
    COUNT(DISTINCT v.appointment_id) AS appointments_with_visits,
    ROUND(
        100.0 * COUNT(DISTINCT v.appointment_id)
        / NULLIF(COUNT(DISTINCT a.appointment_id), 0),
        2
    ) AS conversion_rate_percent
FROM Appointment a
LEFT JOIN Visit v
    ON a.appointment_id = v.appointment_id
WHERE a.status = 'Completed';