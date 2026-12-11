from datetime import date

from kasica.goals import NotFoundError, ValidationError
from tests.support import TODAY, ServiceTestCase


class TransactionTests(ServiceTestCase):
    """FZ4: uplate i povlačenja sa cilja."""

    def setUp(self):
        super().setUp()
        self.goal_id = self.make_goal()

    def goal(self):
        return self.service.get_goal(self.user_id, self.goal_id)

    def test_deposit_increases_saved_and_progress(self):  # TC41
        self.service.deposit(self.user_id, self.goal_id, 30000)
        goal = self.goal()
        self.assertEqual((goal.saved, goal.progress, goal.remaining), (30000.0, 25.0, 90000.0))

    def test_deposit_reduces_monthly_installment(self):  # TC42
        self.service.deposit(self.user_id, self.goal_id, 30000)
        self.assertEqual(self.goal().monthly_needed, 7500.0)

    def test_withdrawal_reduces_saved(self):  # TC43
        self.service.deposit(self.user_id, self.goal_id, 50000)
        self.service.withdraw(self.user_id, self.goal_id, 20000)
        self.assertEqual(self.goal().saved, 30000.0)

    def test_withdrawal_above_saved_amount_rejected(self):  # TC44
        self.service.deposit(self.user_id, self.goal_id, 1000)
        with self.assertRaises(ValidationError):
            self.service.withdraw(self.user_id, self.goal_id, 1000.01)
        self.assertEqual(self.goal().saved, 1000.0)

    def test_non_positive_amounts_rejected(self):  # TC45
        for amount in (0, -5):
            with self.assertRaises(ValidationError):
                self.service.deposit(self.user_id, self.goal_id, amount)
            with self.assertRaises(ValidationError):
                self.service.withdraw(self.user_id, self.goal_id, amount)

    def test_unknown_goal_not_found(self):
        with self.assertRaises(NotFoundError):
            self.service.deposit(self.user_id, 9999, 100)

    def test_other_users_goal_not_found(self):  # TC46
        with self.assertRaises(NotFoundError):
            self.service.deposit(self.other_id, self.goal_id, 100)
        with self.assertRaises(NotFoundError):
            self.service.history(self.other_id, self.goal_id)

    def test_goal_is_achieved_when_target_reached(self):  # TC47
        self.service.deposit(self.user_id, self.goal_id, 120000)
        self.assertEqual(self.goal().status, "ostvaren")
        self.assertEqual(self.goal().progress, 100.0)

    def test_history_is_newest_first(self):  # TC48
        self.service.deposit(self.user_id, self.goal_id, 100, "prva")
        self.service.deposit(self.user_id, self.goal_id, 200, "druga")
        self.service.withdraw(self.user_id, self.goal_id, 50)
        history = self.service.history(self.user_id, self.goal_id)
        self.assertEqual([m.kind for m in history], ["withdrawal", "deposit", "deposit"])
        self.assertEqual([m.amount for m in history], [50.0, 200.0, 100.0])
        self.assertEqual(history[2].note, "prva")
        self.assertEqual(history[0].date, TODAY)

    def test_projection_uses_average_monthly_deposit(self):  # TC49
        self.service.deposit(self.user_id, self.goal_id, 10000)
        goal = self.goal()
        self.assertEqual(goal.avg_monthly, 10000.0)
        self.assertEqual(goal.projected, date(2027, 11, 11))

    def test_no_projection_without_deposits(self):
        self.assertIsNone(self.goal().projected)

    def test_goal_falls_behind_as_time_passes(self):  # TC50
        self.now = date(2026, 6, 1)
        goal_id = self.make_goal("Auto", 60000, date(2027, 6, 1))
        self.now = TODAY
        self.assertEqual(self.service.get_goal(self.user_id, goal_id).status, "kasni")
        self.service.deposit(self.user_id, goal_id, 40000)
        self.assertEqual(self.service.get_goal(self.user_id, goal_id).status, "na_putu")
