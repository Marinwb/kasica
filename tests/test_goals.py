from datetime import date

from kasica.goals import NotFoundError, ValidationError
from tests.support import ServiceTestCase


class GoalTests(ServiceTestCase):
    """FZ3: kreiranje i pregled ciljeva štednje."""

    def test_create_goal_and_list_it(self):  # TC35
        goal_id = self.make_goal()
        goals = self.service.list_goals(self.user_id)
        self.assertEqual([g.id for g in goals], [goal_id])
        self.assertEqual(goals[0].name, "Letovanje")

    def test_new_goal_has_computed_values(self):  # TC36
        self.make_goal()
        goal = self.service.list_goals(self.user_id)[0]
        self.assertEqual(goal.saved, 0.0)
        self.assertEqual(goal.remaining, 120000.0)
        self.assertEqual(goal.progress, 0.0)
        self.assertEqual(goal.months_left, 12)
        self.assertEqual(goal.monthly_needed, 10000.0)
        self.assertEqual(goal.status, "na_putu")

    def test_name_is_trimmed(self):
        self.make_goal(name="  Auto  ")
        self.assertEqual(self.service.list_goals(self.user_id)[0].name, "Auto")

    def test_empty_name_rejected(self):  # TC37
        with self.assertRaises(ValidationError):
            self.make_goal(name="  ")

    def test_target_must_be_positive(self):  # TC38
        for target in (0, -100):
            with self.assertRaises(ValidationError):
                self.make_goal(target=target)

    def test_deadline_must_be_after_today(self):  # TC39
        for deadline in (date(2026, 12, 11), date(2026, 1, 1)):
            with self.assertRaises(ValidationError):
                self.make_goal(deadline=deadline)

    def test_goals_of_other_user_are_not_visible(self):
        self.make_goal()
        self.assertEqual(self.service.list_goals(self.other_id), [])

    def test_get_goal_of_other_user_not_found(self):  # TC40
        goal_id = self.make_goal()
        with self.assertRaises(NotFoundError):
            self.service.get_goal(self.other_id, goal_id)

    def test_goals_are_sorted_by_deadline(self):
        late = self.make_goal("Kasnije", 1000, date(2028, 1, 1))
        early = self.make_goal("Ranije", 1000, date(2027, 1, 1))
        self.assertEqual([g.id for g in self.service.list_goals(self.user_id)], [early, late])
