from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_PATH = PROJECT_ROOT / "data" / "raw" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
CHART_DIR = PROJECT_ROOT / "assets" / "charts"
CASE_ASSET_DIR = PROJECT_ROOT / "case_study" / "assets"


def svg_escape(value: object) -> str:
    return str(value).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def clean_data() -> pd.DataFrame:
    df = pd.read_csv(RAW_PATH)
    df.columns = [c.strip().replace(" ", "_").lower() for c in df.columns]
    df["totalcharges"] = pd.to_numeric(df["totalcharges"], errors="coerce")
    df["monthlycharges"] = pd.to_numeric(df["monthlycharges"], errors="coerce")
    df = df.dropna(subset=["totalcharges"]).copy()
    df["is_churn"] = (df["churn"] == "Yes").astype(int)
    df["seniorcitizen"] = df["seniorcitizen"].replace({0: "No", 1: "Yes"})

    df["tenure_group"] = pd.cut(
        df["tenure"],
        bins=[-1, 6, 12, 24, 48, 72],
        labels=["0-6 months", "7-12 months", "13-24 months", "25-48 months", "49+ months"],
    )
    df["charge_group"] = pd.cut(
        df["monthlycharges"],
        bins=[0, 35, 70, 95, 130],
        labels=["<$35", "$35-70", "$70-95", "$95+"],
    )
    df["is_month_to_month"] = (df["contract"] == "Month-to-month").astype(int)
    df["is_fiber"] = (df["internetservice"] == "Fiber optic").astype(int)
    df["has_support"] = (df["techsupport"] == "Yes").astype(int)
    df["has_security"] = (df["onlinesecurity"] == "Yes").astype(int)
    df["support_gap"] = np.where((df["internetservice"] != "No") & (df["techsupport"] != "Yes"), "No tech support", "Has support/no internet")
    df["retention_segment"] = df["contract"] + " | " + df["internetservice"] + " | " + df["charge_group"].astype(str)
    return df


def summarize(df: pd.DataFrame, group_cols: list[str], min_customers: int = 0) -> pd.DataFrame:
    grouped = (
        df.groupby(group_cols, observed=True)
        .agg(
            customers=("customerid", "count"),
            churned=("is_churn", "sum"),
            churn_rate=("is_churn", "mean"),
            avg_monthly_charge=("monthlycharges", "mean"),
            avg_tenure=("tenure", "mean"),
            revenue_at_risk=("monthlycharges", lambda s: float(s[df.loc[s.index, "is_churn"] == 1].sum())),
        )
        .reset_index()
    )
    grouped = grouped[grouped["customers"] >= min_customers].copy()
    return grouped.sort_values(["churn_rate", "customers"], ascending=[False, False])


def write_bar_svg(path: Path, title: str, rows: list[tuple[str, float]], color: str = "#3657ff", suffix: str = "%") -> None:
    width, height = 920, 420
    left, right, top, gap = 210, 70, 74, 18
    bar_h = 34
    max_value = max(v for _, v in rows) or 1
    height = max(height, top + len(rows) * (bar_h + gap) + 44)
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" rx="22" fill="#f7f8ff"/>',
        f'<text x="34" y="42" font-family="Arial" font-size="24" font-weight="800" fill="#171b2a">{svg_escape(title)}</text>',
    ]
    for i, (label, value) in enumerate(rows):
        y = top + i * (bar_h + gap)
        bar_w = (width - left - right) * value / max_value
        svg.append(f'<text x="34" y="{y + 23}" font-family="Arial" font-size="16" font-weight="700" fill="#4b5563">{svg_escape(label)}</text>')
        svg.append(f'<rect x="{left}" y="{y}" width="{width-left-right}" height="{bar_h}" rx="17" fill="#e3e7fb"/>')
        svg.append(f'<rect x="{left}" y="{y}" width="{bar_w:.1f}" height="{bar_h}" rx="17" fill="{color}"/>')
        text = f"{value:.1f}{suffix}" if suffix else f"{value:,.0f}"
        svg.append(f'<text x="{left + bar_w + 12}" y="{y + 23}" font-family="Arial" font-size="15" font-weight="800" fill="#171b2a">{text}</text>')
    svg.append("</svg>")
    path.write_text("\n".join(svg), encoding="utf-8")


