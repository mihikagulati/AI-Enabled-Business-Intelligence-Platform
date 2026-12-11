
from pathlib import Path
from getpass import getpass

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from scipy.optimize import linprog
from sqlalchemy import create_engine, URL

OUTPUT = Path(__file__).resolve().parent / "outputs"
OUTPUT.mkdir(exist_ok=True)

from db_connection import get_engine

engine = get_engine()

df = pd.read_sql(
    "SELECT * FROM business_performance",
    engine
)

engine.dispose()

df["month"] = pd.to_datetime(df["month"])

# Use latest 12 months for financial scenarios
latest_month = df["month"].max()

annual = df[
    df["month"] > latest_month - pd.DateOffset(months=12)
].copy()

revenue = annual["revenue_sgd"].sum()
cost = annual["operating_cost_sgd"].sum()
profit = revenue - cost

print("\nBASELINE ANNUAL PERFORMANCE")
print(f"Revenue: SGD {revenue:,.2f}")
print(f"Operating cost: SGD {cost:,.2f}")
print(f"Operating profit: SGD {profit:,.2f}")

# 1. Financial what-if scenarios
scenarios = [
    ("Baseline", 0, 0),
    ("Conservative", 0.02, 0.03),
    ("Moderate", 0.05, 0.05),
    ("Aggressive", 0.08, 0.10),
    ("Downside", -0.05, 0)
]

results = []

for name, revenue_change, cost_reduction in scenarios:

    new_revenue = revenue * (1 + revenue_change)
    new_cost = cost * (1 - cost_reduction)
    new_profit = new_revenue - new_cost

    results.append({
        "scenario": name,
        "revenue_change_pct": revenue_change * 100,
        "cost_reduction_pct": cost_reduction * 100,
        "revenue": new_revenue,
        "operating_cost": new_cost,
        "operating_profit": new_profit,
        "margin_pct": (
            100 * new_profit / new_revenue
            if new_revenue else np.nan
        ),
        "profit_improvement": new_profit - profit
    })

scenario_df = pd.DataFrame(results)

print("\nFINANCIAL SCENARIO ANALYSIS")
print(scenario_df.round(2).to_string(index=False))

scenario_df.to_csv(
    OUTPUT / "financial_scenarios.csv",
    index=False
)

# 2. Break-even analysis
required_cost_reduction = (
    max(0, cost - revenue) / cost * 100
    if cost else 0
)

required_revenue_growth = (
    max(0, cost - revenue) / revenue * 100
    if revenue else np.nan
)

break_even = pd.DataFrame([{
    "baseline_profit": profit,
    "required_cost_reduction_pct":
        required_cost_reduction,
    "required_revenue_growth_pct":
        required_revenue_growth
}])

print("\nBREAK-EVEN ANALYSIS")
print(break_even.round(2).to_string(index=False))

break_even.to_csv(
    OUTPUT / "break_even_analysis.csv",
    index=False
)

# 3. Workforce capacity optimisation
# Use latest month's operational conditions

optimisation_month = pd.Timestamp("2025-06-01")

current = df[df["month"] == optimisation_month]

print(f"\nOPTIMISATION SCENARIO MONTH: {optimisation_month:%Y-%m}")

segments = current.groupby(
    ["country", "business_unit"],
    as_index=False
).agg(
    capacity=("productive_capacity_hours", "sum"),
    demand=("required_hours", "sum")
)

segments["surplus"] = (
    segments["capacity"] - segments["demand"]
).clip(lower=0)

segments["shortage"] = (
    segments["demand"] - segments["capacity"]
).clip(lower=0)

donors = segments[
    segments["surplus"] > 0
].reset_index(drop=True)

receivers = segments[
    segments["shortage"] > 0
].reset_index(drop=True)

# Assumptions:
# Transfers only within the same business unit.
# Maximum 30% of donor surplus is transferable.
# Cross-country transfers have a 10% productivity loss.

TRANSFER_LIMIT = 0.30

routes = []

