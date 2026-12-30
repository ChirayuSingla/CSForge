"""Summarize practice history against the currently published judge fixtures."""

from dataclasses import dataclass

from sqlalchemy import func, select

from ..models.entities import Problem, ProblemAttempt
from ..modules.leetcode.bank import grading_signature


@dataclass
class PracticeProgress:
    attempts: int = 0
    passed_before: bool = False
    last_solved: str | None = None

    @property
    def status(self):
        if self.last_solved:
            return "solved"
        if self.passed_before:
            return "needs_revision"
        return "attempted" if self.attempts else "unsolved"


def practice_progress(db, problems=None):
    # Collapse retries in SQLite. The UI needs no runner output or private test payloads.
    attempt = ProblemAttempt
    signature = attempt.result["question_hash"].as_string()
    query = select(attempt.problem_id, attempt.status, signature, func.count(), func.max(attempt.created_at)).group_by(
        attempt.problem_id, attempt.status, signature
    )
    if problems is not None:
        query = query.where(attempt.problem_id.in_(problems))
    grouped = db.execute(query).all()
    passed = {key for key, status, *_ in grouped if status == "passed"}
    signatures = {}
    if passed:
        if problems is None:
            query = select(Problem.id, Problem.data).where(Problem.id.in_(passed))
            signatures = {key: grading_signature(data) for key, data in db.execute(query)}
        else:
            signatures = {key: grading_signature(problems[key].data) for key in passed}
    progress = {}
    for identity, status, saved, count, latest in grouped:
        row = progress.setdefault(identity, PracticeProgress())
        row.attempts += count
        if status == "passed":
            row.passed_before = True
            if identity in signatures and saved == signatures[identity]:
                row.last_solved = latest
    return progress
