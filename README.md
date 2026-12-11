# AI-Enabled Business Intelligence & Strategic Decision Support Platform

## Project Overview

An integrated business intelligence and strategic decision-support platform combining data engineering, SQL analytics, Power BI, statistical analysis, machine learning, time-series forecasting, mathematical optimisation, workflow automation and generative AI-assisted executive reporting.

The platform simulates a multinational professional services organisation to address financial performance, workforce utilisation, resource allocation, project profitability and strategic planning challenges.

## Business Objectives

- Monitor financial and operational performance.
- Identify loss-making business segments.
- Analyse workforce utilisation and capacity bottlenecks.
- Predict future workforce demand.
- Forecast revenue and operating profitability.
- Evaluate financial improvement scenarios.
- Optimise cross-country workforce allocation.
- Automate analytical reporting and support executive decisions.

## Technology Stack

| Technology | Application |
|---|---|
| Python | Data generation, ETL, analytics and automation |
| MySQL | Relational database and advanced SQL analytics |
| Power BI | Interactive business intelligence dashboards |
| Pandas and NumPy | Data processing and transformation |
| SciPy | Statistical testing and linear programming |
| Scikit-learn | Predictive modelling and feature importance |
| Statsmodels | Time-series forecasting |
| Matplotlib and Seaborn | Analytical visualisation |
| SQLAlchemy | Python–MySQL integration |
| Keyring | Credential management |
| Windows Task Scheduler | Scheduled pipeline execution |
| ChatGPT | Generative AI-assisted executive insights |

## Dataset

The project uses a synthetic business dataset covering 2022–2025.

| Dataset characteristic | Scale |
|---|---:|
| Total records | 112,074 |
| Database tables | 11 |
| Employees | 1,000 |
| Clients | 100 |
| Projects | 250 |
| Countries | 5 |
| Business units | 5 |
| Historical months | 48 |

## System Architecture

Synthetic Business Data → Python ETL → MySQL Database → SQL Reporting Views → Python Analytics → Automated Executive Reporting → Generative AI-Assisted Decision Support

Power BI provides an interactive reporting layer using the processed CSV datasets.

## Analytical Components

### 1. Data Engineering and SQL

- Synthetic relational data generation.
- Data extraction, transformation and initial database loading.
- Source-to-database reconciliation.
- Duplicate detection and schema validation.
- Primary and foreign key implementation.
- Advanced SQL joins, CTEs and window functions.
- Ranking, rolling averages and budget variance analysis.
- Reusable SQL reporting views.

### 2. Power BI Dashboards

Three interactive dashboard pages were developed:

- **Executive Overview:** Revenue, operating costs, profitability, utilisation, SLA compliance and budget performance.
- **Workforce & Operations:** Headcount, capacity gaps, demand fulfilment and operational performance.
- **Project Profitability & Resource Allocation:** Project margins, industry revenue, delivery-country performance and workforce allocation.

### 3. Diagnostic and Statistical Analytics

- Correlation analysis.
- Spearman correlation testing.
- Kruskal-Wallis hypothesis testing.
- Loss-making segment identification.
- Workforce capacity bottleneck analysis.

A strong positive association between utilisation and operating profitability was observed, with a Spearman correlation coefficient of 0.9597. This relationship does not establish causation.

### 4. Predictive Analytics

Next-month workforce demand was evaluated using chronological training and testing periods.

| Model | MAE (hours) | R² |
|---|---:|---:|
| Naive Baseline | 711.81 | 0.903 |
| Linear Regression | 877.07 | 0.895 |
| Random Forest | 953.80 | 0.869 |
| Gradient Boosting | 995.39 | 0.855 |

The naive baseline achieved the lowest observed test error, demonstrating the importance of benchmarking machine learning models against simpler alternatives.

Permutation feature importance was used to examine predictive drivers for the best-performing trained machine learning model.

### 5. Time-Series Forecasting

Naive, seasonal naive and Holt-Winters forecasting methods were compared using rolling historical validation windows.

The January–June 2026 historical forecasting exercise produced the following estimates:

| Metric | Six-month forecast |
|---|---:|
| Revenue | SGD 26.80M |
| Operating profit | −SGD 18.06M |
| Workforce demand | 279,860.73 hours |

