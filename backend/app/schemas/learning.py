"""Content publication contracts. Structural validation is not a claim of pedagogical completeness."""

import ast
import json
from typing import Literal
from urllib.parse import urlparse

from pydantic import BaseModel, Field, field_validator, model_serializer, model_validator

from .projects import safe_path

Tier = Literal["beginner", "intermediate", "advanced", "expert"]
Language = Literal["c", "cpp", "csharp", "python", "java", "sql", "mongodb"]


class Source(BaseModel):
    title: str = Field(min_length=5, max_length=200)
    url: str

    @field_validator("url")
    @classmethod
    def safe_url(cls, value):
        parsed = urlparse(value)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username:
            raise ValueError("References must use credential-free HTTPS URLs")
        return value


class ExplanationSection(BaseModel):
    kind: Literal[
        "meaning",
        "motivation",
        "internals",
        "when",
        "tradeoffs",
        "alternatives",
        "mistakes",
        "applications",
        "interview",
    ]
    title: str = Field(min_length=5, max_length=150)
    body: str = Field(min_length=120, max_length=20000)


class WorkedExample(BaseModel):
    title: str = Field(min_length=5)
    input: str
    steps: list[str] = Field(min_length=3, max_length=30)
    output: str
    explanation: str = Field(min_length=100)


class Implementation(BaseModel):
    language: Language
    filename: str
    code: str = Field(min_length=20, max_length=50000)
    stdin: str = ""
    expected: str | None = None
    explanation: str = Field(min_length=100)
    checker: Literal["exact", "json"] = "exact"

    @model_serializer(mode="wrap")
    def serialize_checker(self, handler):
        data = handler(self)
        # Preserve hashes of existing exact-output content and backup records.
        if self.checker == "exact":
            data.pop("checker", None)
        return data

    @model_validator(mode="after")
    def syntax(self):
        if self.language in {"sql", "mongodb"}:
            expected = "query.sql" if self.language == "sql" else "query.json"
            if self.filename != expected:
                raise ValueError("Use the declared database example filename")
            if self.language == "mongodb":
                json.loads(self.code)
        else:
            safe_path(self.filename)
        if self.language == "python":
            try:
                ast.parse(self.code)
            except SyntaxError as exc:
                raise ValueError("Python example contains invalid syntax") from exc
        return self


class Complexity(BaseModel):
    applicable: bool = True
    input_size: str = Field(min_length=30)
    time: str
    auxiliary_space: str
    total_space: str
    derivation: list[str] = Field(min_length=3)
    cases: str = Field(min_length=100)
    assumptions: str = Field(min_length=60)


class Question(BaseModel):
    kind: Literal["predict", "fill", "debug", "mcq", "assessment", "complexity", "explain", "select-structure"]
    prompt: str = Field(min_length=15)
    choices: list[str] = Field(min_length=2, max_length=6)
    answer: int = Field(ge=0)
    explanation: str = Field(min_length=40)

    @model_validator(mode="after")
    def correct(self):
        if self.answer >= len(self.choices) or len(set(self.choices)) != len(self.choices):
            raise ValueError("Quiz needs a valid answer and distinct choices")
        return self


class JudgedCase(BaseModel):
    stdin: str = Field(max_length=60000)
    expected: str = Field(max_length=60000)
    hidden: bool = False


class Simulation(BaseModel):
    kind: Literal["trace", "array", "growth", "loop-count", "recursion-tree", "dynamic-array"]
    cells: list[str | int | float] = Field(default_factory=list, max_length=100)
    steps: list[str] = Field(default_factory=list, max_length=100)
    variant: Literal["linear", "quadratic", "triangular", "halving"] = "linear"
    branches: int = Field(default=2, ge=2, le=3)

    @model_validator(mode="after")
    def valid_trace(self):
        if self.kind in {"trace", "array"} and (not self.cells or not self.steps):
            raise ValueError("A trace needs nonempty cells and steps")
        return self


class CodeTask(BaseModel):
    id: str = Field(pattern=r"^[a-z][a-z0-9-]{0,79}$")
    title: str
    kind: Literal["write", "fill", "debug", "optimize"]
    instructions: str = Field(min_length=100)
    starter: dict[Literal["c", "cpp", "csharp", "python", "java"], str]
    tests: list[JudgedCase] = Field(min_length=3, max_length=10)
    concepts: list[str] = Field(min_length=1)
    feedback: str = Field(min_length=100)
    reference: dict[Literal["c", "cpp", "csharp", "python", "java"], str] = Field(default_factory=dict)
    checker: Literal["exact", "json"] = "exact"

    @model_validator(mode="after")
    def fixtures(self):
        if not self.starter or any(not code.strip() or len(code) > 50000 for code in self.starter.values()):
            raise ValueError("Each exercise needs bounded starter code")
        if len({t.stdin for t in self.tests}) != len(self.tests):
            raise ValueError("Coding fixture inputs must be distinct")
        if not any(t.hidden for t in self.tests) or not any(not t.hidden for t in self.tests):
            raise ValueError("Include both visible and hidden coding tests")
        return self


class LessonContent(BaseModel):
    schema_version: Literal[2] = 2
    summary: str = Field(min_length=100)
    objectives: list[str] = Field(min_length=3)
    sections: list[ExplanationSection] = Field(min_length=9)
    examples: list[WorkedExample] = Field(min_length=2)
    implementations: list[Implementation] = Field(min_length=1)
    complexity: Complexity
    simulation: Simulation
    quiz: list[Question] = Field(min_length=5, max_length=20)
    code_tasks: list[CodeTask] = Field(default_factory=list)
    database_exercises: list[str] = Field(default_factory=list)
    practice: list[str] = Field(default_factory=list)
    references: list[Source] = Field(min_length=1)
    revision: list[str] = Field(min_length=3)
    provenance: str = "Original CSForge educational content; AI-assisted authoring, validated structure and separately tested examples."

    @model_validator(mode="after")
    def coverage(self):
        required = {
            "meaning",
            "motivation",
            "internals",
            "when",
            "tradeoffs",
            "alternatives",
            "mistakes",
            "applications",
            "interview",
        }
        if len(self.sections) != 9 or {s.kind for s in self.sections} != required:
            raise ValueError("Every explanation dimension must be present exactly once")
        if len({q.prompt for q in self.quiz}) != len(self.quiz):
            raise ValueError("Repeated quiz prompts are not allowed")
        if len({t.id for t in self.code_tasks}) != len(self.code_tasks):
            raise ValueError("Coding task identifiers must be unique within a lesson")
        if not self.code_tasks and not self.database_exercises:
            raise ValueError("A published lesson needs an actual coding or database exercise")
        return self


class LearningContext(BaseModel):
    company_id: str | None = Field(default=None, max_length=64)
    role: str = Field(default="Software engineering", min_length=1, max_length=200)


class UnitAssessment(LearningContext):
    answers: list[int] = Field(min_length=1, max_length=20)
    elapsed_seconds: int = Field(default=0, ge=0, le=14400)


class EvidenceInput(LearningContext):
    stage: Literal["concept", "theory", "implementation", "examples", "visualization", "complexity", "revision"]
    reflection: str = Field(min_length=20, max_length=4000)
