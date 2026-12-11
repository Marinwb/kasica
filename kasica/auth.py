"""Registracija korisnika (FZ1)."""
import hashlib
import os
import re
import sqlite3

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD_LENGTH = 8
PBKDF2_ROUNDS = 100_000


class AuthError(Exception):
    pass


def _validate_registration(name, email, password):
    """Proverava podatke za registraciju i vraća očišćeno ime i email."""
    name, email = name.strip(), email.strip().lower()
    if not name:
        raise AuthError("Ime je obavezno")
    if not EMAIL_PATTERN.match(email):
        raise AuthError("Neispravan email")
    if len(password) < MIN_PASSWORD_LENGTH:
        raise AuthError("Lozinka mora imati najmanje 8 karaktera")
    return name, email


def _hash_password(password, salt=None):
    """PBKDF2-SHA256 sa nasumičnom solju; vraća 'so$hash' u heksadecimalnom zapisu."""
    salt = salt if salt is not None else os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ROUNDS)
    return salt.hex() + "$" + digest.hex()


class AuthService:
    def __init__(self, conn):
        self.conn = conn

    def register(self, name, email, password):
        name, email = _validate_registration(name, email, password)
        try:
            cur = self.conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, _hash_password(password)))
        except sqlite3.IntegrityError:
            raise AuthError("Nalog sa ovim emailom već postoji")
        self.conn.commit()
        return cur.lastrowid
