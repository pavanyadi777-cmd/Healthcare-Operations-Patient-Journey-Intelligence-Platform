-- Q6: Lab orders pending beyond 24 hours

SELECT
    lo.lab_order_id,
    lo.test_code,
    d.department_name,
    lo.ordered_at,
    lo.lab_status,
    TIMESTAMPDIFF(
        MINUTE,
        lo.ordered_at,
        NOW()
    ) AS pending_duration_minutes
FROM Lab_Order lo
LEFT JOIN Visit v
    ON lo.visit_id = v.visit_id
LEFT JOIN Department d
    ON v.department_id = d.department_id
WHERE
    lo.lab_status NOT IN ('Completed', 'Cancelled')
    AND lo.ordered_at IS NOT NULL
    AND TIMESTAMPDIFF(
        MINUTE,
        lo.ordered_at,
        NOW()
    ) > 1440
ORDER BY
    pending_duration_minutes DESC;