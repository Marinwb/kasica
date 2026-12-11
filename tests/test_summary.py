from datetime import date

from kasica.goals import NotFoundError
from tests.support import TODAY, ServiceTestCase


class SummaryTests(ServiceTestCase):
    """FZ9: ukupan pregled štednje i brisanje ciljeva."""

    def test_empty_summary(self):  # TC51
        summary = self.service.summary(self.user_id)
        self.assertEqual(summary["goals"], 0)
        self.assertEqual(summary["total_saved"], 0.0)
        self.assertEqual(summary["monthly_needed_total"], 0.0)

    def test_summary_totals_and_statuses(self):  # TC52
        a = self.make_goal("Letovanje", 120000, date(2027, 12, 11))
        self.service.deposit(self.user_id, a, 30000)
        b = self.make_goal("Telefon", 10000, date(2027, 1, 11))
        self.service.deposit(self.user_id, b, 10000)
        self.now = date(2026, 6, 1)
        self.make_goal("Auto", 60000, date(2027, 6, 1))
        self.now = TODAY
        summary = self.service.summary(self.user_id)
        self.assertEqual(summary["goals"], 3)
        self.assertEqual(summary["total_saved"], 40000.0)
        self.assertEqual(summary["total_target"], 190000.0)
        self.assertEqual((summary["ostvaren"], summary["na_putu"], summary["kasni"], summary["istekao"]),
                         (1, 1, 1, 0))
        # 90000 / 12 + 60000 / 6; ostvareni cilj se ne računa
        self.assertEqual(summary["monthly_needed_total"], 17500.0)

    def test_summary_ignores_other_users(self):
        self.make_goal(user_id=self.other_id)
        self.assertEqual(self.service.summary(self.user_id)["goals"], 0)

    def test_delete_goal_removes_goal_and_its_transactions(self):  # TC53
        goal_id = self.make_goal()
        self.service.deposit(self.user_id, goal_id, 500)
        self.service.delete_goal(self.user_id, goal_id)
        self.assertEqual(self.service.list_goals(self.user_id), [])
        count = self.conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
        self.assertEqual(count, 0)

    def test_delete_other_users_goal_not_found(self):  # TC54
        goal_id = self.make_goal()
        with self.assertRaises(NotFoundError):
            self.service.delete_goal(self.other_id, goal_id)
        self.assertEqual(len(self.service.list_goals(self.user_id)), 1)
