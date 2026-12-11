
from pathlib import Path
from datetime import datetime
from getpass import getpass

import pandas as pd
from sqlalchemy import create_engine, URL

BASE = Path(__file__).resolve().parent
OUTPUT = BASE / "outputs"
REPORTS = BASE / "reports"

REPORTS.mkdir(exist_ok=True)

# Connect to MySQL
from db_connection import get_engine

engine = get_engine()

kpi = pd.read_sql(
    "SELECT * FROM vw_executive_kpis",
    engine
).iloc[0]

engine.dispose()

# Load analytical outputs
losses = pd.read_csv(
    OUTPUT / "loss_making_segments.csv"
)

models = pd.read_csv(
    OUTPUT / "predictive_model_comparison.csv"
)

forecasts = pd.read_csv(
    OUTPUT / "six_month_forecasts.csv"
)

scenarios = pd.read_csv(
    OUTPUT / "financial_scenarios.csv"
)

optimisation = pd.read_csv(
    OUTPUT / "optimisation_impact.csv"
).iloc[0]

baseline = scenarios[
    scenarios["scenario"] == "Baseline"
].iloc[0]

moderate = scenarios[
    scenarios["scenario"] == "Moderate"
].iloc[0]

best_model = models.sort_values("MAE").iloc[0]

forecast_totals = forecasts.groupby(
    "metric"
)["forecast"].sum()

def money(value):
    return f"SGD {value:,.2f}"

# Generate executive report
lines = [
    "# Business Intelligence Executive Report",
    "",
    f"Generated: {datetime.now():%Y-%m-%d %H:%M}",
    "",
    "Data source: Synthetic business dataset.",
    "",
    "## 1. Historical Business Performance",
    "",
    f"- Total revenue: {money(kpi['total_revenue'])}",
    f"- Operating cost: {money(kpi['total_cost'])}",
    f"- Operating profit: {money(kpi['operating_profit'])}",
    f"- Operating margin: {kpi['operating_margin_pct']:.2f}%",
    f"- Billable utilisation: {kpi['utilisation_pct']:.2f}%",
    f"- Recorded capacity gap: {kpi['capacity_gap']:,.2f} hours",
    "",
    "## 2. Latest Annual Financial Performance",
    "",
    f"- Revenue: {money(baseline['revenue'])}",
    f"- Operating profit: {money(baseline['operating_profit'])}",
    f"- Operating margin: {baseline['margin_pct']:.2f}%",
    "",
    "## 3. Priority Loss-Making Segments",
    ""
]

for _, row in losses.sort_values("profit").head(5).iterrows():

    lines.append(
        f"- {row['country']} | "
        f"{row['business_unit']}: "
        f"{money(row['profit'])}"
    )

lines.extend([
    "",
    "## 4. Predictive Analytics",
    "",
    f"- Lowest test MAE model: {best_model['model']}",
    f"- MAE: {best_model['MAE']:,.2f} hours",
    f"- RMSE: {best_model['RMSE']:,.2f} hours",
    f"- R-squared: {best_model['R2']:.3f}",
    "",
    "## 5. Six-Month Forecast",
    "",
    f"- Revenue: {money(forecast_totals['Revenue'])}",
    f"- Operating profit: {money(forecast_totals['Operating Profit'])}",
    f"- Workforce demand: {forecast_totals['Workforce Demand']:,.2f} hours",
    "",
    "## 6. Financial Scenario Analysis",
    "",
    f"- Moderate scenario revenue growth: {moderate['revenue_change_pct']:.2f}%",
    f"- Assumed cost reduction: {moderate['cost_reduction_pct']:.2f}%",
    f"- Potential operating profit: {money(moderate['operating_profit'])}",
    f"- Potential profit improvement: {money(moderate['profit_improvement'])}",
    "",
    "## 7. Historical Workforce Optimisation",
    "",
    f"- Scenario month: {optimisation['month']}",
    f"- Initial shortage: {optimisation['initial_capacity_gap']:,.2f} hours",
    f"- Effective hours recovered: {optimisation['recovered_hours']:,.2f}",
    f"- Remaining shortage: {optimisation['remaining_gap']:,.2f} hours",
    f"- Potential shortage reduction: {optimisation['gap_reduction_pct']:.2f}%",
    "",
    "## 8. Management Recommendations",
    ""
])

# Rule-based recommendation generation
if baseline["operating_profit"] < 0:
    lines.append(
        "- Prioritise operating cost and pricing reviews "
        "to address annual operating losses."
    )

if len(losses) > 0:
    lines.append(
        "- Investigate the largest loss-making "
        "country and business unit combinations."
    )

if best_model["model"] == "Naive Baseline":
    lines.append(
        "- Retain the naive demand baseline as the "
        "preferred candidate pending further validation."
    )
else:
    lines.append(
        f"- Further validate {best_model['model']} "
        "before operational deployment."
    )

if forecast_totals["Operating Profit"] < 0:
    lines.append(
        "- Review financial downside risks and "
        "prepare contingency plans."
    )

if optimisation["recovered_hours"] > 0:
    lines.append(
        "- Evaluate cross-country resource sharing "
        "within compatible business units."
    )

lines.extend([
    "",
    "## 9. Governance and Limitations",
    "",
    "- All results are based on synthetic data.",
    "- Statistical associations do not establish causation.",
    "- Model rankings require further independent validation.",
    "- Forecasts are point estimates, not guaranteed outcomes.",
    "- Financial scenarios depend on hypothetical assumptions.",
    "- Workforce optimisation is a historical simulation.",
    "- Potential benefits are not realised financial savings.",
    "- Management approval is required before implementation."
])

report = "\n".join(lines)

report_path = REPORTS / "executive_report.md"

report_path.write_text(
    report,
    encoding="utf-8"
)

print(report)

print("\nSUCCESS: Automated executive report generated.")
print("Report saved to:", report_path)
