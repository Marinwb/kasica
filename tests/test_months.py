import unittest
from datetime import date

from kasica.planning import months_until

TODAY = date(2026, 12, 11)


class MonthsUntilTests(unittest.TestCase):
    """FZ6: broj mesečnih rata do roka."""

    def test_exactly_one_year(self):  # TC01
        self.assertEqual(months_until(TODAY, date(2027, 12, 11)), 12)

    def test_one_day_over_a_year_counts_a_started_month(self):  # TC02
        self.assertEqual(months_until(TODAY, date(2027, 12, 12)), 13)

    def test_later_day_in_same_month(self):  # TC03
        self.assertEqual(months_until(TODAY, date(2026, 12, 20)), 1)

    def test_earlier_day_in_next_month(self):  # TC04
        self.assertEqual(months_until(date(2026, 12, 20), date(2027, 1, 10)), 1)

    def test_month_end_deadline(self):  # TC05
        self.assertEqual(months_until(date(2027, 1, 31), date(2027, 2, 28)), 1)

    def test_deadline_today_or_in_the_past_gives_zero(self):  # TC06
        self.assertEqual(months_until(TODAY, TODAY), 0)
        self.assertEqual(months_until(TODAY, date(2026, 1, 1)), 0)


if __name__ == "__main__":
    unittest.main()
