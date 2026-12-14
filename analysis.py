"""
Expense Data Cleaning & Exploratory Analysis
A reproducible mini-project using NumPy, Pandas and Matplotlib.

Cleaning policy:
- Remove exact duplicate rows and duplicate transactions (same date/category/description/amount).
- Trim and title-case category/payment labels.
- Fill missing categories with "Uncategorized".
- Drop rows with missing/unparseable dates or missing/non-numeric amounts.
- Reject negative amounts; zero is valid (boundary case).
- Keep an audit summary so cleaning decisions are visible.
"""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

REQUIRED = {"expense_id", "date", "category", "description", "amount", "payment_method"}

def clean_expenses(df: pd.DataFrame):
    missing_columns = REQUIRED - set(df.columns)
    if missing_columns:
        raise ValueError(f"Missing required columns: {sorted(missing_columns)}")

    work = df.copy()
    audit = {
        "input_rows": int(len(work)),
        "exact_duplicates_removed": 0,
        "transaction_duplicates_removed": 0,
        "invalid_or_missing_dates_removed": 0,
        "missing_or_invalid_amounts_removed": 0,
        "negative_amounts_removed": 0,
        "missing_categories_filled": 0,
    }

    before = len(work)
    work = work.drop_duplicates()
    audit["exact_duplicates_removed"] = int(before - len(work))

    # Normalize text before detecting same transaction written with different spacing/case.
    for col in ["category", "payment_method", "description"]:
        work[col] = work[col].astype("string").str.strip()
    work["category"] = work["category"].str.title()
    work["payment_method"] = work["payment_method"].str.title()
    work["description"] = work["description"].str.replace(r"\s+", " ", regex=True)

    before = len(work)
    work = work.drop_duplicates(subset=["date", "category", "description", "amount", "payment_method"])
    audit["transaction_duplicates_removed"] = int(before - len(work))

    # Missing category is meaningful enough to retain as an explicit bucket.
    missing_category = work["category"].isna() | work["category"].eq("")
    audit["missing_categories_filled"] = int(missing_category.sum())
    work.loc[missing_category, "category"] = "Uncategorized"

    parsed_dates = pd.to_datetime(work["date"], errors="coerce")
    bad_dates = parsed_dates.isna()
    audit["invalid_or_missing_dates_removed"] = int(bad_dates.sum())
    work = work.loc[~bad_dates].copy()
    work["date"] = parsed_dates.loc[~bad_dates].dt.strftime("%Y-%m-%d")

    numeric_amount = pd.to_numeric(work["amount"], errors="coerce")
    bad_amount = numeric_amount.isna()
    audit["missing_or_invalid_amounts_removed"] = int(bad_amount.sum())
    work = work.loc[~bad_amount].copy()
    work["amount"] = numeric_amount.loc[~bad_amount].astype(float)

    negative = work["amount"] < 0
    audit["negative_amounts_removed"] = int(negative.sum())
    work = work.loc[~negative].copy()

    work["amount"] = work["amount"].round(2)
    work = work.sort_values(["date", "expense_id"]).reset_index(drop=True)
    audit["output_rows"] = int(len(work))
    audit["rows_removed_total"] = int(audit["input_rows"] - audit["output_rows"])
    return work, audit

def analyze_and_export(clean_df: pd.DataFrame, output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(output_dir / "clean.csv", index=False)

    totals = (clean_df.groupby("category", as_index=False)["amount"]
              .sum().sort_values("amount", ascending=False))
    totals["amount"] = totals["amount"].round(2)
    totals.to_csv(output_dir / "category_totals.csv", index=False)

    # NumPy adds compact descriptive statistics to the analysis report.
    values = clean_df["amount"].to_numpy(dtype=float)
    stats = {
        "transactions": int(values.size),
        "total_spend": round(float(np.sum(values)), 2),
        "average_expense": round(float(np.mean(values)), 2) if values.size else 0,
        "median_expense": round(float(np.median(values)), 2) if values.size else 0,
        "largest_expense": round(float(np.max(values)), 2) if values.size else 0,
        "smallest_expense": round(float(np.min(values)), 2) if values.size else 0,
    }
    (output_dir / "analysis_summary.txt").write_text(
        "\n".join(f"{k.replace('_',' ').title()}: {v}" for k, v in stats.items()) + "\n",
        encoding="utf-8"
    )

    if not totals.empty:
        fig, ax = plt.subplots(figsize=(9, 5))
        bars = ax.bar(totals["category"], totals["amount"])
        ax.set_title("Where Did the Money Go? — Category-wise Expense Totals")
        ax.set_xlabel("Expense category")
        ax.set_ylabel("Total amount (₹)")
        ax.tick_params(axis="x", rotation=25)
        ax.grid(axis="y", linestyle="--", alpha=0.35)
        ax.bar_label(bars, fmt="₹%.0f", padding=3)
        fig.tight_layout()
        fig.savefig(output_dir / "category_expenses.png", dpi=180)
        plt.close(fig)
    return totals, stats

def main():
    parser = argparse.ArgumentParser(description="Clean and explore a fictional expense CSV.")
    parser.add_argument("--input", default="expenses.csv", help="Path to original CSV")
    parser.add_argument("--output-dir", default=".", help="Folder for generated outputs")
    args = parser.parse_args()

    source = Path(args.input)
    out = Path(args.output_dir)
    raw = pd.read_csv(source)
    cleaned, audit = clean_expenses(raw)
    totals, stats = analyze_and_export(cleaned, out)
    (out / "cleaning_audit.json").write_text(
        __import__("json").dumps(audit, indent=2), encoding="utf-8"
    )
    print("CLEANING AUDIT")
    for key, value in audit.items():
        print(f"{key}: {value}")
    print("\nCATEGORY TOTALS")
    print(totals.to_string(index=False))
    print("\nSUMMARY")
    for key, value in stats.items():
        print(f"{key}: {value}")

if __name__ == "__main__":
    main()
