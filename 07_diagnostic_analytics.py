from pathlib import Path
from getpass import getpass

import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import spearmanr, kruskal
from sqlalchemy import create_engine, URL

# Output folder
OUTPUT = Path(__file__).resolve().parent / "outputs"
OUTPUT.mkdir(exist_ok=True)

# MySQL connection
from db_connection import get_engine

engine = get_engine()

# Retrieve data from SQL
monthly = pd.read_sql(
    "SELECT * FROM vw_monthly_performance ORDER BY month",
    engine
)

segments = pd.read_sql(
    "SELECT * FROM vw_segment_performance",
    engine
)

df = pd.read_sql(
    "SELECT * FROM business_performance",
    engine
)

monthly["month"] = pd.to_datetime(monthly["month"])

# 1. Correlation analysis
columns = [
    "revenue",
    "operating_cost",
    "operating_profit",
    "utilisation_pct",
    "required_hours",
    "capacity_gap"
]

correlation = monthly[columns].corr(method="spearman")

print("\nCORRELATION ANALYSIS")
print(correlation.round(3))

correlation.to_csv(OUTPUT / "correlation_matrix.csv")

# 2. Statistical hypothesis testing
rho, p_value = spearmanr(
    monthly["utilisation_pct"],
    monthly["operating_profit"]
)

print("\nUTILISATION VS PROFITABILITY")
print(f"Spearman correlation: {rho:.4f}")
print(f"P-value: {p_value:.6f}")

# 3. Profitability differences across business units
df["margin_pct"] = (
    df["operating_profit_sgd"] /
    df["revenue_sgd"].replace(0, float("nan"))
) * 100

groups = [
    group["margin_pct"].dropna().values
    for _, group in df.groupby("business_unit")
]

statistic, p_unit = kruskal(*groups)

print("\nBUSINESS UNIT PROFITABILITY TEST")
print(f"Kruskal-Wallis statistic: {statistic:.4f}")
print(f"P-value: {p_unit:.6f}")

# Save statistical results
pd.DataFrame([
    {
        "test": "Spearman utilisation vs profit",
        "statistic": rho,
        "p_value": p_value
    },
    {
        "test": "Kruskal-Wallis business unit margins",
        "statistic": statistic,
        "p_value": p_unit
    }
]).to_csv(OUTPUT / "statistical_tests.csv", index=False)

# 4. Identify loss-making segments
losses = segments[segments["profit"] < 0].sort_values("profit")

print("\nLOSS-MAKING SEGMENTS")
print(losses.to_string(index=False))

losses.to_csv(
    OUTPUT / "loss_making_segments.csv", index=False
)

# 5. Identify capacity bottlenecks
bottlenecks = segments.sort_values(
    "capacity_gap", ascending=False
)

print("\nTOP 5 CAPACITY BOTTLENECKS")
print(bottlenecks.head(5).to_string(index=False))

bottlenecks.to_csv(
    OUTPUT / "capacity_bottlenecks.csv", index=False
)

# 6. Correlation heatmap
fig, ax = plt.subplots(figsize=(10, 8))

im = ax.imshow(
    correlation, cmap="coolwarm", vmin=-1, vmax=1
)

ax.set_xticks(range(len(columns)))
ax.set_yticks(range(len(columns)))
ax.set_xticklabels(columns, rotation=45, ha="right")
ax.set_yticklabels(columns)

for i in range(len(columns)):
    for j in range(len(columns)):
        ax.text(
            j, i, f"{correlation.iloc[i, j]:.2f}",
            ha="center", va="center"
        )

fig.colorbar(im)
ax.set_title("Business Performance Correlation Matrix")

plt.tight_layout()
plt.savefig(OUTPUT / "correlation_heatmap.png", dpi=200)
plt.close()

# 7. Utilisation vs profitability visualisation
plt.figure(figsize=(9, 6))
plt.scatter(
    monthly["utilisation_pct"],
    monthly["operating_profit"] / 1e6,
    alpha=0.7
)

plt.xlabel("Billable Utilisation (%)")
plt.ylabel("Operating Profit (SGD Millions)")
plt.title("Workforce Utilisation vs Operating Profit")
plt.grid(alpha=0.2)
plt.tight_layout()

plt.savefig(
    OUTPUT / "utilisation_vs_profit.png", dpi=200
)
plt.close()

engine.dispose()

print("\nSUCCESS: Diagnostic analytics completed.")
print("Outputs saved to:", OUTPUT)