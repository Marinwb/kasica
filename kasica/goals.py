"""Ciljevi štednje."""
from dataclasses import dataclass
from datetime import date

from .planning import goal_status, monthly_saving_needed, months_until, progress_percent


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
        rows = self.conn.execute(
            "SELECT * FROM goals WHERE user_id = ? ORDER BY deadline, id", (user_id,)).fetchall()
        return [self._to_goal(row) for row in rows]

    def get_goal(self, user_id, goal_id):
        row = self.conn.execute(
            "SELECT * FROM goals WHERE id = ? AND user_id = ?", (goal_id, user_id)).fetchone()
        if row is None:
            raise NotFoundError("Cilj nije pronađen")
        return self._to_goal(row)

    def _to_goal(self, row):
        """Pretvara red iz baze u Goal sa izračunatim vrednostima."""
        today = self.today()
        target = row["target_amount"]
        start = date.fromisoformat(row["start_date"])
        deadline = date.fromisoformat(row["deadline"])
        saved = 0.0
        return Goal(row["id"], row["name"], target, start, deadline, saved, target - saved,
                    progress_percent(saved, target), months_until(today, deadline),
                    monthly_saving_needed(target, saved, today, deadline),
                    goal_status(saved, target, start, deadline, today))
