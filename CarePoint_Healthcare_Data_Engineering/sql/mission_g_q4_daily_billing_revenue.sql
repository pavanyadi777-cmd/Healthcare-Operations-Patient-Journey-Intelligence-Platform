-- Q4: Daily billing amount, discount and net revenue by department

SELECT
    DATE(b.bill_date) AS billing_date,
    d.department_name,
    ROUND(SUM(b.consultation_charge + b.lab_charge + b.pharmacy_charge), 2) AS total_billing_amount,
    ROUND(SUM(b.discount), 2) AS total_discount,
    ROUND(SUM(b.net_amount), 2) AS net_revenue
FROM Bill b
LEFT JOIN Visit v
    ON b.visit_id = v.visit_id
LEFT JOIN Department d
    ON v.department_id = d.department_id
GROUP BY
    DATE(b.bill_date),
    d.department_name
ORDER BY
    billing_date,
    d.department_name;