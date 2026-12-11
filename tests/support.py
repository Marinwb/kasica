import unittest
from datetime import date

from kasica.auth import AuthService
from kasica.db import connect, init_db
from kasica.goals import GoalService

TODAY = date(2026, 12, 11)


class ServiceTestCase(unittest.TestCase):
    """Zajednička priprema: baza u memoriji, dva korisnika i servis sa kontrolisanim 'danas'."""

    def setUp(self):
        self.now = TODAY
        self.conn = connect(":memory:")
        init_db(self.conn)
        auth = AuthService(self.conn)
        self.user_id = auth.register("Petar", "petar@example.com", "tajna1234")
        self.other_id = auth.register("Mika", "mika@example.com", "tajna5678")
        self.service = GoalService(self.conn, today=lambda: self.now)

    def tearDown(self):
        self.conn.close()

    def make_goal(self, name="Letovanje", target=120000, deadline=date(2027, 12, 11), user_id=None):
        return self.service.create_goal(user_id or self.user_id, name, target, deadline)
