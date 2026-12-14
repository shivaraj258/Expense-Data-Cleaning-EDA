"""Normal and boundary tests for the expense cleaning pipeline."""
import unittest
import pandas as pd
from analysis import clean_expenses

def sample(rows):
    return pd.DataFrame(rows, columns=[
        "expense_id","date","category","description","amount","payment_method"
    ])

class TestExpenseCleaning(unittest.TestCase):
    def test_normal_case_trims_and_standardizes(self):
        df = sample([["A1","2026-02-01"," food "," Tea  and snacks ",25," upi "]])
        cleaned, audit = clean_expenses(df)
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(cleaned.loc[0,"category"], "Food")
        self.assertEqual(cleaned.loc[0,"description"], "Tea and snacks")
        self.assertEqual(cleaned.loc[0,"payment_method"], "Upi")
        self.assertEqual(cleaned.loc[0,"amount"], 25.0)

    def test_duplicate_transaction_removed(self):
        row = ["A1","2026-02-01","Food","Tea",25,"UPI"]
        cleaned, audit = clean_expenses(sample([row, row]))
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(audit["exact_duplicates_removed"], 1)

    def test_same_transaction_with_different_id_is_removed(self):
        rows = [
            ["A1","2026-02-01","Food","Tea",25,"UPI"],
            ["A2","2026-02-01"," food "," Tea ",25,"UPI"],
        ]
        cleaned, audit = clean_expenses(sample(rows))
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(audit["transaction_duplicates_removed"], 1)

    def test_missing_category_is_bucketed(self):
        cleaned, audit = clean_expenses(sample([
            ["A1","2026-02-01",None,"Snack",10,"Cash"]
        ]))
        self.assertEqual(cleaned.loc[0,"category"], "Uncategorized")

    def test_zero_amount_is_valid_boundary(self):
        cleaned, audit = clean_expenses(sample([
            ["A1","2026-02-01","Food","Free sample",0,"Cash"]
        ]))
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(cleaned.loc[0,"amount"], 0.0)

    def test_negative_amount_is_rejected(self):
        cleaned, audit = clean_expenses(sample([
            ["A1","2026-02-01","Food","Refund typo",-1,"Cash"]
        ]))
        self.assertEqual(len(cleaned), 0)
        self.assertEqual(audit["negative_amounts_removed"], 1)

    def test_missing_date_and_amount_are_rejected(self):
        cleaned, audit = clean_expenses(sample([
            ["A1",None,"Food","Snack",10,"Cash"],
            ["A2","2026-02-01","Food","Lunch",None,"UPI"],
        ]))
        self.assertEqual(len(cleaned), 0)
        self.assertEqual(audit["invalid_or_missing_dates_removed"], 1)
        self.assertEqual(audit["missing_or_invalid_amounts_removed"], 1)

    def test_missing_required_column_raises_error(self):
        df = pd.DataFrame([["A1"]], columns=["expense_id"])
        with self.assertRaises(ValueError):
            clean_expenses(df)

if __name__ == "__main__":
    unittest.main(verbosity=2)