for i, donor in donors.iterrows():

    for j, receiver in receivers.iterrows():

        if donor["business_unit"] == receiver["business_unit"]:

            efficiency = (
                1.0 if donor["country"] == receiver["country"]
                else 0.90
            )

            routes.append({
                "donor": i,
                "receiver": j,
                "efficiency": efficiency
            })

allocations = []

if routes:

    # Maximise effective hours delivered
    objective = [
        -r["efficiency"] for r in routes
    ]

    A = []
    b = []

    # Donor capacity constraints
    for i, donor in donors.iterrows():

        A.append([
            1 if r["donor"] == i else 0
            for r in routes
        ])

        b.append(
            donor["surplus"] * TRANSFER_LIMIT
        )

    # Receiver demand constraints
    for j, receiver in receivers.iterrows():

        A.append([
            r["efficiency"]
            if r["receiver"] == j else 0
            for r in routes
        ])

        b.append(receiver["shortage"])

    solution = linprog(
        c=objective,
        A_ub=A,
        b_ub=b,
        bounds=(0, None),
        method="highs"
    )

    if not solution.success:
        raise RuntimeError(solution.message)

    for route, hours in zip(routes, solution.x):

        if hours > 0.01:

            donor = donors.iloc[route["donor"]]
            receiver = receivers.iloc[route["receiver"]]

            allocations.append({
                "from_country": donor["country"],
                "to_country": receiver["country"],
                "business_unit": donor["business_unit"],
                "transferred_hours": hours,
                "effective_hours":
                    hours * route["efficiency"]
            })

allocation_df = pd.DataFrame(
    allocations,
    columns=[
        "from_country",
        "to_country",
        "business_unit",
        "transferred_hours",
        "effective_hours"
    ]
)

allocation_df.to_csv(
    OUTPUT / "optimised_workforce_allocation.csv",
    index=False
)

# 4. Quantify potential operational impact

initial_gap = segments["shortage"].sum()

recovered_hours = allocation_df[
    "effective_hours"
].sum()

remaining_gap = max(
    0, initial_gap - recovered_hours
)

gap_reduction = (
    recovered_hours / initial_gap * 100
    if initial_gap else 0
)

print("\nOPTIMISED WORKFORCE ALLOCATION")
print(allocation_df.round(2).to_string(index=False))

print("\nOPTIMISATION IMPACT")
print(f"Initial capacity gap: {initial_gap:,.2f} hours")
print(f"Recovered hours: {recovered_hours:,.2f}")
print(f"Remaining gap: {remaining_gap:,.2f} hours")
print(f"Gap reduction: {gap_reduction:.2f}%")

pd.DataFrame([{
    "month": optimisation_month,
    "initial_capacity_gap": initial_gap,
    "recovered_hours": recovered_hours,
    "remaining_gap": remaining_gap,
    "gap_reduction_pct": gap_reduction
}]).to_csv(
    OUTPUT / "optimisation_impact.csv",
    index=False
)

# 5. Financial scenario visualisation

plt.figure(figsize=(10, 5))

plt.bar(
    scenario_df["scenario"],
    scenario_df["operating_profit"] / 1e6
)

plt.axhline(0, linewidth=1)
plt.ylabel("Operating Profit (SGD Millions)")
plt.title("Financial What-If Scenario Analysis")
plt.xticks(rotation=20)
plt.tight_layout()

plt.savefig(
    OUTPUT / "financial_scenario_analysis.png",
    dpi=200
)

plt.close()

# 6. Capacity optimisation visualisation

plt.figure(figsize=(7, 5))

plt.bar(
    ["Before Optimisation", "After Optimisation"],
    [initial_gap, remaining_gap]
)

plt.ylabel("Unfulfilled Capacity Hours")
plt.title("Potential Workforce Capacity Gap Reduction")
plt.tight_layout()

plt.savefig(
    OUTPUT / "capacity_optimisation.png",
    dpi=200
)

plt.close()

print("\nSUCCESS: Prescriptive analytics completed.")
