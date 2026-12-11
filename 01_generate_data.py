
import pandas as pd
import numpy as np
from pathlib import Path

# =====================================================
# 1. CONFIGURATION
# =====================================================

SEED = 42
rng = np.random.default_rng(SEED)

BASE = Path(__file__).resolve().parent
DATA = BASE / "data"
DOCS = BASE / "docs"

DATA.mkdir(exist_ok=True)
DOCS.mkdir(exist_ok=True)

months = pd.date_range("2022-01-01", "2025-12-01", freq="MS")

countries = [
    "Singapore", "India", "Malaysia",
    "Australia", "Philippines"
]

units = [
    "Technology Consulting",
    "Business Process Services",
    "Data & Analytics",
    "Cloud Services",
    "Digital Transformation"
]

salary_base = {
    "Singapore": 6500,
    "India": 2200,
    "Malaysia": 3200,
    "Australia": 8000,
    "Philippines": 2400
}

rate_base = {
    "Technology Consulting": 125,
    "Business Process Services": 65,
    "Data & Analytics": 115,
    "Cloud Services": 120,
    "Digital Transformation": 135
}

# =====================================================
# 2. EMPLOYEE MASTER DATA
# =====================================================

n_employees = 1000

employees = pd.DataFrame({
    "employee_id": [
        f"E{i:04d}" for i in range(1, n_employees + 1)
    ],
    "country": rng.choice(
        countries, n_employees,
        p=[0.20, 0.35, 0.15, 0.15, 0.15]
    ),
    "business_unit": rng.choice(units, n_employees),
    "job_level": rng.choice(
        ["Analyst", "Consultant", "Senior Consultant", "Manager"],
        n_employees,
        p=[0.35, 0.35, 0.20, 0.10]
    )
})

level_factor = {
    "Analyst": 0.75,
    "Consultant": 1.00,
    "Senior Consultant": 1.45,
    "Manager": 1.90
}

employees["base_monthly_salary_sgd"] = (
    employees["country"].map(salary_base)
    * employees["job_level"].map(level_factor)
    * rng.uniform(0.85, 1.15, n_employees)
).round(2)

employees["experience_years"] = rng.integers(
    1, 16, n_employees
)

# =====================================================
# 3. CLIENT MASTER DATA
# =====================================================

clients = pd.DataFrame({
    "client_id": [f"C{i:03d}" for i in range(1, 101)],
    "industry": rng.choice([
        "Banking", "Retail", "Healthcare",
        "Manufacturing", "Technology", "Insurance"
    ], 100),
    "client_country": rng.choice(countries, 100),
    "client_segment": rng.choice(
        ["Enterprise", "Mid-Market", "SME"],
        100, p=[0.45, 0.35, 0.20]
    )
})

# =====================================================
# 4. PROJECT MASTER DATA
# =====================================================

project_records = []

for i in range(1, 251):

    unit = rng.choice(units)
    country = rng.choice(countries)

    # Staggered project start dates and durations
    start_index = int(rng.integers(0, 36))
    duration = int(rng.integers(6, 25))

    start_date = months[start_index]
    end_date = start_date + pd.DateOffset(
        months=duration - 1
    )

    project_records.append({
        "project_id": f"P{i:03d}",
        "client_id": rng.choice(clients["client_id"]),
        "business_unit": unit,
        "delivery_country": country,
        "start_date": start_date,
        "end_date": end_date,
        "billing_rate_sgd": round(
            rate_base[unit] * rng.uniform(0.80, 1.25), 2
        ),
        "monthly_required_hours": int(
            rng.integers(500, 2600)
        ),
        "sla_target_hours": int(
            rng.choice([8, 12, 24, 48])
        )
    })

projects = pd.DataFrame(project_records)

# =====================================================
# 5. WORKFORCE CAPACITY AND PROJECT ALLOCATION
# =====================================================

capacity_records = []
allocation_records = []
demand_records = []

