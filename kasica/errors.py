"""Zajednički izuzeci aplikacije."""


class AuthError(Exception):
    """Neispravna registracija ili prijava."""


class ValidationError(Exception):
    """Neispravni ulazni podaci."""


class NotFoundError(Exception):
    """Traženi objekat ne postoji ili ne pripada korisniku."""
