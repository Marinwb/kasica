"""Registracija korisnika."""
import hashlib
import os
import re
import sqlite3


class AuthError(Exception):
    pass


class AuthService:
    def __init__(self, conn):
        self.conn = conn

    def register(self, name, email, password):
        name = name.strip()
        email = email.strip().lower()
        if not name:
            raise AuthError("Ime je obavezno")
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            raise AuthError("Neispravan email")
        if len(password) < 8:
            raise AuthError("Lozinka mora imati najmanje 8 karaktera")
        salt = os.urandom(16).hex()
        digest = hashlib.sha256((salt + password).encode("utf-8")).hexdigest()
        try:
            cur = self.conn.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, salt + "$" + digest))
        except sqlite3.IntegrityError:
            raise AuthError("Nalog sa ovim emailom već postoji")
        self.conn.commit()
        return cur.lastrowid