country_utilisation = {
    "Singapore": 0.78,
    "India": 0.82,
    "Malaysia": 0.74,
    "Australia": 0.76,
    "Philippines": 0.80
}

for month_index, month in enumerate(months):

    year_index = month.year - 2022

    # Seasonal demand and gradual cost pressure
    seasonality = (
        1 + 0.10 * np.sin(
            2 * np.pi * (month.month - 1) / 12
        )
    )

    if month.month == 12:
        seasonality *= 0.88

    active_projects = projects[
        (projects["start_date"] <= month)
        & (projects["end_date"] >= month)
    ]

    demand = {}

    for p in active_projects.itertuples(index=False):

        required = round(
            p.monthly_required_hours
            * seasonality
            * (1 + 0.025 * year_index)
            * rng.uniform(0.85, 1.15), 2
        )

        demand[p.project_id] = required

        demand_records.append({
            "month": month,
            "project_id": p.project_id,
            "required_hours": required
        })

    # Randomise allocation order to avoid fixed priority
    shuffled = employees.iloc[
        rng.permutation(len(employees))
    ]

    for e in shuffled.itertuples(index=False):

        available = int(rng.integers(144, 177))
        leave = int(rng.choice(
            [0, 8, 16, 24, 40],
            p=[0.50, 0.20, 0.15, 0.10, 0.05]
        ))

        productive = available - leave

        labour_cost = round(
            e.base_monthly_salary_sgd
            * (1.045 ** year_index)
            * 1.18, 2
        )

        utilisation_target = np.clip(
            country_utilisation[e.country]
            - 0.018 * year_index
            + rng.normal(0, 0.09),
            0.35, 0.95
        )

        potential_billable = round(
            productive * utilisation_target, 2
        )

        candidates = active_projects[
            (active_projects["business_unit"] == e.business_unit)
            & (active_projects["delivery_country"] == e.country)
        ]

        remaining = potential_billable
        billable = 0.0

        # Allocate hours only to matching active projects
        if not candidates.empty:

            candidates = candidates.iloc[
                rng.permutation(len(candidates))
            ]

            for p in candidates.itertuples(index=False):

                hours = round(
                    min(remaining, demand[p.project_id]), 2
                )

                if hours <= 0:
                    continue

                revenue = round(
                    hours * p.billing_rate_sgd, 2
                )

                direct_cost = round(
                    labour_cost * hours / productive, 2
                )

                allocation_records.append({
                    "month": month,
                    "employee_id": e.employee_id,
                    "project_id": p.project_id,
                    "billable_hours": hours,
                    "revenue_sgd": revenue,
                    "direct_labour_cost_sgd": direct_cost
                })

                demand[p.project_id] = round(
                    demand[p.project_id] - hours, 2
                )

                billable += hours
                remaining = round(remaining - hours, 2)

                if remaining <= 0:
                    break

        capacity_records.append({
            "month": month,
            "employee_id": e.employee_id,
            "available_hours": available,
            "leave_hours": leave,
            "productive_capacity_hours": productive,
            "billable_hours": round(billable, 2),
            "non_billable_hours": round(
                productive - billable, 2
            ),
            "labour_cost_sgd": labour_cost
        })

capacity = pd.DataFrame(capacity_records)
allocations = pd.DataFrame(allocation_records)
project_demand = pd.DataFrame(demand_records)

# =====================================================
# 6. PROJECT PERFORMANCE AND PROFITABILITY
# =====================================================

project_actuals = allocations.groupby(
    ["month", "project_id"], as_index=False
).agg(
    delivered_hours=("billable_hours", "sum"),
    revenue_sgd=("revenue_sgd", "sum"),
    direct_labour_cost_sgd=("direct_labour_cost_sgd", "sum")
)

project_performance = project_demand.merge(
    project_actuals,
    on=["month", "project_id"],
    how="left"
).fillna(0)

