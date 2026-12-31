-- Q3: Average patient waiting time by department and date

SELECT
    DATE(v.checkin_time) AS visit_date,
    d.department_name,
    ROUND(
        AVG(
            TIMESTAMPDIFF(
                MINUTE,
                v.checkin_time,
                v.consultation_start
            )
        ), 2
    ) AS average_waiting_time_minutes
FROM Visit v
LEFT JOIN Department d
    ON v.department_id = d.department_id
WHERE
    v.checkin_time IS NOT NULL
    AND v.consultation_start IS NOT NULL
    AND v.consultation_start >= v.checkin_time
GROUP BY
    DATE(v.checkin_time),
    d.department_name
ORDER BY
    visit_date,
    d.department_name;