def write_segment_svg(path: Path, rows: pd.DataFrame) -> None:
    width, height = 920, 500
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" rx="22" fill="#fbfbff"/>',
        '<text x="34" y="44" font-family="Arial" font-size="24" font-weight="800" fill="#171b2a">Retention Priority Segments</text>',
    ]
    x_positions = [50, 330, 610]
    for i, (_, row) in enumerate(rows.head(3).iterrows()):
        x = x_positions[i]
        svg.append(f'<rect x="{x}" y="86" width="240" height="330" rx="20" fill="#ffffff" stroke="#d9def7"/>')
        svg.append(f'<text x="{x+22}" y="128" font-family="Arial" font-size="15" font-weight="800" fill="#6b7280">Priority {i+1}</text>')
        parts = str(row["retention_segment"]).split(" | ")
        for j, part in enumerate(parts):
            svg.append(f'<text x="{x+22}" y="{166 + j*30}" font-family="Arial" font-size="20" font-weight="800" fill="#171b2a">{svg_escape(part)}</text>')
        svg.append(f'<text x="{x+22}" y="285" font-family="Arial" font-size="42" font-weight="900" fill="#3657ff">{row["churn_rate"]*100:.1f}%</text>')
        svg.append(f'<text x="{x+22}" y="318" font-family="Arial" font-size="15" font-weight="700" fill="#6b7280">churn rate</text>')
        svg.append(f'<text x="{x+22}" y="362" font-family="Arial" font-size="16" font-weight="800" fill="#171b2a">{int(row["customers"]):,} customers</text>')
        svg.append(f'<text x="{x+22}" y="390" font-family="Arial" font-size="16" font-weight="800" fill="#171b2a">${row["revenue_at_risk"]:,.0f}/mo at risk</text>')
    svg.append("</svg>")
    path.write_text("\n".join(svg), encoding="utf-8")


def build_case_study() -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    CHART_DIR.mkdir(parents=True, exist_ok=True)
    CASE_ASSET_DIR.mkdir(parents=True, exist_ok=True)

    df = clean_data()
    by_contract = summarize(df, ["contract"])
    by_tenure = summarize(df, ["tenure_group"])
    by_charge = summarize(df, ["charge_group"])
    by_internet = summarize(df, ["internetservice"])
    by_payment = summarize(df, ["paymentmethod"])
    by_support = summarize(df, ["support_gap"])
    priority_segments = summarize(df, ["retention_segment"], min_customers=80).head(8)

    summary = {
        "customers": int(len(df)),
        "churned": int(df["is_churn"].sum()),
        "churn_rate": float(df["is_churn"].mean()),
        "monthly_revenue": float(df["monthlycharges"].sum()),
        "monthly_revenue_at_risk": float(df.loc[df["is_churn"] == 1, "monthlycharges"].sum()),
        "avg_monthly_charge": float(df["monthlycharges"].mean()),
        "month_to_month_churn_rate": float(df.loc[df["contract"] == "Month-to-month", "is_churn"].mean()),
        "two_year_churn_rate": float(df.loc[df["contract"] == "Two year", "is_churn"].mean()),
        "new_customer_churn_rate": float(df.loc[df["tenure"] <= 6, "is_churn"].mean()),
        "fiber_churn_rate": float(df.loc[df["internetservice"] == "Fiber optic", "is_churn"].mean()),
    }

    df.to_csv(PROCESSED_DIR / "telco_churn_clean.csv", index=False)
    by_contract.to_csv(PROCESSED_DIR / "churn_by_contract.csv", index=False)
    by_tenure.to_csv(PROCESSED_DIR / "churn_by_tenure.csv", index=False)
    by_charge.to_csv(PROCESSED_DIR / "churn_by_charge.csv", index=False)
    by_internet.to_csv(PROCESSED_DIR / "churn_by_internet.csv", index=False)
    by_payment.to_csv(PROCESSED_DIR / "churn_by_payment.csv", index=False)
    by_support.to_csv(PROCESSED_DIR / "churn_by_support_gap.csv", index=False)
    priority_segments.to_csv(PROCESSED_DIR / "priority_segments.csv", index=False)
    (PROCESSED_DIR / "executive_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    write_bar_svg(
        CHART_DIR / "churn_by_contract.svg",
        "Churn Rate by Contract",
        [(row["contract"], row["churn_rate"] * 100) for _, row in by_contract.iterrows()],
        color="#3657ff",
    )
    write_bar_svg(
        CHART_DIR / "churn_by_tenure.svg",
        "Churn Rate by Tenure",
        [(row["tenure_group"], row["churn_rate"] * 100) for _, row in by_tenure.iterrows()],
        color="#00a98f",
    )
    write_bar_svg(
        CHART_DIR / "churn_by_payment.svg",
        "Churn Rate by Payment Method",
        [(row["paymentmethod"], row["churn_rate"] * 100) for _, row in by_payment.iterrows()],
        color="#ec6a5e",
    )
    write_segment_svg(CHART_DIR / "priority_segments.svg", priority_segments)

    for chart in CHART_DIR.glob("*.svg"):
        (CASE_ASSET_DIR / chart.name).write_text(chart.read_text(encoding="utf-8"), encoding="utf-8")

    print("Customer churn case study data built.")
    print(f"Customers: {summary['customers']:,}")
    print(f"Churn rate: {summary['churn_rate']:.1%}")
    print(f"Monthly revenue at risk: ${summary['monthly_revenue_at_risk']:,.0f}")
    print(f"Month-to-month churn: {summary['month_to_month_churn_rate']:.1%}")


if __name__ == "__main__":
    build_case_study()