project_performance = project_performance.merge(
    projects[[
        "project_id", "business_unit",
        "delivery_country", "billing_rate_sgd"
    ]],
    on="project_id",
    validate="many_to_one"
)

project_performance["capacity_gap_hours"] = (
    project_performance["required_hours"]
    - project_performance["delivered_hours"]
).round(2)

project_performance["other_project_cost_sgd"] = (
    project_performance["revenue_sgd"]
    * rng.uniform(0.05, 0.14, len(project_performance))
    + rng.uniform(500, 1500, len(project_performance))
).round(2)

project_performance["project_profit_sgd"] = (
    project_performance["revenue_sgd"]
    - project_performance["direct_labour_cost_sgd"]
    - project_performance["other_project_cost_sgd"]
).round(2)

# =====================================================
# 7. SERVICE OPERATIONS AND SLA PERFORMANCE
# =====================================================

ticket_records = []
ticket_id = 1

project_sla = projects.set_index(
    "project_id"
)["sla_target_hours"].to_dict()

for p in project_performance.itertuples(index=False):

    shortage_ratio = (
        p.capacity_gap_hours / p.required_hours
    )

    ticket_count = int(rng.integers(3, 10))

    for _ in range(ticket_count):

        target = project_sla[p.project_id]

        # Deliberately simulated relationship:
        # Capacity shortages increase resolution time.
        resolution = round(
            target
            * rng.lognormal(-0.65, 0.55)
            * (1 + 1.8 * shortage_ratio), 2
        )

        ticket_records.append({
            "ticket_id": f"T{ticket_id:06d}",
            "month": p.month,
            "project_id": p.project_id,
            "priority": rng.choice(
                ["Low", "Medium", "High", "Critical"],
                p=[0.25, 0.45, 0.25, 0.05]
            ),
            "resolution_hours": resolution,
            "sla_target_hours": target,
            "sla_met": int(resolution <= target)
        })

        ticket_id += 1

tickets = pd.DataFrame(ticket_records)

# =====================================================
# 8. MONTHLY FINANCIAL PERFORMANCE
# =====================================================

keys = ["month", "business_unit", "country"]

workforce_detail = capacity.merge(
    employees[["employee_id", "business_unit", "country"]],
    on="employee_id",
    validate="many_to_one"
)

workforce_summary = workforce_detail.groupby(
    keys, as_index=False
).agg(
    headcount=("employee_id", "nunique"),
    available_hours=("available_hours", "sum"),
    productive_capacity_hours=(
        "productive_capacity_hours", "sum"
    ),
    billable_hours=("billable_hours", "sum"),
    labour_cost_sgd=("labour_cost_sgd", "sum")
)

project_summary = (
    project_performance
    .rename(columns={"delivery_country": "country"})
    .groupby(keys, as_index=False)
    .agg(
        revenue_sgd=("revenue_sgd", "sum"),
        required_hours=("required_hours", "sum"),
        capacity_gap_hours=("capacity_gap_hours", "sum"),
        direct_labour_cost_sgd=(
            "direct_labour_cost_sgd", "sum"
        ),
        other_project_cost_sgd=(
            "other_project_cost_sgd", "sum"
        )
    )
)

finance = workforce_summary.merge(
    project_summary,
    on=keys,
    how="outer"
).fillna(0)

finance["unallocated_labour_cost_sgd"] = (
    finance["labour_cost_sgd"]
    - finance["direct_labour_cost_sgd"]
).round(2)

finance["corporate_overhead_sgd"] = (
    finance["labour_cost_sgd"]
    * rng.uniform(0.10, 0.16, len(finance))
    * (1.03 ** (finance["month"].dt.year - 2022))
).round(2)

# Direct labour is already included in total labour.
# Do not count it twice.
finance["operating_cost_sgd"] = (
    finance["labour_cost_sgd"]
    + finance["other_project_cost_sgd"]
    + finance["corporate_overhead_sgd"]
).round(2)

