USE business_intelligence;

SHOW TABLES;

SELECT 'employees' AS table_name, COUNT(*) AS row_count FROM employees
UNION ALL
SELECT 'clients', COUNT(*) FROM clients
UNION ALL
SELECT 'projects', COUNT(*) FROM projects
UNION ALL
SELECT 'workforce_capacity', COUNT(*) FROM workforce_capacity
UNION ALL
SELECT 'project_allocations', COUNT(*) FROM project_allocations
UNION ALL
SELECT 'project_performance', COUNT(*) FROM project_performance
UNION ALL
SELECT 'service_tickets', COUNT(*) FROM service_tickets
UNION ALL
SELECT 'finance', COUNT(*) FROM finance
UNION ALL
SELECT 'budgets', COUNT(*) FROM budgets
UNION ALL
SELECT 'calendar', COUNT(*) FROM calendar
UNION ALL
SELECT 'business_performance', COUNT(*) FROM business_performance;

SELECT
    ROUND(SUM(revenue_sgd), 2) AS total_revenue,
    ROUND(SUM(operating_cost_sgd), 2) AS total_cost,
    ROUND(SUM(operating_profit_sgd), 2) AS total_profit,
    ROUND(
        SUM(operating_profit_sgd) /
        NULLIF(SUM(revenue_sgd), 0) * 100, 2
    ) AS operating_margin_pct
FROM business_performance;