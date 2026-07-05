from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
TASK2_DATA_PATH = PROJECT_ROOT / "task2_eda_business_intelligence" / "data" / "cleaned_sales_transactions.csv"
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
DASHBOARD_DIR = BASE_DIR / "dashboard"
DASHBOARD_DATA_DIR = DASHBOARD_DIR / "data"

LOCAL_DATA_PATH = DATA_DIR / "cleaned_sales_transactions.csv"
ENRICHED_DATA_PATH = OUTPUT_DIR / "enriched_transactions.csv"
CUSTOMER_SEGMENTS_PATH = OUTPUT_DIR / "customer_segments.csv"
SEGMENT_SUMMARY_PATH = OUTPUT_DIR / "segment_summary.csv"
KPI_DEFINITIONS_PATH = OUTPUT_DIR / "kpi_definitions.md"
DEEP_DIVE_REPORT_PATH = OUTPUT_DIR / "deep_dive_report.md"
DASHBOARD_DATA_JS_PATH = DASHBOARD_DATA_DIR / "dashboard_data.js"


def ensure_dirs() -> None:
    for path in (DATA_DIR, OUTPUT_DIR, DASHBOARD_DATA_DIR):
        path.mkdir(parents=True, exist_ok=True)


def money(value: float) -> str:
    return f"{value:,.2f}"


def pct(value: float) -> str:
    return f"{value * 100:.1f}%"


def markdown_table(headers: list[str], rows: list[list[object]]) -> str:
    def fmt(value: object) -> str:
        if pd.isna(value):
            return ""
        if isinstance(value, float):
            return f"{value:.2f}"
        return str(value)

    prepared = [[fmt(value) for value in row] for row in rows]
    widths = [len(header) for header in headers]
    for row in prepared:
        widths = [max(width, len(value)) for width, value in zip(widths, row)]

    header_line = "| " + " | ".join(header.ljust(width) for header, width in zip(headers, widths)) + " |"
    divider = "| " + " | ".join("-" * width for width in widths) + " |"
    body = ["| " + " | ".join(value.ljust(width) for value, width in zip(row, widths)) + " |" for row in prepared]
    return "\n".join([header_line, divider, *body])


def df_to_markdown(df: pd.DataFrame, max_rows: int | None = None) -> str:
    view = df.head(max_rows) if max_rows else df
    return markdown_table(list(view.columns), view.astype(object).values.tolist())


def clean_json_value(value: object) -> object:
    if isinstance(value, dict):
        return {key: clean_json_value(item) for key, item in value.items()}
    if isinstance(value, list):
        return [clean_json_value(item) for item in value]
    if pd.isna(value):
        return None
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        return float(value)
    if isinstance(value, np.bool_):
        return bool(value)
    if isinstance(value, pd.Timestamp):
        return value.strftime("%Y-%m-%d")
    return value


def load_dataset() -> pd.DataFrame:
    if TASK2_DATA_PATH.exists():
        df = pd.read_csv(TASK2_DATA_PATH)
        df.to_csv(LOCAL_DATA_PATH, index=False)
    elif LOCAL_DATA_PATH.exists():
        df = pd.read_csv(LOCAL_DATA_PATH)
    else:
        raise FileNotFoundError(f"Could not find cleaned dataset at {TASK2_DATA_PATH} or {LOCAL_DATA_PATH}.")

    df["order_date"] = pd.to_datetime(df["order_date"])
    df["order_month"] = df["order_date"].dt.to_period("M").astype(str)
    df["is_delivered"] = df["order_status"].eq("Delivered")
    df["is_returned"] = df["order_status"].eq("Returned")
    df["is_cancelled"] = df["order_status"].eq("Cancelled")
    df["realized_sales"] = np.where(df["is_delivered"], df["net_sales"], 0).round(2)
    df["unrealized_sales"] = np.where(~df["is_delivered"], df["net_sales"], 0).round(2)
    return df


def mode_or_unknown(values: pd.Series) -> str:
    mode = values.dropna().mode()
    return str(mode.iloc[0]) if len(mode) else "Unknown"


