#!/usr/bin/env python3
"""Validate and prepare a Tableau Sample Superstore CSV.

Usage:
  python data_prep_check.py "Sample - Superstore.csv"
  python data_prep_check.py "Sample - Superstore.csv" --dedupe-exact

By default, exact duplicate rows are reported but NOT removed. This is deliberate:
order ID is not a row key because one order normally contains multiple product lines.
Only use --dedupe-exact after inspecting the duplicate report and confirming the rows
are erroneous duplicate ingestion records.

Requires: pandas (pip install pandas)
"""
from __future__ import annotations
import argparse
from pathlib import Path
import sys
import pandas as pd

REQUIRED = [
    "Order ID", "Order Date", "Ship Date", "Ship Mode", "Customer ID",
    "Customer Name", "Segment", "Country", "City", "State", "Postal Code",
    "Region", "Product ID", "Category", "Sub-Category", "Product Name",
    "Sales", "Quantity", "Discount", "Profit"
]
NUMERIC = ["Sales", "Quantity", "Discount", "Profit"]
DATE_COLS = ["Order Date", "Ship Date"]


def load_csv(path: Path) -> pd.DataFrame:
    errors = []
    for encoding in ("utf-8-sig", "cp1252", "latin1"):
        try:
            return pd.read_csv(path, encoding=encoding, dtype={"Postal Code": "string"})
        except Exception as exc:
            errors.append(f"{encoding}: {exc}")
    raise RuntimeError("Could not read CSV. " + " | ".join(errors))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv", type=Path, help="Path to Sample Superstore CSV")
    ap.add_argument("--dedupe-exact", action="store_true", help="Drop exact full-row duplicates after reporting")
    args = ap.parse_args()
    src = args.csv
    if not src.exists():
        ap.error(f"File not found: {src}")

    df = load_csv(src)
    missing_cols = [c for c in REQUIRED if c not in df.columns]
    if missing_cols:
        print("ERROR: Required columns missing:", missing_cols)
        sys.exit(2)

    # Trim surrounding whitespace on text columns; do not alter IDs' internal characters.
    for c in df.select_dtypes(include=["object", "string"]).columns:
        df[c] = df[c].astype("string").str.strip()

    # Parse real dates and numeric measures.
    for c in DATE_COLS:
        df[c] = pd.to_datetime(df[c], errors="coerce", dayfirst=False)
    for c in NUMERIC:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["Postal Code"] = df["Postal Code"].astype("string")

    exact_dupes = int(df.duplicated(keep="first").sum())
    if args.dedupe_exact and exact_dupes:
        df = df.drop_duplicates(keep="first").copy()

    # Derived audit fields for quick validation; these are optional in Tableau.
    df["Order Year"] = df["Order Date"].dt.year
    df["Order Quarter"] = df["Order Date"].dt.to_period("Q").astype("string")
    df["Order Month"] = df["Order Date"].dt.to_period("M").astype("string")
    df["Order Week"] = df["Order Date"].dt.strftime("%G-W%V")
    df["Order Day"] = df["Order Date"].dt.date.astype("string")

    null_counts = df[REQUIRED].isna().sum()
    bad_order_ship = int((df["Ship Date"] < df["Order Date"]).fillna(False).sum())
    bad_discount = int((~df["Discount"].between(0, 1)).fillna(True).sum())
    nonpositive_qty = int((df["Quantity"] <= 0).fillna(True).sum())
    order_lines = len(df)
    orders = int(df["Order ID"].nunique(dropna=True))
    customers = int(df["Customer ID"].nunique(dropna=True))
    sales = float(df["Sales"].sum(skipna=True))
    profit = float(df["Profit"].sum(skipna=True))
    margin = profit / sales if sales else float("nan")
    date_min = df["Order Date"].min()
    date_max = df["Order Date"].max()

    out = src.with_name(src.stem + "_tableau_ready.csv")
    report = src.with_name(src.stem + "_QA_report.txt")
    df.to_csv(out, index=False, encoding="utf-8-sig", date_format="%Y-%m-%d")

    lines = [
        "TABLEAU SUPERSTORE DATA QUALITY REPORT",
        "=" * 42,
        f"Source: {src.resolve()}",
        f"Rows / order lines: {order_lines:,}",
        f"Distinct orders: {orders:,}",
        f"Distinct customers: {customers:,}",
        f"Order date range: {date_min} to {date_max}",
        f"Total sales: {sales:,.2f}",
        f"Total profit: {profit:,.2f}",
        f"Overall profit margin: {margin:.2%}" if pd.notna(margin) else "Overall profit margin: NA",
        f"Exact duplicate rows found: {exact_dupes:,}",
        f"Exact duplicates removed: {exact_dupes if args.dedupe_exact else 0:,}",
        f"Ship Date earlier than Order Date: {bad_order_ship:,}",
        f"Discount outside 0–1: {bad_discount:,}",
        f"Quantity <= 0: {nonpositive_qty:,}",
        "",
        "Missing values by required field:",
    ]
    for k, v in null_counts.items():
        lines.append(f"  {k}: {int(v):,}")
    lines += [
        "",
        f"Prepared file: {out.name}",
        "Important: do not remove duplicates based only on Order ID. Multiple lines per order are expected.",
        "Postal Code is preserved as text. Dates are written as ISO dates.",
    ]
    report.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nWrote: {out}\nWrote: {report}")

if __name__ == "__main__":
    main()
