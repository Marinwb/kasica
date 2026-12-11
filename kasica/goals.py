"""Ciljevi štednje, uplate i povlačenja."""
from dataclasses import dataclass
from datetime import date
from typing import Optional

from .planning import (goal_status, monthly_saving_needed, months_until, progress_percent,
                       projected_date)

_GOALS_SQL = """
    SELECT g.*,
           COALESCE(SUM(CASE t.kind WHEN 'deposit' THEN t.amount ELSE -t.amount END), 0) AS saved,
           COALESCE(SUM(CASE t.kind WHEN 'deposit' THEN t.amount ELSE 0 END), 0) AS deposited
      FROM goals g LEFT JOIN transactions t ON t.goal_id = g.id
     WHERE g.user_id = ? {extra}
     GROUP BY g.id
     ORDER BY g.deadline, g.id
"""


KIND_DEPOSIT = "deposit"
KIND_WITHDRAWAL = "withdrawal"


class ValidationError(Exception):
    pass


class NotFoundError(Exception):
    pass


@dataclass(frozen=True)
class Goal:
    id: int
    name: str
    target_amount: float
    start_date: date
    deadline: date
    saved: float
    remaining: float
    progress: float
    months_left: int
    monthly_needed: float
    status: str
    avg_monthly: float
    projected: Optional[date]


@dataclass(frozen=True)
class Movement:
    id: int
    goal_id: int
    kind: str
    amount: float
    date: date
    note: str


class GoalService:
    def __init__(self, conn, today=date.today):
        self.conn = conn
        self.today = today

    def create_goal(self, user_id, name, target_amount, deadline):
        name = name.strip()
        if not name:
            raise ValidationError("Naziv cilja je obavezan")
        if target_amount <= 0:
            raise ValidationError("Ciljni iznos mora biti veći od nule")
        if deadline <= self.today():
            raise ValidationError("Rok mora biti posle današnjeg datuma")
        cur = self.conn.execute(
            "INSERT INTO goals (user_id, name, target_amount, start_date, deadline) VALUES (?, ?, ?, ?, ?)",
            (user_id, name, target_amount, self.today().isoformat(), deadline.isoformat()))
        self.conn.commit()
        return cur.lastrowid

    def list_goals(self, user_id):
        return [self._to_goal(row) for row in self._query(user_id)]

    def get_goal(self, user_id, goal_id):
        rows = self._query(user_id, goal_id)
        if not rows:
            raise NotFoundError("Cilj nije pronađen")
        return self._to_goal(rows[0])

    def deposit(self, user_id, goal_id, amount, note=""):
        """Evidentira uplatu na cilj (FZ4)."""
        self._check_amount(amount)
        self.get_goal(user_id, goal_id)
        return self._record(goal_id, KIND_DEPOSIT, amount, note)

    def withdraw(self, user_id, goal_id, amount, note=""):
        """Evidentira povlačenje; ne može se povući više nego što je ušteđeno."""
        self._check_amount(amount)
        goal = self.get_goal(user_id, goal_id)
        if amount > goal.saved:
            raise ValidationError("Nedovoljno sredstava na cilju")
        return self._record(goal_id, KIND_WITHDRAWAL, amount, note)

    @staticmethod
    def _check_amount(amount):
        if amount <= 0:
            raise ValidationError("Iznos mora biti veći od nule")

    def _record(self, goal_id, kind, amount, note):
        cur = self.conn.execute(
            "INSERT INTO transactions (goal_id, kind, amount, tx_date, note) VALUES (?, ?, ?, ?, ?)",
            (goal_id, kind, amount, self.today().isoformat(), note.strip()))
        self.conn.commit()
        return cur.lastrowid

    def summary(self, user_id):
        goals = self.list_goals(user_id)
        result = {"goals": len(goals), "total_saved": 0.0, "total_target": 0.0,
                  "monthly_needed_total": 0.0, "ostvaren": 0, "na_putu": 0, "kasni": 0, "istekao": 0}
        for goal in goals:
            result["total_saved"] += goal.saved
            result["total_target"] += goal.target_amount
            result[goal.status] += 1
            if goal.status in ("na_putu", "kasni"):
                result["monthly_needed_total"] += goal.monthly_needed
        for key in ("total_saved", "total_target", "monthly_needed_total"):
            result[key] = round(result[key], 2)
        return result

    def delete_goal(self, user_id, goal_id):
        self.get_goal(user_id, goal_id)
        self.conn.execute("DELETE FROM goals WHERE id = ?", (goal_id,))
        self.conn.commit()

    def history(self, user_id, goal_id):
        self.get_goal(user_id, goal_id)
        rows = self.conn.execute(
            "SELECT * FROM transactions WHERE goal_id = ? ORDER BY id DESC", (goal_id,)).fetchall()
        return [Movement(r["id"], r["goal_id"], r["kind"], r["amount"],
                         date.fromisoformat(r["tx_date"]), r["note"]) for r in rows]

    def _query(self, user_id, goal_id=None):
        sql = _GOALS_SQL.format(extra="AND g.id = ?" if goal_id is not None else "")
        params = (user_id,) if goal_id is None else (user_id, goal_id)
        return self.conn.execute(sql, params).fetchall()

    def _to_goal(self, row):
        """Pretvara red iz baze u Goal sa izračunatim vrednostima."""
        today = self.today()
        target = row["target_amount"]
        start = date.fromisoformat(row["start_date"])
        deadline = date.fromisoformat(row["deadline"])
        saved = round(row["saved"], 2)
        elapsed = max(1, months_until(start, today))
        avg_monthly = round(row["deposited"] / elapsed, 2)
        return Goal(row["id"], row["name"], target, start, deadline, saved, target - saved,
                    progress_percent(saved, target), months_until(today, deadline),
                    monthly_saving_needed(target, saved, today, deadline),
                    goal_status(saved, target, start, deadline, today),
                    avg_monthly, projected_date(saved, target, avg_monthly, today))
