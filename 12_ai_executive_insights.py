
from pathlib import Path
from datetime import datetime

BASE = Path(__file__).resolve().parent
REPORTS = BASE / "reports"

report_path = REPORTS / "executive_report.md"

if not report_path.exists():
    raise FileNotFoundError(
        "Run 11_automated_reporting.py first."
    )

report = report_path.read_text(encoding="utf-8")

prompt = f"""
ROLE:
Act as a senior business intelligence and strategic
workforce planning consultant.

OBJECTIVE:
Translate the supplied analytical results into
actionable executive recommendations.

GROUNDING RULES:
1. Use only the supplied business intelligence report.
2. Do not invent metrics, financial savings or findings.
3. Distinguish historical results from forecasts.
4. Distinguish simulated benefits from realised savings.
5. Do not interpret correlation as causation.
6. Acknowledge that the dataset is synthetic.
7. Clearly identify assumptions and uncertainties.
8. Do not recommend individual employee termination.
9. Cite the relevant report section for numerical claims.
10. Flag missing information instead of guessing.

REQUIRED OUTPUT:

1. Executive Summary
   Summarise the most important business findings.

2. Financial Performance
   Identify profitability challenges and priority segments.

3. Workforce and Operational Performance
   Explain capacity imbalances and resource allocation
   opportunities.

4. Predictive and Forecasting Insights
   Explain model performance, future risks and limitations.

5. Strategic Recommendations
   Provide five prioritised recommendations with
   supporting evidence and expected business impact.

6. Implementation Roadmap
   Organise actions into 30-day, 60-day and 90-day phases.
   Suggest responsible business functions and KPIs.

7. Risk and Governance
   Explain data, modelling and implementation limitations.

8. Executive Decision Required
   Identify decisions requiring management approval.

SOURCE REPORT:

{report}
"""

prompt_path = REPORTS / "ai_executive_prompt.txt"

prompt_path.write_text(
    prompt,
    encoding="utf-8"
)

print("SUCCESS: AI executive prompt generated.")
print("Generated:", datetime.now().strftime("%Y-%m-%d %H:%M"))
print("Prompt saved to:", prompt_path)
print("\nNext action: Submit the generated prompt to ChatGPT.")
