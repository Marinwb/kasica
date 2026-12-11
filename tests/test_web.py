import os
import tempfile
import unittest
from datetime import date

from kasica.web import create_app


class WebTestCase(unittest.TestCase):
    """Integracioni testovi veb sloja (Flask test klijent + privremena SQLite baza)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.app = create_app(os.path.join(self.tmp.name, "test.db"), today=lambda: date(2026, 12, 11))
        self.client = self.app.test_client()

    def tearDown(self):
        self.tmp.cleanup()

    def register(self, client=None, name="Petar", email="petar@example.com", password="tajna1234"):
        return (client or self.client).post(
            "/registracija", data={"name": name, "email": email, "password": password}, follow_redirects=True)

    def login(self, client=None, email="petar@example.com", password="tajna1234"):
        return (client or self.client).post(
            "/prijava", data={"email": email, "password": password}, follow_redirects=True)

    @staticmethod
    def text(response):
        return response.get_data(as_text=True)


class AuthPageTests(WebTestCase):
    """FZ1 i FZ2 preko veb interfejsa."""

    def test_goals_page_requires_login(self):  # TC55
        response = self.client.get("/ciljevi")
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.headers["Location"].endswith("/prijava"))

    def test_register_page_opens(self):
        response = self.client.get("/registracija")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Registracija", self.text(response))

    def test_registration_then_login_shows_goals_page(self):  # TC56
        self.assertIn("Nalog je napravljen", self.text(self.register()))
        page = self.text(self.login())
        self.assertIn("Moji ciljevi", page)
        self.assertIn("Petar", page)

    def test_wrong_password_shows_error(self):  # TC57
        self.register()
        self.assertIn("Pogrešan email ili lozinka", self.text(self.login(password="pogresna123")))

    def test_registration_error_is_shown(self):
        self.assertIn("najmanje 8", self.text(self.register(password="kratka")))

    def test_logout_requires_login_again(self):  # TC58
        self.register()
        self.login()
        self.client.get("/odjava")
        self.assertEqual(self.client.get("/ciljevi").status_code, 302)


class GoalPageTests(WebTestCase):
    """FZ3 - FZ9 preko veb interfejsa."""

    def setUp(self):
        super().setUp()
        self.register()
        self.login()

    def new_goal(self, name="Letovanje", target="120000", deadline="2027-12-11"):
        return self.client.post("/ciljevi/novi", data={"name": name, "target": target, "deadline": deadline},
                                follow_redirects=True)

    def test_created_goal_is_listed(self):  # TC59
        page = self.text(self.new_goal())
        self.assertIn("Letovanje", page)
        self.assertIn("Na putu", page)

    def test_invalid_goal_shows_error(self):  # TC60
        self.assertIn("veći od nule", self.text(self.new_goal(target="0")))

    def test_invalid_number_shows_error(self):
        self.assertIn("Neispravan iznos", self.text(self.new_goal(target="abc")))

    def test_invalid_date_shows_error(self):
        self.assertIn("Neispravan datum", self.text(self.new_goal(deadline="sutra")))

    def test_detail_shows_recommended_monthly_saving(self):  # TC61
        self.new_goal()
        page = self.text(self.client.get("/ciljevi/1"))
        self.assertIn("Preporučena mesečna štednja", page)
        self.assertIn("10.000,00", page)

    def test_deposit_updates_progress(self):  # TC62
        self.new_goal()
        page = self.text(self.client.post("/ciljevi/1/uplata", data={"amount": "30000"}, follow_redirects=True))
        self.assertIn("25,0%", page)
        self.assertIn("30.000,00", page)

    def test_amount_accepts_decimal_comma(self):
        self.new_goal()
        page = self.text(self.client.post("/ciljevi/1/uplata", data={"amount": "1500,50"}, follow_redirects=True))
        self.assertIn("1.500,50", page)

    def test_withdrawal_above_saved_shows_error(self):  # TC63
        self.new_goal()
        page = self.text(self.client.post("/ciljevi/1/povlacenje", data={"amount": "100"}, follow_redirects=True))
        self.assertIn("Nedovoljno sredstava", page)

    def test_other_user_gets_404(self):  # TC64
        self.new_goal()
        other = self.app.test_client()
        self.register(other, "Mika", "mika@example.com", "tajna5678")
        self.login(other, "mika@example.com", "tajna5678")
        self.assertEqual(other.get("/ciljevi/1").status_code, 404)
        self.assertEqual(other.post("/ciljevi/1/uplata", data={"amount": "5"}).status_code, 404)

    def test_calculator_shows_future_value(self):  # TC65
        page = self.text(self.client.get("/kalkulator?initial=0&monthly=1000&rate=12&months=12"))
        self.assertIn("12.682,50", page)

    def test_calculator_rejects_negative_months(self):
        page = self.text(self.client.get("/kalkulator?initial=0&monthly=1000&rate=12&months=-3"))
        self.assertIn("Broj meseci ne sme biti negativan", page)

    def test_deleted_goal_disappears(self):  # TC66
        self.new_goal()
        page = self.text(self.client.post("/ciljevi/1/obrisi", follow_redirects=True))
        self.assertNotIn("Letovanje", page)
        self.assertIn("Cilj je obrisan", page)