These are historical point forecasts rather than current business projections.

### 6. Prescriptive Analytics

Financial scenario modelling evaluated conservative, moderate, aggressive and downside assumptions.

| Scenario | Operating profit |
|---|---:|
| Baseline | −SGD 4.25M |
| Conservative | SGD 0.35M |
| Moderate | SGD 4.92M |
| Aggressive | SGD 12.29M |
| Downside | −SGD 8.73M |

The moderate scenario demonstrated a potential SGD 9.17M annual operating profit improvement under assumed 5% revenue growth and 5% cost reduction.

Linear programming was implemented to optimise cross-country workforce allocation under capacity, business unit compatibility and transfer effectiveness constraints.

| Optimisation metric | Result |
|---|---:|
| Initial capacity shortage | 32,317.39 hours |
| Potential effective hours recovered | 14,062.64 hours |
| Remaining shortage | 18,254.75 hours |
| Potential shortage reduction | 43.51% |

These results represent simulated opportunities, not realised business benefits.

### 7. Automated Analytics Pipeline

A seven-stage Python pipeline integrates:

1. ETL validation and reconciliation.
2. Diagnostic analytics.
3. Predictive analytics.
4. Time-series forecasting.
5. Prescriptive analytics.
6. Automated executive reporting.
7. AI prompt generation.

The pipeline incorporates centralised database authentication, credential retrieval, execution logging, runtime monitoring and exception handling.

Windows Task Scheduler was configured for daily execution.

The scheduled-task execution test successfully completed all seven stages in 36.95 seconds without manual intervention after initiation.

### 8. Generative AI-Assisted Decision Support

A structured, data-grounded prompt is automatically generated from analytical outputs.

ChatGPT is used through a human-in-the-loop workflow to produce:

- Executive summaries.
- Strategic recommendations.
- Financial and operational risk assessments.
- Prioritised management actions.
- A 30–60–90-day implementation roadmap.

AI inference and final recommendation review remain manual.

## Key Business Findings

| Business metric | Result |
|---|---:|
| Historical revenue | SGD 406.99M |
| Historical operating profit | SGD 49.03M |
| Historical operating margin | 12.05% |
| Billable utilisation | 46.82% |
| Latest annual operating loss | SGD 4.25M |
| Simulated profit improvement | SGD 9.17M |
| Simulated capacity shortage reduction | 43.51% |

## Project Structure

```text
Business_Intelligence_Platform/
├── data/
├── docs/
├── outputs/
├── reports/
├── logs/
├── 01_generate_data.py
├── 02_etl_pipeline.py
├── 03_sql_validation.sql
├── 04_relational_constraints.sql
├── 04a_fix_data_types.sql
├── 05_advanced_sql_analytics.sql
├── 06_reporting_views.sql
├── 07_capacity_validation.sql
├── 07_diagnostic_analytics.py
├── 08_predictive_analytics.py
├── 09_time_series_forecasting.py
├── 10_prescriptive_analytics.py
├── 11_automated_reporting.py
├── 12_ai_executive_insights.py
├── db_connection.py
├── setup_credentials.py
├── run_pipeline.py
├── Business_Performance.pbix
└── README.md
```

## Pipeline Execution

The following commands assume the required Python dependencies, synthetic datasets, MySQL tables, relational constraints and reporting views have already been configured.

Configure local database credentials:

```bash
python setup_credentials.py
```

Execute the integrated pipeline:

```bash
python run_pipeline.py
```

The pipeline validates the existing database and generates analytical outputs, executive reports, AI prompts and execution logs.

## Governance and Limitations

- All data is synthetic.
- Statistical associations do not establish causation.
- Predictive models require further independent validation.
- Forecasts contain uncertainty.
- Financial and workforce optimisation results are hypothetical.
- Recurring ETL execution validates existing data rather than ingesting new transactions.
- Power BI refresh and generative AI inference remain manual.
- Production deployment requires additional security, scalability and model governance controls.

## Conclusion

This project demonstrates how data engineering, business intelligence, advanced analytics, mathematical optimisation, automation and generative AI-assisted interpretation can be integrated into a unified strategic decision-support prototype.

Developed as a business analytics portfolio project.