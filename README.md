# Task 3: Deep-Dive Analysis and Interactive Dashboarding

This project completes Task 3 from the internship PDF using the cleaned sales transaction dataset from Tasks 1 and 2.

## Task Objective

Answer a complex business problem by:

- defining 3-5 core KPIs with formulas and business rationale
- performing a deep-dive analysis
- building a functional interactive dashboard

## Deep-Dive Selected

**Customer segmentation analysis**

The dashboard and report analyze which customer groups generate the most realized sales and which groups need retention or recovery action because of returns and cancellations.

## Files

- `data/cleaned_sales_transactions.csv` - cleaned dataset used for Task 3
- `run_task3_analysis.py` - Python script that creates the segmentation and dashboard data
- `output/kpi_definitions.md` - core KPI definitions, formulas, values, and business rationale
- `output/deep_dive_report.md` - customer segmentation deep-dive report
- `output/customer_segments.csv` - customer-level segmentation table
- `output/enriched_transactions.csv` - transaction data enriched with segment labels
- `output/segment_summary.csv` - segment-level performance summary
- `dashboard/index.html` - interactive dashboard homepage
- `dashboard/styles.css` - dashboard styling
- `dashboard/app.js` - dashboard interactivity
- `dashboard/data/dashboard_data.js` - generated dashboard data

## How To Run The Analysis

From the main project folder:

```powershell
& "C:\Users\kashy\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" "task3_deep_dive_interactive_dashboard\run_task3_analysis.py"
```

## How To Open The Dashboard

Open this file in a browser:

```text
task3_deep_dive_interactive_dashboard\dashboard\index.html
```

The dashboard works without installing any extra frontend packages.

## GitHub Pages Live Dashboard

After uploading this project to GitHub, enable GitHub Pages for the repository and choose the `dashboard` folder if available, or move the dashboard files to the repository root for publishing.

Suggested repository name:

```text
task3-interactive-dashboard
```

Expected live URL after GitHub Pages is enabled:

```text
https://rahul2472-star.github.io/task3-interactive-dashboard/
```

## Submission Checklist

- GitHub: upload this full project folder.
- GitHub: include the deep-dive report and dashboard files.
- Dashboard: publish the dashboard using GitHub Pages and copy the live dashboard URL.
- LinkedIn: record a 5-7 minute demo of the interactive dashboard and key findings.
