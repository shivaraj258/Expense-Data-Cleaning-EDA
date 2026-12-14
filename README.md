# Expense Data Cleaning & Exploratory Analysis
### Mini-lab project | Python · NumPy · Pandas · Matplotlib

## Project idea: "Expense Data with a Paper Trail"
This project does more than produce a cleaned CSV. It creates a small audit trail showing how many rows were removed or repaired, so a reviewer can understand the decisions rather than trusting a mysterious cleaned file.

All records are fictional and use INR (₹). No personal or confidential data is included.

## Files
- `expenses.csv` — original intentionally messy dataset (18 records).
- `analysis.py` — cleaning, analysis, chart and report generation.
- `clean.csv` — cleaned output produced by the script.
- `category_totals.csv` — category-wise spending totals.
- `category_expenses.png` — labelled bar chart.
- `cleaning_audit.json` — row-level cleaning counts.
- `analysis_summary.txt` — descriptive statistics.
- `test_analysis.py` — automated normal and boundary tests.
- `test_results.txt` — captured test run evidence.

## Requirements
Python 3.9+ recommended.

Install dependencies:
```bash
python -m pip install pandas numpy matplotlib
```

## Run
From this project folder:
```bash
python analysis.py
```
Or choose paths:
```bash
python analysis.py --input expenses.csv --output-dir outputs
```
Run tests:
```bash
python -m unittest -v test_analysis.py
```

## Cleaning rules and rationale
1. Remove exact duplicate rows.
2. Standardize category, payment method and description whitespace/capitalization.
3. Remove repeated transactions with matching date, normalized category, description, amount and payment method.
4. Replace a missing category with `Uncategorized` so the expense is not silently lost.
5. Remove rows with missing/unparseable dates because time-based grouping would be unreliable.
6. Remove rows with missing or non-numeric amounts because a total cannot be calculated honestly.
7. Reject negative expenses as invalid for this simple spending dataset. A real system should model refunds separately.
8. Keep zero-amount transactions: zero is a valid boundary value.

## Observations from this fictional sample
- The raw file deliberately includes duplicate transaction details, inconsistent category capitalization/spacing, missing category/date/amount values, and a negative amount.
- The cleaned output is suitable for category aggregation because dates and amounts are valid and labels are normalized.
- The category chart makes the largest spending buckets easy to compare.
- The exact counts and totals are generated in `cleaning_audit.json`, `analysis_summary.txt` and `category_totals.csv` when the script runs.

## Testing evidence
`test_analysis.py` covers:
- Normal valid record and text normalization.
- Duplicate transaction removal.
- Missing category fallback.
- Boundary: zero amount is retained.
- Boundary: negative amount is rejected.
- Missing date and missing amount handling.
- Missing required schema column raises a clear error.

See `test_results.txt` for the captured test output. Run the tests again after any code changes.

## Limitations / assumptions
- The dataset is fictional and small; results are illustrative, not representative of real household spending.
- A matching date/category/description/amount/payment-method combination is treated as a duplicate. Two legitimate identical purchases on the same day could therefore be merged; a production system should use a reliable transaction ID.
- Missing categories are retained as `Uncategorized`; missing dates and amounts are dropped rather than guessed.
- Negative amounts are rejected because refunds are outside the scope of this mini-lab.
- Currency is assumed to be INR; no currency conversion or tax treatment is performed.
- This is a batch CSV workflow, not a database-backed or real-time application.

## Reproducibility
The script reads `expenses.csv` and regenerates all analysis outputs. The source CSV is never overwritten.