def build_customer_segments(df: pd.DataFrame) -> pd.DataFrame:
    latest_date = df["order_date"].max()
    customer = (
        df.groupby("customer_id")
        .agg(
            customer_name=("customer_name", mode_or_unknown),
            city=("city", mode_or_unknown),
            orders=("transaction_id", "count"),
            delivered_orders=("is_delivered", "sum"),
            returned_orders=("is_returned", "sum"),
            cancelled_orders=("is_cancelled", "sum"),
            booked_sales=("net_sales", "sum"),
            realized_sales=("realized_sales", "sum"),
            avg_order_value=("net_sales", "mean"),
            first_order_date=("order_date", "min"),
            last_order_date=("order_date", "max"),
            active_months=("order_month", "nunique"),
            categories_purchased=("product_category", "nunique"),
            primary_category=("product_category", mode_or_unknown),
        )
        .reset_index()
    )

    customer["recency_days"] = (latest_date - customer["last_order_date"]).dt.days
    customer["delivery_rate"] = customer["delivered_orders"] / customer["orders"]
    customer["return_cancel_rate"] = (customer["returned_orders"] + customer["cancelled_orders"]) / customer["orders"]
    customer["repeat_customer"] = customer["orders"] >= 2
    customer["estimated_lifetime_value"] = (customer["realized_sales"] * customer["active_months"]).round(2)

    median_orders = customer["orders"].median()
    median_sales = customer["realized_sales"].median()
    p75_sales = customer["realized_sales"].quantile(0.75)

    def segment(row: pd.Series) -> str:
        if row["realized_sales"] >= p75_sales and row["orders"] >= median_orders and row["return_cancel_rate"] <= 0.5:
            return "Champion Customers"
        if row["return_cancel_rate"] >= 0.5 or row["realized_sales"] == 0:
            return "At-Risk / Recovery"
        if row["orders"] >= median_orders and row["realized_sales"] >= median_sales:
            return "Loyal Multi-Buyers"
        return "Growth Prospects"

    customer["segment"] = customer.apply(segment, axis=1)
    customer = customer.sort_values(["segment", "realized_sales"], ascending=[True, False]).reset_index(drop=True)
    for col in ("booked_sales", "realized_sales", "avg_order_value", "delivery_rate", "return_cancel_rate", "estimated_lifetime_value"):
        customer[col] = customer[col].round(4)
    for col in ("first_order_date", "last_order_date"):
        customer[col] = customer[col].dt.strftime("%Y-%m-%d")
    return customer


