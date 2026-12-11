USE business_intelligence;

-- 1. Executive KPI reporting view
CREATE OR REPLACE VIEW vw_executive_kpis AS
SELECT
    SUM(revenue_sgd) AS total_revenue,
    SUM(operating_cost_sgd) AS total_cost,
    SUM(operating_profit_sgd) AS operating_profit,
    100 * SUM(operating_profit_sgd) /
        NULLIF(SUM(revenue_sgd), 0) AS operating_margin_pct,
    100 * SUM(billable_hours) /
        NULLIF(SUM(available_hours), 0) AS utilisation_pct,
    SUM(capacity_gap_hours) AS capacity_gap,
    SUM(budget_revenue_sgd) AS budget_revenue,
    SUM(revenue_sgd - budget_revenue_sgd) AS revenue_variance
FROM business_performance;


-- 2. Monthly reporting and forecasting view
CREATE OR REPLACE VIEW vw_monthly_performance AS
SELECT
    month,
    SUM(revenue_sgd) AS revenue,
    SUM(operating_cost_sgd) AS operating_cost,
    SUM(operating_profit_sgd) AS operating_profit,
    SUM(budget_revenue_sgd) AS budget_revenue,
    SUM(headcount) AS headcount,
    SUM(available_hours) AS available_hours,
    SUM(billable_hours) AS billable_hours,
    SUM(required_hours) AS required_hours,
    SUM(capacity_gap_hours) AS capacity_gap,
    100 * SUM(billable_hours) /
        NULLIF(SUM(available_hours), 0) AS utilisation_pct
FROM business_performance
GROUP BY month;


-- 3. Regional and business unit reporting view
CREATE OR REPLACE VIEW vw_segment_performance AS
SELECT
    country,
    business_unit,
    SUM(revenue_sgd) AS revenue,
    SUM(operating_profit_sgd) AS profit,
    100 * SUM(operating_profit_sgd) /
        NULLIF(SUM(revenue_sgd), 0) AS margin_pct,
    100 * SUM(billable_hours) /
        NULLIF(SUM(available_hours), 0) AS utilisation_pct,
    SUM(capacity_gap_hours) AS capacity_gap
FROM business_performance
GROUP BY country, business_unit;


-- Validate the views
SELECT * FROM vw_executive_kpis;

SELECT * FROM vw_monthly_performance
ORDER BY month;

SELECT * FROM vw_segment_performance
ORDER BY profit DESC;