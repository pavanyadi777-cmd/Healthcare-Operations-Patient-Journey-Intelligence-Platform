-- Q5: Laboratory turnaround time by test code and department

SELECT
    lo.test_code,
    d.department_name,
    ROUND(
        AVG(
            TIMESTAMPDIFF(
                MINUTE,
                lo.sample_collected_at,
                lo.result_ready_at
            )
        ), 2
    ) AS average_turnaround_time_minutes
FROM Lab_Order lo
LEFT JOIN Visit v
    ON lo.visit_id = v.visit_id
LEFT JOIN Department d
    ON v.department_id = d.department_id
WHERE
    lo.sample_collected_at IS NOT NULL
    AND lo.result_ready_at IS NOT NULL
    AND lo.result_ready_at >= lo.sample_collected_at
GROUP BY
    lo.test_code,
    d.department_name
ORDER BY
    lo.test_code,
    d.department_name;