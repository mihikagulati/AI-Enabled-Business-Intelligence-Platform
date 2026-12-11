USE business_intelligence;

SELECT
    month,
    ROUND(SUM(required_hours), 2) AS demand,
    ROUND(SUM(productive_capacity_hours), 2) AS capacity,
    ROUND(SUM(billable_hours), 2) AS billable_hours,
    ROUND(SUM(capacity_gap_hours), 2) AS recorded_gap,
    ROUND(SUM(GREATEST(
        required_hours - productive_capacity_hours, 0
    )), 2) AS calculated_shortage,
    ROUND(SUM(GREATEST(
        productive_capacity_hours - required_hours, 0
    )), 2) AS calculated_surplus
FROM business_performance
GROUP BY month
ORDER BY month DESC;