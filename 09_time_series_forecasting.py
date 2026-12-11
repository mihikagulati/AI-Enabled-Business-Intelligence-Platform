
from pathlib import Path
from getpass import getpass

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from sqlalchemy import create_engine, URL
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from sklearn.metrics import mean_absolute_error, mean_squared_error

OUTPUT = Path(__file__).resolve().parent / "outputs"
OUTPUT.mkdir(exist_ok=True)

from db_connection import get_engine

engine = get_engine()

df = pd.read_sql(
    "SELECT * FROM vw_monthly_performance ORDER BY month",
    engine
)

engine.dispose()

df["month"] = pd.to_datetime(df["month"])

df = df.set_index("month").sort_index()
df.index = df.index.to_period("M").to_timestamp()
df = df.asfreq("MS")

metrics = {
    "revenue": "Revenue",
    "required_hours": "Workforce Demand",
    "operating_profit": "Operating Profit"
}

HORIZON = 6

all_results = []
all_forecasts = []

def forecast(series, method, horizon):

    if method == "Naive":
        return np.repeat(series.iloc[-1], horizon)

    if method == "Seasonal Naive":
        return np.resize(
            series.iloc[-12:].values, horizon
        )

    model = ExponentialSmoothing(
        series,
        trend="add",
        damped_trend=True,
        seasonal="add",
        seasonal_periods=12,
        initialization_method="estimated"
    ).fit(optimized=True)

    return np.asarray(model.forecast(horizon))


for column, label in metrics.items():

    series = df[column].astype(float)

    if series.isna().any():
        raise ValueError(
            f"Missing monthly observations: {column}"
        )

    # Three chronological six-month validation windows
    methods = [
        "Naive",
        "Seasonal Naive",
        "Holt-Winters"
    ]

    comparison = []

    for method in methods:

        actual_values = []
        predicted_values = []

        for end in [len(series)-12,
                    len(series)-6,
                    len(series)]:

            train = series.iloc[:end-HORIZON]
            test = series.iloc[end-HORIZON:end]

            pred = forecast(
                train, method, HORIZON
            )

            if column != "operating_profit":
                pred = np.maximum(pred, 0)

            actual_values.extend(test.values)
            predicted_values.extend(pred)

        mae = mean_absolute_error(
            actual_values, predicted_values
        )

        rmse = np.sqrt(mean_squared_error(
            actual_values, predicted_values
        ))

        comparison.append({
            "metric": label,
            "model": method,
            "MAE": mae,
            "RMSE": rmse
        })

    comparison_df = pd.DataFrame(
        comparison
    ).sort_values("MAE")

    all_results.extend(comparison)

    best_method = comparison_df.iloc[0]["model"]

    print(f"\n{label.upper()} MODEL COMPARISON")
    print(comparison_df.round(2).to_string(index=False))
    print("Selected model:", best_method)

    # Refit selected method on complete history
    future = forecast(
        series, best_method, HORIZON
    )

    if column != "operating_profit":
        future = np.maximum(future, 0)

    future_dates = pd.date_range(
        series.index[-1] + pd.offsets.MonthBegin(1),
        periods=HORIZON,
        freq="MS"
    )

    future_df = pd.DataFrame({
        "month": future_dates,
        "metric": label,
        "forecast": future,
        "model": best_method
    })

    all_forecasts.append(future_df)

    print("\nSIX-MONTH FORECAST")
    print(future_df.round(2).to_string(index=False))

    # Historical performance and future forecast
    plt.figure(figsize=(11, 5))

    plt.plot(
        series.index,
        series.values,
        label="Historical actuals"
    )

    plt.plot(
        future_dates,
        future,
        marker="o",
        linestyle="--",
        label="Forecast"
    )

    plt.axvline(
        series.index[-1],
        linestyle=":",
        label="Forecast start"
    )

    plt.title(f"Six-Month {label} Forecast")

    plt.ylabel(
        "Hours" if column == "required_hours"
        else "SGD"
    )

    plt.legend()
    plt.grid(alpha=0.2)
    plt.tight_layout()

    plt.savefig(
        OUTPUT / f"forecast_{column}.png",
        dpi=200
    )

    plt.close()

pd.DataFrame(all_results).to_csv(
    OUTPUT / "forecast_model_comparison.csv",
    index=False
)

pd.concat(all_forecasts, ignore_index=True).to_csv(
    OUTPUT / "six_month_forecasts.csv",
    index=False
)

print("\nSUCCESS: Time-series forecasting completed.")
