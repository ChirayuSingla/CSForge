from datetime import datetime, timezone

from sqlalchemy import JSON, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from ..database.session import Base


def now():
    return datetime.now(timezone.utc).isoformat()


class Preference(Base):
    __tablename__ = "preferences"
    key: Mapped[str] = mapped_column(primary_key=True)
    value: Mapped[dict] = mapped_column(JSON)


class Project(Base):
    __tablename__ = "projects"
    id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str]
    language: Mapped[str]
    created_at: Mapped[str] = mapped_column(default=now)
    updated_at: Mapped[str] = mapped_column(default=now)


class ProjectFile(Base):
    __tablename__ = "project_files"
    __table_args__ = (UniqueConstraint("project_id", "path"),)
    id: Mapped[str] = mapped_column(primary_key=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    path: Mapped[str]
    content: Mapped[str]


class CodeVersion(Base):
    __tablename__ = "code_versions"
    id: Mapped[str] = mapped_column(primary_key=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    files: Mapped[list] = mapped_column(JSON)
    reason: Mapped[str]
    created_at: Mapped[str] = mapped_column(default=now)


class Review(Base):
    __tablename__ = "reviews"
    id: Mapped[str] = mapped_column(primary_key=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    data: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[str] = mapped_column(default=now)


class Run(Base):
    __tablename__ = "runs"
    id: Mapped[str] = mapped_column(primary_key=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    result: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[str] = mapped_column(default=now)


class Subject(Base):
    __tablename__ = "subjects"
    id: Mapped[str] = mapped_column(primary_key=True)
    title: Mapped[str]
    description: Mapped[str]
    position: Mapped[int]


class Topic(Base):
    __tablename__ = "topics"
    id: Mapped[str] = mapped_column(primary_key=True)
    subject_id: Mapped[str] = mapped_column(ForeignKey("subjects.id"))
    title: Mapped[str]
    level: Mapped[str]
    position: Mapped[int]
    content: Mapped[dict] = mapped_column(JSON)


class LessonAttempt(Base):
    __tablename__ = "lesson_attempts"
    id: Mapped[str] = mapped_column(primary_key=True)
    topic_id: Mapped[str] = mapped_column(ForeignKey("topics.id"))
    answers: Mapped[list] = mapped_column(JSON)
    score: Mapped[float]
    created_at: Mapped[str] = mapped_column(default=now)


class Problem(Base):
    __tablename__ = "problems"
    id: Mapped[str] = mapped_column(primary_key=True)
    title: Mapped[str]
    difficulty: Mapped[str]
    topic: Mapped[str]
    pattern: Mapped[str]
    data: Mapped[dict] = mapped_column(JSON)


class ProblemAttempt(Base):
    __tablename__ = "problem_attempts"
    id: Mapped[str] = mapped_column(primary_key=True)
    problem_id: Mapped[str] = mapped_column(ForeignKey("problems.id"))
    project_id: Mapped[str | None] = mapped_column(ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    status: Mapped[str]
    result: Mapped[dict] = mapped_column(JSON)
    hints_used: Mapped[int] = mapped_column(default=0)
    created_at: Mapped[str] = mapped_column(default=now)


class Company(Base):
    __tablename__ = "companies"
    id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str]
    data: Mapped[dict] = mapped_column(JSON)
    targeted: Mapped[bool] = mapped_column(default=False)


class Interview(Base):
    __tablename__ = "interviews"
    id: Mapped[str] = mapped_column(primary_key=True)
    mode: Mapped[str]
    topic: Mapped[str]
    duration_minutes: Mapped[int]
    status: Mapped[str] = mapped_column(default="active")
    data: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[str] = mapped_column(default=now)
    completed_at: Mapped[str | None] = mapped_column(nullable=True)


class Activity(Base):
    __tablename__ = "activities"
    id: Mapped[str] = mapped_column(primary_key=True)
    kind: Mapped[str]
    title: Mapped[str]
    topic: Mapped[str]
    xp: Mapped[int]
    reference: Mapped[str] = mapped_column(default="")
    created_at: Mapped[str] = mapped_column(default=now)


class Revision(Base):
    __tablename__ = "revisions"
    topic_id: Mapped[str] = mapped_column(ForeignKey("topics.id"), primary_key=True)
    due_at: Mapped[str]
    interval_days: Mapped[int]
    last_score: Mapped[float]


class Bookmark(Base):
    __tablename__ = "bookmarks"
    __table_args__ = (UniqueConstraint("kind", "reference"),)
    id: Mapped[str] = mapped_column(primary_key=True)
    kind: Mapped[str]
    reference: Mapped[str]


class Note(Base):
    __tablename__ = "notes"
    id: Mapped[str] = mapped_column(primary_key=True)
    title: Mapped[str]
    content: Mapped[str]
    updated_at: Mapped[str] = mapped_column(default=now)


class PlannerTask(Base):
    __tablename__ = "planner_tasks"
    id: Mapped[str] = mapped_column(primary_key=True)
    title: Mapped[str]
    date: Mapped[str]
    minutes: Mapped[int]
    completed: Mapped[bool] = mapped_column(default=False)


class CourseModule(Base):
    __tablename__ = "course_modules"
    id: Mapped[str] = mapped_column(primary_key=True)
    subject_id: Mapped[str] = mapped_column(ForeignKey("subjects.id"))
    title: Mapped[str]
    tier: Mapped[str]
    position: Mapped[int]
    outcomes: Mapped[list] = mapped_column(JSON)


class TopicPlacement(Base):
    __tablename__ = "topic_placements"
    topic_id: Mapped[str] = mapped_column(ForeignKey("topics.id"), primary_key=True)
    module_id: Mapped[str] = mapped_column(ForeignKey("course_modules.id"))
    prerequisites: Mapped[list] = mapped_column(JSON)
    subtopics: Mapped[list] = mapped_column(JSON)
    objectives: Mapped[list] = mapped_column(JSON)
    position: Mapped[int]


class LessonUnit(Base):
    __tablename__ = "lesson_units"
    id: Mapped[str] = mapped_column(primary_key=True)
    topic_id: Mapped[str] = mapped_column(ForeignKey("topics.id"))
    title: Mapped[str]
    tier: Mapped[str]
    position: Mapped[int]
    revision: Mapped[int] = mapped_column(default=1)
    managed: Mapped[bool] = mapped_column(default=True)
    content_hash: Mapped[str]
    content: Mapped[dict] = mapped_column(JSON)
    updated_at: Mapped[str] = mapped_column(default=now)
    publication_state: Mapped[str] = mapped_column(default="generated")
    publication: Mapped[dict] = mapped_column(JSON, default=dict)
    published_at: Mapped[str | None] = mapped_column(nullable=True)


class LessonDraft(Base):
    __tablename__ = "lesson_drafts"
    id: Mapped[str] = mapped_column(primary_key=True)
    unit_id: Mapped[str]
    topic_id: Mapped[str] = mapped_column(ForeignKey("topics.id"))
    title: Mapped[str]
    tier: Mapped[str]
    content_hash: Mapped[str]
    content: Mapped[dict] = mapped_column(JSON)
    state: Mapped[str] = mapped_column(default="generated")
    review: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[str] = mapped_column(default=now)


class ContentRevision(Base):
    __tablename__ = "content_revisions"
    id: Mapped[str] = mapped_column(primary_key=True)
    unit_id: Mapped[str] = mapped_column(ForeignKey("lesson_units.id"))
    revision: Mapped[int]
    content: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[str] = mapped_column(default=now)


class LearningEvidence(Base):
    __tablename__ = "learning_evidence"
    id: Mapped[str] = mapped_column(primary_key=True)
    topic_id: Mapped[str] = mapped_column(ForeignKey("topics.id"))
    unit_id: Mapped[str | None] = mapped_column(ForeignKey("lesson_units.id"), nullable=True)
    stage: Mapped[str]
    context: Mapped[str]
    data: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[str] = mapped_column(default=now)


class LearningReward(Base):
    __tablename__ = "learning_rewards"
    key: Mapped[str] = mapped_column(primary_key=True)
    xp: Mapped[int]
    created_at: Mapped[str] = mapped_column(default=now)


class ProblemTopic(Base):
    __tablename__ = "problem_topics"
    __table_args__ = (UniqueConstraint("problem_id", "topic_id"),)
    id: Mapped[str] = mapped_column(primary_key=True)
    problem_id: Mapped[str] = mapped_column(ForeignKey("problems.id"))
    topic_id: Mapped[str] = mapped_column(ForeignKey("topics.id"))
    exercise_type: Mapped[str]


class PracticeSession(Base):
    __tablename__ = "practice_sessions"
    id: Mapped[str] = mapped_column(primary_key=True)
    problem_id: Mapped[str] = mapped_column(ForeignKey("problems.id"))
    project_id: Mapped[str] = mapped_column(ForeignKey("projects.id", ondelete="CASCADE"))
    context: Mapped[str]
    hints_used: Mapped[int] = mapped_column(default=0)
    started_at: Mapped[str] = mapped_column(default=now)
    elapsed_seconds: Mapped[int] = mapped_column(default=0)
    state: Mapped[str] = mapped_column(default="active")


class DatabaseWorkspace(Base):
    __tablename__ = "database_workspaces"
    id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str]
    kind: Mapped[str]
    snapshot: Mapped[dict] = mapped_column(JSON)
    revision: Mapped[int] = mapped_column(default=0)
    created_at: Mapped[str] = mapped_column(default=now)
    updated_at: Mapped[str] = mapped_column(default=now)


class DatabaseQueryAttempt(Base):
    __tablename__ = "database_query_attempts"
    id: Mapped[str] = mapped_column(primary_key=True)
    workspace_id: Mapped[str] = mapped_column(ForeignKey("database_workspaces.id", ondelete="CASCADE"))
    exercise_id: Mapped[str | None] = mapped_column(nullable=True)
    query: Mapped[str]
    result: Mapped[dict] = mapped_column(JSON)
    context: Mapped[str]
    created_at: Mapped[str] = mapped_column(default=now)
