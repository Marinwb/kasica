"""Poslovna logika štednje: rokovi, mesečna rata, napredak, status i kamata."""
from decimal import ROUND_CEILING, Decimal



def months_until(today, deadline):
    if deadline <= today:
        return 0
    months = (deadline.year - today.year) * 12 + (deadline.month - today.month)
    if deadline.day > today.day:
        months += 1
    return months


def monthly_saving_needed(target, saved, today, deadline):
    remaining = Decimal(str(target)) - Decimal(str(saved))
    if remaining <= 0:
        return 0.0
    months = months_until(today, deadline)
    if months == 0:
        return float(remaining)
    return float((remaining / months).quantize(Decimal("0.01"), rounding=ROUND_CEILING))
