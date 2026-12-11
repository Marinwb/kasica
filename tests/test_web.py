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
