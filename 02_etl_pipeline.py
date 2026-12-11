
import pandas as pd
from pathlib import Path
from sqlalchemy import text, inspect
from db_connection import get_engine
import logging

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

logging.basicConfig(
    filename=BASE_DIR / "etl_pipeline.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

engine = get_engine()

expected_tables = {
    "employees": 1000,
    "clients": 100,
    "projects": 250,
    "workforce_capacity": 48000,
    "project_allocations": 32690,
    "project_performance": 3557,
    "service_tickets": 21416,
    "finance": 1200,
    "budgets": 1200,
    "calendar": 1461,
    "business_performance": 1200
}

try:
    datasets = {}

    print("\nEXTRACTING AND VALIDATING DATA\n")

    for table, expected_rows in expected_tables.items():

        file_path = DATA_DIR / f"{table}.csv"

        if not file_path.is_file():
            raise FileNotFoundError(file_path)

        df = pd.read_csv(file_path)

        df.columns = df.columns.str.strip().str.lower()

        if len(df) != expected_rows:
            raise ValueError(f"{table}: Unexpected row count")

        for col in df.columns:
            if col == "month" or col == "date" or col.endswith("_date"):
                df[col] = pd.to_datetime(
                    df[col], errors="raise"
                )

        if df.duplicated().any():
            raise ValueError(f"{table}: Duplicate rows detected")

        datasets[table] = df

        print(f"{table}: Source validation passed")
        logging.info(f"{table}: Source validation passed")

    print("\nVALIDATING EXISTING MYSQL TABLES\n")

    existing_tables = set(inspect(engine).get_table_names())

    for table, df in datasets.items():

        if table not in existing_tables:
            raise ValueError(
                f"{table}: Missing database table. "
                "Database setup required."
            )

        with engine.connect() as conn:

            count = conn.execute(
                text(f"SELECT COUNT(*) FROM `{table}`")
            ).scalar()

            if count != len(df):
                raise ValueError(
                    f"{table}: Row count mismatch. "
                    f"Source={len(df)}, Database={count}"
                )

            db_df = pd.read_sql(
                text(f"SELECT * FROM `{table}`"),
                conn
            )

        if set(df.columns) != set(db_df.columns):
            raise ValueError(
                f"{table}: Column mismatch"
            )

        db_df = db_df[df.columns]

        for col in df.columns:
            if col == "month" or col == "date" or col.endswith("_date"):
                db_df[col] = pd.to_datetime(
                    db_df[col], errors="raise"
                )

        source_sorted = df.sort_values(
            by=list(df.columns)
        ).reset_index(drop=True)

        database_sorted = db_df.sort_values(
            by=list(df.columns)
        ).reset_index(drop=True)

        pd.testing.assert_frame_equal(
            source_sorted,
            database_sorted,
            check_dtype=False,
            check_exact=False,
            rtol=1e-9,
            atol=1e-8
        )

        print(
            f"{table}: {count:,} rows verified "
            "- Reload skipped"
        )

        logging.info(
            f"{table}: Source and database reconciled"
        )

    print("\nETL VALIDATION COMPLETED SUCCESSFULLY")
    print(f"Total tables: {len(datasets)}")
    print(
        f"Total rows verified: "
        f"{sum(len(df) for df in datasets.values()):,}"
    )
    print("Existing database constraints preserved.")

except Exception as e:

    logging.exception("ETL validation failed")
    print(f"\nETL FAILED: {e}")
    raise

finally:
    engine.dispose()
