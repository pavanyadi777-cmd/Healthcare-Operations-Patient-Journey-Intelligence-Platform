-- Q5: Bill-to-payment reconciliation

SELECT
    b.bill_id,
    b.net_amount AS bill_amount,
    COALESCE(SUM(p.amount), 0) AS total_paid,
    ROUND(
        b.net_amount - COALESCE(SUM(p.amount), 0), 2
    ) AS balance_amount,
    CASE
        WHEN COALESCE(SUM(p.amount), 0) = 0 THEN 'Unpaid'
        WHEN COALESCE(SUM(p.amount), 0) < b.net_amount THEN 'Partially Paid'
        WHEN COALESCE(SUM(p.amount), 0) = b.net_amount THEN 'Fully Paid'
        WHEN COALESCE(SUM(p.amount), 0) > b.net_amount THEN 'Overpaid'
    END AS payment_reconciliation_status
FROM Bill b
LEFT JOIN Payment p
    ON b.bill_id = p.bill_id
    AND LOWER(p.payment_status) = 'success'
GROUP BY
    b.bill_id,
    b.net_amount
ORDER BY
    b.bill_id;