finance["operating_profit_sgd"] = (
    finance["revenue_sgd"]
    - finance["operating_cost_sgd"]
).round(2)

# =====================================================
# 9. BUDGET DATA
# =====================================================

# Budgets use planned capacity, target utilisation,
# and standard rates rather than actual revenue.

budgets = finance[keys].copy()

budgets["budget_revenue_sgd"] = (
    finance["headcount"]
    * 160
    * 0.78
    * finance["business_unit"].map(rate_base)
    * rng.uniform(0.95, 1.05, len(finance))
).round(2)

planned_salary = (
    finance["country"].map(salary_base)
    * 1.18
    * 1.08
    * (1.04 ** (finance["month"].dt.year - 2022))
)

budgets["budget_cost_sgd"] = (
    finance["headcount"]
    * planned_salary
    * 1.20
).round(2)

budgets["budget_profit_sgd"] = (
    budgets["budget_revenue_sgd"]
    - budgets["budget_cost_sgd"]
).round(2)

# =====================================================
# 10. CALENDAR AND POWER BI REPORTING TABLE
# =====================================================

calendar = pd.DataFrame({
    "date": pd.date_range("2022-01-01", "2025-12-31")
})

calendar["year"] = calendar["date"].dt.year
calendar["month_number"] = calendar["date"].dt.month
calendar["month_name"] = calendar["date"].dt.month_name()
calendar["quarter"] = calendar["date"].dt.quarter
calendar["year_month"] = calendar["date"].dt.strftime("%Y-%m")

ticket_summary = (
    tickets.merge(
        projects[[
            "project_id", "business_unit", "delivery_country"
        ]],
        on="project_id",
        validate="many_to_one"
    )
    .rename(columns={"delivery_country": "country"})
    .groupby(keys, as_index=False)
    .agg(
        total_tickets=("ticket_id", "count"),
        sla_met_tickets=("sla_met", "sum")
    )
)

business_performance = (
    finance.merge(budgets, on=keys, validate="one_to_one")
    .merge(
        ticket_summary,
        on=keys,
        how="left",
        validate="one_to_one"
    )
)

business_performance[
    ["total_tickets", "sla_met_tickets"]
] = business_performance[
    ["total_tickets", "sla_met_tickets"]
].fillna(0).astype(int)

# =====================================================
# 11. AUTOMATED DATA VALIDATION
# =====================================================

checks = {
    "Unique employee IDs":
        employees["employee_id"].is_unique,

    "Unique project IDs":
        projects["project_id"].is_unique,

    "Unique client IDs":
        clients["client_id"].is_unique,

    "Unique ticket IDs":
        tickets["ticket_id"].is_unique,

    "Valid project-client relationships":
        projects["client_id"].isin(clients["client_id"]).all(),

    "Valid allocation-employee relationships":
        allocations["employee_id"].isin(
            employees["employee_id"]
        ).all(),

    "Valid allocation-project relationships":
        allocations["project_id"].isin(
            projects["project_id"]
        ).all(),

    "Valid ticket-project relationships":
        tickets["project_id"].isin(
            projects["project_id"]
        ).all(),

    "No duplicate employee-month records":
        not capacity.duplicated(
            ["month", "employee_id"]
        ).any(),

    "Billable hours within productive capacity":
        (
            capacity["billable_hours"]
            <= capacity["productive_capacity_hours"] + 0.01
        ).all(),

    "No negative capacity gaps":
        (
            project_performance["capacity_gap_hours"] >= -0.01
        ).all(),

    "Allocated hours reconcile":
        np.isclose(
            allocations["billable_hours"].sum(),
            capacity["billable_hours"].sum(),
            atol=0.01, rtol=0
        ),

    "Revenue reconciles":
        np.isclose(
            allocations["revenue_sgd"].sum(),
            finance["revenue_sgd"].sum(),
            atol=0.01, rtol=0
        ),

    "Labour costs reconcile":
        np.isclose(
            capacity["labour_cost_sgd"].sum(),
            finance["labour_cost_sgd"].sum(),
            atol=0.01, rtol=0
        ),

    "Operating profit reconciles":
        np.allclose(
            finance["operating_profit_sgd"],
            finance["revenue_sgd"]
            - finance["operating_cost_sgd"],
            atol=0.01, rtol=0
        ),

    "No duplicate reporting keys":
        not business_performance.duplicated(keys).any(),

    "No missing reporting values":
        not business_performance.isna().any().any()
}

