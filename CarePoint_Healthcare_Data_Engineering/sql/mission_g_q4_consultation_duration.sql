-- Q4: Average consultation duration by department

SELECT
    d.department_name,
    ROUND(
        AVG(
            TIMESTAMPDIFF(
                MINUTE,
                v.consultation_start,
                v.consultation_end
            )
        ), 2
    ) AS average_consultation_duration_minutes
FROM Visit v
LEFT JOIN Department d
    ON v.department_id = d.department_id
WHERE
    v.consultation_start IS NOT NULL
    AND v.consultation_end IS NOT NULL
    AND v.consultation_end >= v.consultation_start
GROUP BY
    d.department_name
ORDER BY
    d.department_name;