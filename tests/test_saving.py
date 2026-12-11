import unittest
from datetime import date

from kasica.planning import monthly_saving_needed

TODAY = date(2026, 12, 11)
YEAR_LATER = date(2027, 12, 11)


class MonthlySavingTests(unittest.TestCase):
    """FZ6: preporučena mesečna štednja."""

    def test_even_split_over_12_months(self):  # TC07
        self.assertEqual(monthly_saving_needed(120000, 0, TODAY, YEAR_LATER), 10000.0)

    def test_existing_savings_reduce_the_installment(self):  # TC08
        self.assertEqual(monthly_saving_needed(120000, 60000, TODAY, YEAR_LATER), 5000.0)

    def test_goal_already_reached_needs_nothing(self):  # TC09
        self.assertEqual(monthly_saving_needed(120000, 120000, TODAY, YEAR_LATER), 0.0)
        self.assertEqual(monthly_saving_needed(120000, 150000, TODAY, YEAR_LATER), 0.0)


if __name__ == "__main__":
    unittest.main()
