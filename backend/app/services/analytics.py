from collections import defaultdict
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from sqlalchemy import func, select

from ..models.entities import (
    Activity,
    Company,
    Interview,
    LessonAttempt,
    PlannerTask,
    Preference,
    Project,
    Revision,
    Topic,
)
from .common import serialize
from .practice import practice_progress


def profile(db):
    ranked = select(
        LessonAttempt.topic_id,
        LessonAttempt.score,
        func.count().over(partition_by=LessonAttempt.topic_id).label("total"),
        func.row_number()
        .over(
            partition_by=LessonAttempt.topic_id,
            order_by=(LessonAttempt.created_at.desc(), LessonAttempt.id.desc()),
        )
        .label("position"),
    ).subquery()
    query = (
        select(Topic.id, Topic.title, Topic.subject_id, func.avg(ranked.c.score), func.max(ranked.c.total))
        .join(ranked, ranked.c.topic_id == Topic.id)
        .where(ranked.c.position <= 3)
        .group_by(Topic.id, Topic.title, Topic.subject_id)
        .order_by(Topic.id)
    )
    return [
        {"id": identity, "title": title, "subject_id": subject, "score": round(score, 1), "attempts": count}
        for identity, title, subject, score, count in db.execute(query)
    ]


def dashboard(db, *, at=None):
    settings = db.get(Preference, "general")
    pref = settings.value if settings else {}
    zone = ZoneInfo(pref.get("timezone", "Asia/Kolkata"))
    today = (at or datetime.now(zone)).astimezone(zone).date()
    tomorrow = datetime.combine(today + timedelta(days=1), datetime.min.time(), zone)
    cutoff = tomorrow.astimezone(timezone.utc).isoformat()
    daily = defaultdict(int)
    active_dates = set()
    for created_at, points in db.execute(select(Activity.created_at, Activity.xp)):
        day = datetime.fromisoformat(created_at).astimezone(zone).date()
        daily[day] += points
        if points > 0:
            active_dates.add(day)
    streak, cursor = 0, today if today in active_dates else today - timedelta(days=1)
    while cursor in active_dates:
        streak += 1
        cursor -= timedelta(days=1)
    proficiency = profile(db)
    week_start = datetime.combine(today - timedelta(days=6), datetime.min.time(), zone)
    progress = practice_progress(db)
    solves = [row.last_solved for row in progress.values() if row.last_solved]
    solved = len(solves)
    weekly_solved = sum(week_start <= datetime.fromisoformat(stamp).astimezone(zone) < tomorrow for stamp in solves)
    completed = db.scalar(select(func.count(LessonAttempt.topic_id.distinct())).where(LessonAttempt.score >= 80))
    xp = sum(daily.values())
    weak = sorted([p for p in proficiency if p["score"] < 80], key=lambda p: p["score"])
    due = (
        select(Revision, Topic.title)
        .join(Topic, Revision.topic_id == Topic.id)
        .where(Revision.due_at < cutoff)
        .order_by(Revision.due_at, Revision.topic_id)
    )
    revisions = [{**serialize(row), "title": title} for row, title in db.execute(due)]
    targets = [serialize(c) for c in db.scalars(select(Company).where(Company.targeted))]
    recent = select(Activity).order_by(Activity.created_at.desc(), Activity.id.desc()).limit(8)
    planner = select(PlannerTask).where(PlannerTask.date == str(today))
    return {
        "today": str(today),
        "xp": xp,
        "level": 1 + xp // 250,
        "daily_xp": daily[today],
        "streak": streak,
        "solved": solved,
        "weekly_solved": weekly_solved,
        "attempted": len(progress),
        "lessons_completed": completed,
        "project_count": db.scalar(select(func.count()).select_from(Project)),
        "interviews_completed": db.scalar(select(func.count()).where(Interview.status == "completed")),
        "proficiency": proficiency,
        "weak_topics": weak,
        "revisions": revisions,
        "targets": targets,
        "weekly": [
            {"date": str(today - timedelta(days=i)), "xp": daily[today - timedelta(days=i)]} for i in reversed(range(7))
        ],
        "recent": [serialize(a) for a in db.scalars(recent)],
        "planner": [serialize(t) for t in db.scalars(planner)],
        "achievements": [
            {
                "title": "First principles",
                "description": "Pass your first lesson assessment",
                "unlocked": bool(completed),
            },
            {
                "title": "Problem solver",
                "description": "Pass all tests on a practice problem",
                "unlocked": bool(solved),
            },
            {
                "title": "Finding your rhythm",
                "description": "Earn learning XP on three consecutive days",
                "unlocked": streak >= 3,
            },
        ],
        "recommendations": (
            [
                {
                    "title": f"Revisit {w['title']}",
                    "reason": f"Your last assessments average {w['score']}%.",
                    "href": f"/academy/{w['id']}",
                }
                for w in weak[:3]
            ]
            or [
                {
                    "title": "Start with Big-O",
                    "reason": "Take the Big-O assessment to establish your first topic score.",
                    "href": "/academy/big-o",
                }
                if not proficiency
                else {
                    "title": "Practice a problem",
                    "reason": "Your assessed topics average at least 80% each. Try applying one in code.",
                    "href": "/practice",
                }
            ]
        ),
        "score_explanation": "Topic proficiency = mean of your last three assessment scores. Assessment pass requires 80%; topic mastery also requires current lesson and verified practice evidence. Company readiness uses assessed topic coverage; unassessed topics count as zero.",
    }
