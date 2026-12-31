-- Q7: Patient revisit count using canonical patient keys

SELECT
    p.patient_key,
    p.patient_id,
    COUNT(v.visit_key) AS total_visits,
    COUNT(v.visit_key) - 1 AS revisit_count
FROM Patient p
INNER JOIN Visit v
    ON p.patient_id = v.patient_id
GROUP BY
    p.patient_key,
    p.patient_id
HAVING COUNT(v.visit_key) > 1
ORDER BY
    revisit_count DESC;