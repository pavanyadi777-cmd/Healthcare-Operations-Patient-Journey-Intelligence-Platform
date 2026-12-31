-- Q6: Inpatient admission summary

SELECT
    COUNT(*) AS total_admissions,

    ROUND(
        AVG(
            CASE
                WHEN discharged_at IS NOT NULL
                THEN DATEDIFF(discharged_at, admitted_at)
            END
        ), 2
    ) AS average_length_of_stay_days,

    SUM(
        CASE
            WHEN discharged_at IS NULL THEN 1
            ELSE 0
        END
    ) AS pending_discharge_count

FROM Admission;