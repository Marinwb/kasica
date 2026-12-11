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


STATUS_ACHIEVED = "ostvaren"
STATUS_ON_TRACK = "na_putu"
STATUS_BEHIND = "kasni"
STATUS_EXPIRED = "istekao"


def progress_percent(saved, target):
    """Procenat ostvarenja cilja u opsegu 0-100 (FZ5)."""
    if target <= 0:
        raise ValueError("Ciljni iznos mora biti veći od nule")
    percent = _money(saved) / _money(target) * 100
    percent = max(Decimal(0), min(percent, Decimal(100)))
    return float(percent.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def expected_saved(target, start, deadline, today):
    """Iznos koji bi do danas trebalo da bude ušteđen po linearnom planu."""
    total_days = (deadline - start).days
    if total_days <= 0:
        return float(target)
    elapsed = min(max((today - start).days, 0), total_days)
    return _to_float(_money(target) * elapsed / total_days)


def goal_status(saved, target, start, deadline, today):
    """Status cilja: ostvaren, istekao, na putu ili kasni (FZ7)."""
    if saved >= target:
        return STATUS_ACHIEVED
    if deadline < today:
        return STATUS_EXPIRED
    on_track = saved >= expected_saved(target, start, deadline, today)
    return STATUS_ON_TRACK if on_track else STATUS_BEHIND
