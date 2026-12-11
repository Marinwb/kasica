import unittest

from kasica.auth import AuthError, AuthService
from kasica.db import connect, init_db


class LoginTests(unittest.TestCase):
    """FZ2: prijava korisnika."""

    def setUp(self):
        self.conn = connect(":memory:")
        init_db(self.conn)
        self.auth = AuthService(self.conn)
        self.user_id = self.auth.register("Petar", "petar@example.com", "tajna1234")

    def tearDown(self):
        self.conn.close()

    def test_valid_credentials_return_user(self):  # TC31
        user = self.auth.login("petar@example.com", "tajna1234")
        self.assertEqual((user.id, user.name, user.email), (self.user_id, "Petar", "petar@example.com"))

    def test_email_is_case_insensitive_and_trimmed(self):
        user = self.auth.login("  PETAR@Example.com ", "tajna1234")
        self.assertEqual(user.id, self.user_id)

    def test_wrong_password_rejected(self):  # TC32
        with self.assertRaises(AuthError):
            self.auth.login("petar@example.com", "pogresna123")

    def test_unknown_email_rejected(self):
        with self.assertRaises(AuthError):
            self.auth.login("nepoznat@example.com", "tajna1234")

    def test_empty_fields_rejected(self):  # TC33
        for email, password in (("", "tajna1234"), ("petar@example.com", ""), ("", "")):
            with self.assertRaises(AuthError):
                self.auth.login(email, password)

    def test_same_message_for_unknown_email_and_wrong_password(self):  # TC34
        with self.assertRaises(AuthError) as wrong_password:
            self.auth.login("petar@example.com", "pogresna123")
        with self.assertRaises(AuthError) as unknown_email:
            self.auth.login("nepoznat@example.com", "tajna1234")
        self.assertEqual(str(wrong_password.exception), str(unknown_email.exception))


if __name__ == "__main__":
    unittest.main()
