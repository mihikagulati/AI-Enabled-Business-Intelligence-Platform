
from pathlib import Path
from getpass import getpass

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sqlalchemy import create_engine, URL
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor
)
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)
from sklearn.inspection import permutation_importance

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

keys = ["country", "business_unit"]

df = df.sort_values(keys + ["month"])

# Feature engineering using historical information
group = df.groupby(keys)

df["demand_lag_1"] = group["required_hours"].shift(1)
df["demand_lag_3"] = group["required_hours"].shift(3)

df["demand_rolling_3"] = group[
    "required_hours"
].transform(lambda x: x.rolling(3).mean())

df["target_month"] = group["month"].shift(-1)

df["next_month_demand"] = group[
    "required_hours"
].shift(-1)

df["month_sin"] = np.sin(
    2 * np.pi * df["target_month"].dt.month / 12
)

df["month_cos"] = np.cos(
    2 * np.pi * df["target_month"].dt.month / 12
)

df = df.dropna(subset=[
    "demand_lag_1",
    "demand_lag_3",
    "demand_rolling_3",
    "next_month_demand",
    "target_month"
]).copy()

features = [
    "required_hours",
    "demand_lag_1",
    "demand_lag_3",
    "demand_rolling_3",
    "billable_hours",
    "capacity_gap_hours",
    "productive_capacity_hours",
    "month_sin",
    "month_cos",
    "country",
    "business_unit"
]

X = pd.get_dummies(
    df[features],
    columns=["country", "business_unit"],
    dtype=int
)

y = df["next_month_demand"]

# Chronological split based on prediction target date
train_mask = df["target_month"] < "2025-01-01"
test_mask = df["target_month"] >= "2025-01-01"

X_train = X.loc[train_mask]
X_test = X.loc[test_mask]

y_train = y.loc[train_mask]
y_test = y.loc[test_mask]

print("\nTRAINING RECORDS:", len(X_train))
print("TEST RECORDS:", len(X_test))

models = {
    "Linear Regression": LinearRegression(),

    "Random Forest": RandomForestRegressor(
        n_estimators=150,
        max_depth=8,
        random_state=42
    ),

    "Gradient Boosting": GradientBoostingRegressor(
        n_estimators=150,
        max_depth=3,
        learning_rate=0.05,
        random_state=42
    )
}

results = []
predictions = {}
fitted_models = {}

def evaluate(name, pred):

    pred = np.maximum(pred, 0)

    results.append({
        "model": name,
        "MAE": mean_absolute_error(y_test, pred),
        "RMSE": np.sqrt(
            mean_squared_error(y_test, pred)
        ),
        "R2": r2_score(y_test, pred)
    })

    predictions[name] = pred

# Baseline: next month equals current month
evaluate(
    "Naive Baseline",
    X_test["required_hours"].values
)

for name, model in models.items():

    model.fit(X_train, y_train)

    pred = model.predict(X_test)

    evaluate(name, pred)

    fitted_models[name] = model

results_df = pd.DataFrame(results).sort_values("MAE")

print("\nMODEL COMPARISON")
print(results_df.round(3).to_string(index=False))

results_df.to_csv(
    OUTPUT / "predictive_model_comparison.csv",
    index=False
)

best_name = results_df.iloc[0]["model"]

print("\nLOWEST TEST MAE:", best_name)

# Explainability for best-performing ML model
best_ml_name = results_df[
    results_df["model"] != "Naive Baseline"
].iloc[0]["model"]

importance = permutation_importance(
    fitted_models[best_ml_name],
    X_test,
    y_test,
    n_repeats=5,
    random_state=42,
    scoring="neg_mean_absolute_error"
)

importance_df = pd.DataFrame({
    "feature": X_test.columns,
    "importance": importance.importances_mean
}).sort_values("importance", ascending=False)

print("\nTOP 10 PREDICTIVE FEATURES")
print(importance_df.head(10).to_string(index=False))

importance_df.to_csv(
    OUTPUT / "predictive_feature_importance.csv",
    index=False
)

# Save test predictions
test_results = df.loc[
    test_mask,
    ["target_month", "country", "business_unit"]
].copy()

test_results["actual_demand"] = y_test.values

for name, pred in predictions.items():
    test_results[name] = pred

test_results.to_csv(
    OUTPUT / "demand_predictions.csv",
    index=False
)

# Monthly actual vs predicted demand
monthly = test_results.groupby(
    "target_month"
)[["actual_demand", best_name]].sum()

plt.figure(figsize=(10, 5))

plt.plot(
    monthly.index,
    monthly["actual_demand"],
    marker="o",
    label="Actual demand"
)

plt.plot(
    monthly.index,
    monthly[best_name],
    marker="s",
    linestyle="--",
    label=best_name
)

plt.ylabel("Required Project Hours")
plt.title("2025 Actual vs Predicted Workforce Demand")
plt.legend()
plt.grid(alpha=0.2)
plt.tight_layout()

plt.savefig(
    OUTPUT / "demand_prediction.png",
    dpi=200
)

plt.close()

print("\nSUCCESS: Predictive analytics completed.")