def build_summaries(df: pd.DataFrame, customers: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    enriched = df.merge(customers[["customer_id", "segment"]], on="customer_id", how="left")

    segment_summary = (
        customers.groupby("segment")
        .agg(
            customers=("customer_id", "count"),
            total_orders=("orders", "sum"),
            realized_sales=("realized_sales", "sum"),
            avg_order_value=("avg_order_value", "mean"),
            avg_delivery_rate=("delivery_rate", "mean"),
            avg_return_cancel_rate=("return_cancel_rate", "mean"),
            avg_lifetime_value=("estimated_lifetime_value", "mean"),
        )
        .reset_index()
        .sort_values("realized_sales", ascending=False)
        .round(4)
    )
    segment_summary["sales_share"] = (segment_summary["realized_sales"] / segment_summary["realized_sales"].sum()).round(4)

    monthly_segment = (
        enriched.groupby(["order_month", "segment"])
        .agg(orders=("transaction_id", "count"), realized_sales=("realized_sales", "sum"), booked_sales=("net_sales", "sum"))
        .reset_index()
        .round(2)
    )

    category_segment = (
        enriched.groupby(["product_category", "segment"])
        .agg(orders=("transaction_id", "count"), realized_sales=("realized_sales", "sum"))
        .reset_index()
        .round(2)
    )

    kpi_summary = pd.DataFrame(
        [
            ["Realized Sales", enriched["realized_sales"].sum()],
            ["Average Order Value", enriched["net_sales"].mean()],
            ["Delivery Rate", enriched["is_delivered"].mean()],
            ["Return + Cancel Rate", (~enriched["is_delivered"]).mean()],
            ["Repeat Customer Rate", customers["repeat_customer"].mean()],
        ],
        columns=["kpi", "value"],
    )

    return enriched, segment_summary, monthly_segment, category_segment, kpi_summary


def write_kpi_definitions(df: pd.DataFrame, customers: pd.DataFrame) -> None:
    rows = [
        [
            "Realized Sales",
            "SUM(net_sales where order_status = Delivered)",
            money(float(df["realized_sales"].sum())),
            "Shows revenue that actually converted into completed sales, excluding returned and cancelled orders.",
        ],
        [
            "Average Order Value",
            "AVG(net_sales)",
            money(float(df["net_sales"].mean())),
            "Tracks average transaction size and helps compare high-value vs low-value customer behavior.",
        ],
        [
            "Delivery Rate",
            "Delivered Orders / Total Orders",
            pct(float(df["is_delivered"].mean())),
            "Measures fulfillment success and highlights operational health.",
        ],
        [
            "Return + Cancel Rate",
            "(Returned Orders + Cancelled Orders) / Total Orders",
            pct(float((~df["is_delivered"]).mean())),
            "Shows the share of orders that failed to become realized revenue.",
        ],
        [
            "Repeat Customer Rate",
            "Customers with 2+ Orders / Total Customers",
            pct(float(customers["repeat_customer"].mean())),
            "Indicates whether customers are coming back and supports retention analysis.",
        ],
    ]

    text = f"""# Task 3 Core KPI Definitions

{markdown_table(["KPI", "Formula", "Current Value", "Business Rationale"], rows)}
"""
    KPI_DEFINITIONS_PATH.write_text(text, encoding="utf-8")


def write_deep_dive_report(
    df: pd.DataFrame,
    customers: pd.DataFrame,
    segment_summary: pd.DataFrame,
    monthly_segment: pd.DataFrame,
    category_segment: pd.DataFrame,
) -> None:
    top_segment = segment_summary.iloc[0]
    risk_segment = segment_summary.sort_values("avg_return_cancel_rate", ascending=False).iloc[0]
    top_customer = customers.sort_values("realized_sales", ascending=False).iloc[0]
    best_month = (
        df.groupby("order_month").agg(realized_sales=("realized_sales", "sum")).reset_index().sort_values("realized_sales", ascending=False).iloc[0]
    )

    report = f"""# Task 3 Deep-Dive Analysis Report

## Objective

Task 3 answers a more complex business problem by defining core KPIs, performing a customer segmentation deep-dive, and building an interactive dashboard.

## Business Question

Which customer groups produce the most realized sales, and which groups need retention or recovery action because of returns and cancellations?

## Dataset

- Source dataset: `data/cleaned_sales_transactions.csv`
- Rows analyzed: {len(df)}
- Customers analyzed: {customers["customer_id"].nunique()}
- Date range: {df["order_date"].min().date()} to {df["order_date"].max().date()}
- Total booked net sales: {money(float(df["net_sales"].sum()))}
- Realized sales: {money(float(df["realized_sales"].sum()))}

## Core KPI Summary

- Realized Sales: {money(float(df["realized_sales"].sum()))}
- Average Order Value: {money(float(df["net_sales"].mean()))}
- Delivery Rate: {pct(float(df["is_delivered"].mean()))}
- Return + Cancel Rate: {pct(float((~df["is_delivered"]).mean()))}
- Repeat Customer Rate: {pct(float(customers["repeat_customer"].mean()))}

## Segmentation Method

Customers were segmented using rule-based RFM-style indicators:

- Order frequency: total number of transactions per customer.
- Value: realized sales from delivered orders.
- Outcome quality: delivery rate and return/cancellation rate.
- Engagement breadth: active months and number of categories purchased.

The resulting segments are:

- Champion Customers: high realized sales, repeat orders, and manageable return/cancel rate.
- Loyal Multi-Buyers: repeat and mid-to-high value customers.
- Growth Prospects: customers with realized sales but lower frequency or value.
- At-Risk / Recovery: customers with high failed-order behavior or no realized sales.

## Segment Performance

{df_to_markdown(segment_summary)}

## Key Findings

1. `{top_segment["segment"]}` is the highest-value segment with realized sales of {money(float(top_segment["realized_sales"]))}.
2. `{risk_segment["segment"]}` has the highest return/cancel risk at {pct(float(risk_segment["avg_return_cancel_rate"]))}.
3. The highest-value customer is `{top_customer["customer_name"]}` with realized sales of {money(float(top_customer["realized_sales"]))}.
4. The strongest month was `{best_month["order_month"]}` with realized sales of {money(float(best_month["realized_sales"]))}.

## Monthly Segment Trend

{df_to_markdown(monthly_segment)}

## Category by Segment

{df_to_markdown(category_segment)}

## Recommendations

1. Protect the Champion Customers segment with targeted loyalty offers and priority service.
2. Move Loyal Multi-Buyers into Champion behavior by promoting their preferred categories.
3. Use recovery campaigns for At-Risk customers, focusing on delivery experience and cancellation reasons.
4. Track realized sales rather than booked sales as the primary revenue KPI, because returned and cancelled orders reduce actual business value.
5. Use the interactive dashboard to filter by segment, category, channel, status, and month during business reviews.
"""
    DEEP_DIVE_REPORT_PATH.write_text(report, encoding="utf-8")


def write_dashboard_data(enriched: pd.DataFrame, customers: pd.DataFrame, segment_summary: pd.DataFrame) -> None:
    transactions = enriched.copy()
    transactions["order_date"] = transactions["order_date"].dt.strftime("%Y-%m-%d")

    dashboard_data = {
        "meta": {
            "title": "Task 3 Interactive Customer Segmentation Dashboard",
            "dateRange": f"{transactions['order_date'].min()} to {transactions['order_date'].max()}",
            "rowCount": int(len(transactions)),
            "customerCount": int(customers["customer_id"].nunique()),
        },
        "kpiDefinitions": [
            {
                "name": "Realized Sales",
                "formula": "SUM(net_sales where order_status = Delivered)",
                "rationale": "Measures completed revenue after excluding returned and cancelled orders.",
            },
            {
                "name": "Average Order Value",
                "formula": "AVG(net_sales)",
                "rationale": "Shows average transaction size.",
            },
            {
                "name": "Delivery Rate",
                "formula": "Delivered Orders / Total Orders",
                "rationale": "Measures fulfillment success.",
            },
            {
                "name": "Return + Cancel Rate",
                "formula": "(Returned + Cancelled Orders) / Total Orders",
                "rationale": "Tracks revenue leakage risk.",
            },
            {
                "name": "Repeat Customer Rate",
                "formula": "Customers with 2+ Orders / Total Customers",
                "rationale": "Measures retention behavior.",
            },
        ],
        "transactions": transactions.to_dict(orient="records"),
        "customers": customers.to_dict(orient="records"),
        "segmentSummary": segment_summary.to_dict(orient="records"),
    }

    js = "window.TASK3_DATA = " + json.dumps(clean_json_value(dashboard_data), indent=2) + ";\n"
    DASHBOARD_DATA_JS_PATH.write_text(js, encoding="utf-8")


def main() -> None:
    ensure_dirs()
    df = load_dataset()
    customers = build_customer_segments(df)
    enriched, segment_summary, monthly_segment, category_segment, _ = build_summaries(df, customers)

    enriched.to_csv(ENRICHED_DATA_PATH, index=False)
    customers.to_csv(CUSTOMER_SEGMENTS_PATH, index=False)
    segment_summary.to_csv(SEGMENT_SUMMARY_PATH, index=False)
    write_kpi_definitions(enriched, customers)
    write_deep_dive_report(enriched, customers, segment_summary, monthly_segment, category_segment)
    write_dashboard_data(enriched, customers, segment_summary)

    print(f"Local dataset: {LOCAL_DATA_PATH}")
    print(f"Enriched transactions: {ENRICHED_DATA_PATH}")
    print(f"Customer segments: {CUSTOMER_SEGMENTS_PATH}")
    print(f"Segment summary: {SEGMENT_SUMMARY_PATH}")
    print(f"KPI definitions: {KPI_DEFINITIONS_PATH}")
    print(f"Deep-dive report: {DEEP_DIVE_REPORT_PATH}")
    print(f"Dashboard data: {DASHBOARD_DATA_JS_PATH}")
    print(f"Rows analyzed: {len(enriched)}")
    print(f"Customers segmented: {customers['customer_id'].nunique()}")


if __name__ == "__main__":
    main()
