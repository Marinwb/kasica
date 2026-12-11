import unittest
from datetime import date

from kasica.planning import expected_saved, goal_status, progress_percent

START = date(2026, 1, 1)
DEADLINE = date(2026, 1, 11)  # period od 10 dana


class ProgressPercentTests(unittest.TestCase):
    """FZ5: napredak ka cilju."""

    def test_quarter_of_target(self):  # TC13
        self.assertEqual(progress_percent(250, 1000), 25.0)

    def test_progress_is_capped_at_100(self):  # TC14
        self.assertEqual(progress_percent(1500, 1000), 100.0)

    def test_nothing_saved_is_zero(self):
        self.assertEqual(progress_percent(0, 1000), 0.0)

    def test_rounded_to_one_decimal(self):
        self.assertEqual(progress_percent(1, 3), 33.3)

    def test_negative_savings_count_as_zero(self):
        self.assertEqual(progress_percent(-50, 1000), 0.0)

    def test_target_must_be_positive(self):  # TC15
        with self.assertRaises(ValueError):
            progress_percent(10, 0)


class ExpectedSavedTests(unittest.TestCase):
    """Koliko bi trebalo biti ušteđeno do danas (linearni plan)."""

    def test_halfway_through_the_period(self):
        self.assertEqual(expected_saved(1000, START, DEADLINE, date(2026, 1, 6)), 500.0)

    def test_before_start_nothing_expected(self):
        self.assertEqual(expected_saved(1000, START, DEADLINE, date(2025, 12, 1)), 0.0)

    def test_after_deadline_whole_target_expected(self):
        self.assertEqual(expected_saved(1000, START, DEADLINE, date(2026, 3, 1)), 1000.0)

    def test_zero_length_period_expects_whole_target(self):
        self.assertEqual(expected_saved(1000, START, START, START), 1000.0)


class GoalStatusTests(unittest.TestCase):
    """FZ7: status cilja."""

    def test_achieved_even_after_deadline(self):  # TC16
        self.assertEqual(goal_status(1000, 1000, START, DEADLINE, date(2026, 2, 1)), "ostvaren")

    def test_expired_when_deadline_passed_and_not_reached(self):  # TC17
        self.assertEqual(goal_status(100, 1000, START, DEADLINE, date(2026, 1, 12)), "istekao")

    def test_on_track_exactly_at_expected_amount(self):  # TC18
        self.assertEqual(goal_status(500, 1000, START, DEADLINE, date(2026, 1, 6)), "na_putu")

    def test_behind_when_below_expected_amount(self):  # TC19
        self.assertEqual(goal_status(499.99, 1000, START, DEADLINE, date(2026, 1, 6)), "kasni")

    def test_deadline_day_itself_is_not_expired(self):
        self.assertEqual(goal_status(900, 1000, START, DEADLINE, DEADLINE), "kasni")


if __name__ == "__main__":
    unittest.main()
