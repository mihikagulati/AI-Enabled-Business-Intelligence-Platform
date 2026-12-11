USE business_intelligence;

-- 1. Country-wise profitability
SELECT
    country,
    ROUND(SUM(revenue_sgd), 2) AS revenue,
    ROUND(SUM(operating_cost_sgd), 2) AS cost,
    ROUND(SUM(operating_profit_sgd), 2) AS profit,
    ROUND(
        100 * SUM(operating_profit_sgd) /
        NULLIF(SUM(revenue_sgd), 0), 2
    ) AS margin_pct
FROM business_performance
GROUP BY country
ORDER BY profit DESC;


-- 2. Business unit performance ranking
WITH unit_performance AS (
    SELECT
        business_unit,
        SUM(revenue_sgd) AS revenue,
        SUM(operating_profit_sgd) AS profit
    FROM business_performance
    GROUP BY business_unit
)
SELECT
    business_unit,
    ROUND(revenue, 2) AS revenue,
    ROUND(profit, 2) AS profit,
    DENSE_RANK() OVER (
        ORDER BY profit DESC
    ) AS profitability_rank
FROM unit_performance;


-- 3. Annual budget variance analysis
SELECT
    YEAR(month) AS year,
    ROUND(SUM(revenue_sgd), 2) AS actual_revenue,
    ROUND(SUM(budget_revenue_sgd), 2) AS budget_revenue,
    ROUND(
        SUM(revenue_sgd) - SUM(budget_revenue_sgd), 2
    ) AS revenue_variance,
    ROUND(
        100 * SUM(revenue_sgd - budget_revenue_sgd) /
        NULLIF(SUM(budget_revenue_sgd), 0), 2
    ) AS variance_pct
FROM business_performance
GROUP BY YEAR(month)
ORDER BY year;


-- 4. Monthly revenue growth and rolling average
WITH monthly_revenue AS (
    SELECT
        month,
        SUM(revenue_sgd) AS revenue
    FROM business_performance
    GROUP BY month
),
revenue_trends AS (
    SELECT
        month,
        revenue,
        LAG(revenue) OVER (
            ORDER BY month
        ) AS previous_revenue,
        AVG(revenue) OVER (
            ORDER BY month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ) AS rolling_avg
    FROM monthly_revenue
)
SELECT
    month,
    ROUND(revenue, 2) AS revenue,
    ROUND(rolling_avg, 2) AS rolling_3m_revenue,
    ROUND(
        100 * (revenue - previous_revenue) /
        NULLIF(previous_revenue, 0), 2
    ) AS monthly_growth_pct
FROM revenue_trends
ORDER BY month;


-- 5. Workforce capacity and utilisation
SELECT
    business_unit,
    ROUND(
        100 * SUM(billable_hours) /
        NULLIF(SUM(available_hours), 0), 2
    ) AS utilisation_pct,
    ROUND(SUM(capacity_gap_hours), 2) AS capacity_gap,
    ROUND(
        100 * SUM(billable_hours) /
        NULLIF(SUM(required_hours), 0), 2
    ) AS demand_fulfilment_pct
FROM business_performance
GROUP BY business_unit
ORDER BY capacity_gap DESC;


-- 6. Client industry revenue analysis
SELECT
    c.industry,
    COUNT(DISTINCT p.project_id) AS total_projects,
    ROUND(SUM(pp.revenue_sgd), 2) AS revenue
FROM clients c
JOIN projects p
    ON c.client_id = p.client_id
JOIN project_performance pp
    ON p.project_id = pp.project_id
GROUP BY c.industry
ORDER BY revenue DESC;