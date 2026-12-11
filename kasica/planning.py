"""Poslovna logika štednje: rokovi, mesečna rata, napredak, status i kamata."""


def months_until(today, deadline):
    if deadline <= today:
        return 0
    months = (deadline.year - today.year) * 12 + (deadline.month - today.month)
    if deadline.day > today.day:
        months += 1
    return months


def monthly_saving_needed(target, saved, today, deadline):
    remaining = target - saved
    if remaining <= 0:
        return 0.0
    return remaining / months_until(today, deadline)
