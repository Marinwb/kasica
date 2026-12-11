"""Poslovna logika štednje: rokovi, mesečna rata, napredak, status i kamata."""
from decimal import ROUND_CEILING, ROUND_HALF_UP, Decimal

CENT = Decimal("0.01")


def _money(value):
    """Pretvara broj u Decimal bez grešaka binarnog zaokruživanja."""
    return Decimal(str(value))


def _to_float(value, rounding=ROUND_HALF_UP):
    """Zaokružuje na dve decimale i vraća float."""
    return float(value.quantize(CENT, rounding=rounding))


def months_until(today, deadline):
    """Broj mesečnih rata do roka; započeti mesec se računa kao pun."""
    if deadline <= today:
        return 0
    months = (deadline.year - today.year) * 12 + (deadline.month - today.month)
    if deadline.day > today.day:
        months += 1
    return months


def monthly_saving_needed(target, saved, today, deadline):
    """Koliko treba odvajati mesečno da bi se cilj ostvario do roka (FZ6)."""
    remaining = _money(target) - _money(saved)
    if remaining <= 0:
        return 0.0
    months = months_until(today, deadline)
    if months == 0:
        return _to_float(remaining)
    return _to_float(remaining / months, ROUND_CEILING)