validation = pd.DataFrame({
    "validation_check": list(checks.keys()),
    "status": [
        "PASS" if result else "FAIL"
        for result in checks.values()
    ]
})

print("\nDATA VALIDATION RESULTS")
print(validation.to_string(index=False))

validation.to_csv(
    DOCS / "validation_results.csv", index=False
)

if not all(checks.values()):
    raise ValueError(
        "Validation failed. Review validation_results.csv."
    )

# =====================================================
# 12. EXPORT DATASETS
# =====================================================

datasets = {
    "employees": employees,
    "clients": clients,
    "projects": projects,
    "workforce_capacity": capacity,
    "project_allocations": allocations,
    "project_performance": project_performance,
    "service_tickets": tickets,
    "finance": finance,
    "budgets": budgets,
    "calendar": calendar,
    "business_performance": business_performance
}

print("\nGENERATED DATASETS")

for name, df in datasets.items():

    df.to_csv(DATA / f"{name}.csv", index=False)

    print(f"{name}.csv: {len(df):,} rows")

# =====================================================
# 13. DOCUMENT SIMULATION ASSUMPTIONS
# =====================================================

assumptions = """
# Synthetic Enterprise Dataset

Random seed: 42
Period: January 2022 to December 2025
Currency: SGD
Organisation: Fictional APAC professional services company

## Assumptions

- Workforce headcount is constant across the study period.
- Salaries vary by country, seniority and random noise.
- Labour costs include an 18% employer cost assumption.
- Annual salary inflation is simulated at 4.5%.
- Project demand includes seasonality and random variation.
- Employees are allocated to active projects within their
  business unit and delivery country.
- Revenue is recognised from delivered billable hours.
- Project direct labour costs are allocated proportionally
  to productive hours.
- Total operating costs include all workforce costs,
  project expenses and corporate overhead.
- Direct labour costs are not counted twice.
- Capacity shortages deliberately influence SLA performance.
- Budgets use standard planning assumptions.
- Budget figures are illustrative, not actual approved budgets.
- All generated tickets represent resolved tickets.
- Utilisation targets gradually decline over the period.

## Limitations

- All records and financial results are synthetic.
- Simulated relationships do not establish real-world causality.
- Salary assumptions are not verified market benchmarks.
- No employee hiring or attrition is modelled.
- Allocation is a baseline heuristic, not an optimised solution.
- No actual company or confidential information is used.
- Data quality exceptions will be introduced separately
  during ETL testing to preserve the validated baseline.
"""

(DOCS / "dataset_assumptions.md").write_text(
    assumptions, encoding="utf-8"
)

print("\nBUSINESS PERFORMANCE SUMMARY")

print(
    "Total revenue: SGD",
    f"{finance['revenue_sgd'].sum():,.2f}"
)

print(
    "Total operating cost: SGD",
    f"{finance['operating_cost_sgd'].sum():,.2f}"
)

print(
    "Total operating profit: SGD",
    f"{finance['operating_profit_sgd'].sum():,.2f}"
)

print(
    "Billable utilisation:",
    f"{capacity['billable_hours'].sum() / capacity['available_hours'].sum():.2%}"
)

print(
    "SLA compliance:",
    f"{tickets['sla_met'].mean():.2%}"
)

print("\nSUCCESS: All validation checks passed.")
print("Dataset location:", DATA)
