from collections import defaultdict
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from ..models.entities import (
    Activity,
    Company,
    Interview,
    LessonAttempt,
    PlannerTask,
    Preference,
    ProblemAttempt,
    Project,
    Revision,
    Topic,
)
from .common import all_rows, serialize


def profile(db):
    attempts = sorted(all_rows(db, LessonAttempt), key=lambda attempt: attempt.created_at)
    results = defaultdict(list)
    for attempt in attempts:
        results[attempt.topic_id].append(attempt.score)
    topics = {t.id: t for t in all_rows(db, Topic)}
    return [
        {
            "id": key,
            "title": topics[key].title,
            "subject_id": topics[key].subject_id,
            "score": round(sum(scores[-3:]) / len(scores[-3:]), 1),
            "attempts": len(scores),
        }
        for key, scores in results.items()
    ]


def dashboard(db):
    settings = db.get(Preference, "general")
    pref = settings.value if settings else {}
    zone = ZoneInfo(pref.get("timezone", "Asia/Kolkata"))
    today = datetime.now(zone).date()
    activities = sorted(all_rows(db, Activity), key=lambda a: a.created_at)
    daily = defaultdict(int)
    active_dates = set()
    for activity in activities:
        day = datetime.fromisoformat(activity.created_at).astimezone(zone).date()
        daily[day] += activity.xp
        if activity.xp > 0:
            active_dates.add(day)
    streak, cursor = 0, today if today in active_dates else today - timedelta(days=1)
    while cursor in active_dates:
        streak += 1
        cursor -= timedelta(days=1)
    proficiency = profile(db)
    problems = all_rows(db, ProblemAttempt)
    solved = {p.problem_id for p in problems if p.status == "passed"}
    weekly_solved = {
        p.problem_id
        for p in problems
        if p.status == "passed"
        and datetime.fromisoformat(p.created_at).astimezone(zone).date() >= today - timedelta(days=6)
    }
    completed = {a.topic_id for a in all_rows(db, LessonAttempt) if a.score >= 80}
    xp = sum(a.xp for a in activities)
    weak = sorted([p for p in proficiency if p["score"] < 80], key=lambda p: p["score"])
    revisions = [serialize(r) for r in all_rows(db, Revision) if r.due_at[:10] <= str(today)]
    for revision in revisions:
        topic = db.get(Topic, revision["topic_id"])
        revision["title"] = topic.title
    targets = [serialize(c) for c in all_rows(db, Company) if c.targeted]
    interviews = [i for i in all_rows(db, Interview) if i.status == "completed"]
    return {
        "today": str(today),
        "xp": xp,
        "level": 1 + xp // 250,
        "daily_xp": daily[today],
        "streak": streak,
        "solved": len(solved),
        "weekly_solved": len(weekly_solved),
        "attempted": len({p.problem_id for p in problems}),
        "lessons_completed": len(completed),
        "project_count": len(all_rows(db, Project)),
        "interviews_completed": len(interviews),
        "proficiency": proficiency,
        "weak_topics": weak,
        "revisions": revisions,
        "targets": targets,
        "weekly": [
            {"date": str(today - timedelta(days=i)), "xp": daily[today - timedelta(days=i)]} for i in reversed(range(7))
        ],
        "recent": [serialize(a) for a in reversed(activities[-8:])],
        "planner": [serialize(t) for t in all_rows(db, PlannerTask) if t.date == str(today)],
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
                    "title": "Build a strong foundation",
                    "reason": "Take the Big-O assessment to establish your first proficiency score.",
                    "href": "/academy/big-o",
                }
            ]
        ),
        "score_explanation": "Topic proficiency = mean of your last three assessment scores. Assessment pass requires 80%; topic mastery also requires current lesson and verified practice evidence. Company readiness uses assessed topic coverage; unassessed topics count as zero.",
    }
