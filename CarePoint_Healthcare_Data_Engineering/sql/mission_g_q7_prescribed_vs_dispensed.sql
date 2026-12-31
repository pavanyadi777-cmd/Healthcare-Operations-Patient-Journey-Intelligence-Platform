-- Q7: Prescribed versus dispensed quantities

SELECT
    p.prescription_id,
    p.medicine_code,
    p.prescribed_quantity,
    COALESCE(SUM(pd.dispensed_quantity), 0) AS total_dispensed_quantity,
    p.prescribed_quantity -
        COALESCE(SUM(pd.dispensed_quantity), 0) AS quantity_difference,
    CASE
        WHEN COALESCE(SUM(pd.dispensed_quantity), 0) = 0
            THEN 'Not Dispensed'
        WHEN SUM(pd.dispensed_quantity) < p.prescribed_quantity
            THEN 'Partial Dispensing'
        WHEN SUM(pd.dispensed_quantity) = p.prescribed_quantity
            THEN 'Fully Dispensed'
        ELSE 'Excess Dispensing'
    END AS dispensing_status
FROM Prescription p
LEFT JOIN Pharmacy_Dispensing pd
    ON p.prescription_id = pd.prescription_id
GROUP BY
    p.prescription_id,
    p.medicine_code,
    p.prescribed_quantity
ORDER BY
    p.prescription_id;