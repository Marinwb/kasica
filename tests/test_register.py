import unittest

from kasica.auth import AuthError, AuthService
from kasica.db import connect, init_db


class RegisterTests(unittest.TestCase):
    """FZ1: registracija korisnika."""

    def setUp(self):
        self.conn = connect(":memory:")
        init_db(self.conn)
        self.auth = AuthService(self.conn)

    def tearDown(self):
        self.conn.close()

    def test_valid_registration_returns_id(self):  # TC25
        user_id = self.auth.register("Petar", "petar@example.com", "tajna1234")
        self.assertGreater(user_id, 0)

    def test_duplicate_email_rejected_ignoring_case(self):  # TC26
        self.auth.register("Petar", "petar@example.com", "tajna1234")
        with self.assertRaises(AuthError):
            self.auth.register("Drugi", "PETAR@example.com", "tajna5678")

    def test_invalid_email_rejected(self):  # TC27
        for email in ("petar", "petar@", "@example.com", "pe tar@example.com"):
            with self.assertRaises(AuthError, msg=email):
                self.auth.register("Petar", email, "tajna1234")

    def test_short_password_rejected(self):  # TC28
        with self.assertRaises(AuthError):
            self.auth.register("Petar", "petar@example.com", "1234567")

    def test_empty_name_rejected(self):
        with self.assertRaises(AuthError):
            self.auth.register("   ", "petar@example.com", "tajna1234")

    def test_password_is_not_stored_in_plain_text(self):  # TC29
        self.auth.register("Petar", "petar@example.com", "tajna1234")
        stored = self.conn.execute("SELECT password_hash FROM users").fetchone()[0]
        self.assertNotIn("tajna1234", stored)

    def test_same_password_gets_different_hashes(self):  # TC30
        self.auth.register("Petar", "petar@example.com", "tajna1234")
        self.auth.register("Mika", "mika@example.com", "tajna1234")
        hashes = [r[0] for r in self.conn.execute("SELECT password_hash FROM users")]
        self.assertNotEqual(hashes[0], hashes[1])


if __name__ == "__main__":
    unittest.main()
