-- Q8: Department operational scorecard

SELECT
    d.department_name,

    COALESCE(a.total_appointments, 0) AS total_appointments,
    COALESCE(a.completed_appointments, 0) AS completed_appointments,

    COALESCE(v.total_visits, 0) AS total_visits,
    v.average_waiting_time_minutes,

    COALESCE(l.total_lab_orders, 0) AS total_lab_orders,

    COALESCE(ph.total_dispensing_events, 0) AS total_dispensing_events,

    COALESCE(b.total_bills, 0) AS total_bills,
    COALESCE(b.total_billing_amount, 0) AS total_billing_amount,
    COALESCE(b.total_net_revenue, 0) AS total_net_revenue

FROM Department d

LEFT JOIN (
    SELECT
        department_id,
        COUNT(*) AS total_appointments,
        SUM(CASE WHEN status = 'Completed' THEN 1 ELSE 0 END)
            AS completed_appointments
    FROM Appointment
    GROUP BY department_id
) a ON d.department_id = a.department_id

LEFT JOIN (
    SELECT
        department_id,
        COUNT(*) AS total_visits,
        ROUND(
            AVG(
                CASE
                    WHEN checkin_time IS NOT NULL
                     AND consultation_start IS NOT NULL
                     AND consultation_start >= checkin_time
                    THEN TIMESTAMPDIFF(
                        MINUTE, checkin_time, consultation_start
                    )
                END
            ), 2
        ) AS average_waiting_time_minutes
    FROM Visit
    GROUP BY department_id
) v ON d.department_id = v.department_id

LEFT JOIN (
    SELECT
        v.department_id,
        COUNT(l.lab_order_key) AS total_lab_orders
    FROM Visit v
    JOIN Lab_Order l ON v.visit_id = l.visit_id
    GROUP BY v.department_id
) l ON d.department_id = l.department_id

LEFT JOIN (
    SELECT
        v.department_id,
        COUNT(pd.dispense_key) AS total_dispensing_events
    FROM Visit v
    JOIN Prescription p ON v.visit_id = p.visit_id
    JOIN Pharmacy_Dispensing pd
        ON p.prescription_id = pd.prescription_id
    GROUP BY v.department_id
) ph ON d.department_id = ph.department_id

LEFT JOIN (
    SELECT
        v.department_id,
        COUNT(b.bill_key) AS total_bills,
        ROUND(SUM(
            b.consultation_charge + b.lab_charge + b.pharmacy_charge
        ), 2) AS total_billing_amount,
        ROUND(SUM(b.net_amount), 2) AS total_net_revenue
    FROM Visit v
    JOIN Bill b ON v.visit_id = b.visit_id
    GROUP BY v.department_id
) b ON d.department_id = b.department_id

ORDER BY d.department_name;