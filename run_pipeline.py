
import os
import keyring
from pathlib import Path
from datetime import datetime
import subprocess
import sys
import logging
import time

BASE = Path(__file__).resolve().parent
LOGS = BASE / "logs"
LOGS.mkdir(exist_ok=True)

log_file = LOGS / f"pipeline_{datetime.now():%Y%m%d_%H%M%S}.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler()
    ]
)

steps = [
    ("ETL Data Validation", "02_etl_pipeline.py"),
    ("Diagnostic Analytics", "07_diagnostic_analytics.py"),
    ("Predictive Analytics", "08_predictive_analytics.py"),
    ("Time-Series Forecasting", "09_time_series_forecasting.py"),
    ("Prescriptive Analytics", "10_prescriptive_analytics.py"),
    ("Automated Reporting", "11_automated_reporting.py"),
    ("AI Prompt Generation", "12_ai_executive_insights.py")
]

start_time = time.perf_counter()

logging.info("=" * 60)
logging.info("BUSINESS INTELLIGENCE PIPELINE STARTED")
logging.info("=" * 60)

completed = 0

try:

    # Retrieve stored database credentials
    password = keyring.get_password(
        "business_intelligence",
        "root"
    )

    if not password:
        raise RuntimeError(
            "Database credentials not found. "
            "Run setup_credentials.py first."
        )

    pipeline_env = os.environ.copy()
    pipeline_env["BI_DB_PASSWORD"] = password

    logging.info("Database credentials retrieved successfully.")

    # Validate required scripts
    for name, filename in steps:
        if not (BASE / filename).is_file():
            raise FileNotFoundError(filename)

    # Execute scripts sequentially
    for number, (name, filename) in enumerate(steps, 1):

        logging.info(
            f"STEP {number}/{len(steps)}: {name}"
        )

        step_start = time.perf_counter()

        subprocess.run(
            [sys.executable, str(BASE / filename)],
            cwd=BASE,
            env=pipeline_env,
            check=True
        )

        elapsed = time.perf_counter() - step_start

        completed += 1

        logging.info(
            f"SUCCESS: {name} | {elapsed:.2f} seconds"
        )

    total_time = time.perf_counter() - start_time

    logging.info("=" * 60)
    logging.info("PIPELINE COMPLETED SUCCESSFULLY")
    logging.info(f"Completed steps: {completed}/{len(steps)}")
    logging.info(f"Total runtime: {total_time:.2f} seconds")
    logging.info("Executive report and AI prompt generated.")
    logging.info("AI interpretation requires human review.")
    logging.info(f"Log file: {log_file}")
    logging.info("=" * 60)

except Exception as error:

    logging.exception(f"PIPELINE FAILED: {error}")

    logging.error(
        f"Completed steps: {completed}/{len(steps)}"
    )

    logging.error(
        "Pipeline stopped to prevent downstream "
        "processing of potentially invalid results."
    )

    sys.exit(1)
