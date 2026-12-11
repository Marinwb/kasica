import unittest
from datetime import date

from kasica.planning import future_value, projected_date

TODAY = date(2026, 12, 11)


class FutureValueTests(unittest.TestCase):
    """FZ8: kalkulator štednje sa kamatom."""

    def test_no_interest_is_simple_sum(self):  # TC20
        self.assertEqual(future_value(1000, 500, 0, 12), 7000.0)

    def test_monthly_deposits_with_interest(self):  # TC21
        # 12% godišnje = 1% mesečno, 12 uplata po 1000
        self.assertEqual(future_value(0, 1000, 12, 12), 12682.5)

    def test_initial_amount_grows_with_interest(self):
        self.assertEqual(future_value(1000, 0, 12, 12), 1126.83)

    def test_zero_months_returns_initial_amount(self):
        self.assertEqual(future_value(5000, 100, 5, 0), 5000.0)

    def test_negative_months_rejected(self):  # TC22
        with self.assertRaises(ValueError):
            future_value(0, 100, 5, -1)

    def test_negative_rate_rejected(self):
        with self.assertRaises(ValueError):
            future_value(0, 100, -1, 12)


class ProjectedDateTests(unittest.TestCase):
    """Procena datuma ostvarenja cilja pri stalnoj mesečnoj uplati."""

    def test_whole_months(self):  # TC23
        self.assertEqual(projected_date(20000, 100000, 10000, TODAY), date(2027, 8, 11))

    def test_partial_month_rounds_up(self):
        self.assertEqual(projected_date(15000, 100000, 10000, TODAY), date(2027, 9, 11))

    def test_no_deposits_means_no_projection(self):  # TC24
        self.assertIsNone(projected_date(0, 100000, 0, TODAY))

    def test_already_reached_returns_today(self):
        self.assertEqual(projected_date(100000, 100000, 500, TODAY), TODAY)


if __name__ == "__main__":
    unittest.main()
