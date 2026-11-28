"""Small authoring helpers; lesson prose and exercises remain individually authored."""

import hashlib

from ...schemas.learning import LessonContent

ALGORITHMS = {
    "title": "MIT 6.006: algorithms and analysis",
    "url": "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-spring-2020/",
}
PYTHON = {"title": "Python tutorial and language reference", "url": "https://docs.python.org/3.12/tutorial/"}
SQLITE = {"title": "SQLite query language documentation", "url": "https://www.sqlite.org/lang.html"}
MONGO = {
    "title": "MongoDB aggregation pipeline documentation",
    "url": "https://www.mongodb.com/docs/manual/core/aggregation-pipeline/",
}
KINDS = [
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
TITLES = [
    "What the concept means",
    "Why this tool exists",
    "How it works internally",
    "When to use it—and its limits",
    "Advantages and costs",
    "Alternative approaches",
    "Mistakes to watch for",
    "Applications in real systems",
    "Interview reasoning",
]


def question(kind, prompt, choices, answer, explanation):
    rotation = int(hashlib.sha256(prompt.encode()).hexdigest()[:8], 16) % len(choices)
    return dict(
        kind=kind,
        prompt=prompt,
        choices=choices[rotation:] + choices[:rotation],
        answer=(answer - rotation) % len(choices),
        explanation=explanation,
    )


def example(title, values, steps, output, explanation):
    return dict(title=title, input=values, steps=steps, output=output, explanation=explanation)


def implementation(language, code, stdin, expected, explanation, checker="exact"):
    names = {
        "python": "main.py",
        "c": "main.c",
        "cpp": "main.cpp",
        "csharp": "Program.cs",
        "java": "Main.java",
        "sql": "query.sql",
        "mongodb": "query.json",
    }
    result = dict(
        language=language, filename=names[language], code=code, stdin=stdin, expected=expected, explanation=explanation
    )
    if checker != "exact":
        result["checker"] = checker
    return result


def task(identity, title, instructions, cases, feedback, kind="write", starter=None, concepts=None):
    return dict(
        id=identity,
        title=title,
        kind=kind,
        instructions=instructions,
        starter=starter or {"python": "# Read stdin and implement the required program.\n"},
        tests=[{"stdin": i, "expected": o, "hidden": n >= 2} for n, (i, o) in enumerate(cases)],
        concepts=concepts or [title],
        feedback=feedback,
    )


def unit(
    identity,
    topic,
    title,
    tier,
    summary,
    sections,
    examples,
    implementations,
    complexity,
    quiz,
    code_tasks=None,
    simulation=None,
    practice=None,
    references=None,
    database_exercises=None,
):
    content = {
        "summary": summary,
        "objectives": [
            f"Explain {title.lower()} with precise assumptions.",
            "Trace the worked examples and justify each transition.",
            "Demonstrate the idea through the graded exercise and diagnose a boundary case.",
        ],
        "sections": [
            {"kind": kind, "title": heading, "body": body} for kind, heading, body in zip(KINDS, TITLES, sections)
        ],
        "examples": examples,
        "implementations": implementations,
        "complexity": complexity,
        "quiz": quiz,
        "code_tasks": code_tasks or [],
        "simulation": simulation
        or {
            "kind": "trace",
            "cells": [1, 2, 3],
            "steps": [
                "Start from the stated input and assumptions.",
                "Apply the transition while maintaining the invariant.",
                "Compare the final result to the required output.",
            ],
        },
        "practice": practice or [],
        "references": references or [ALGORITHMS],
        "database_exercises": database_exercises or [],
        "revision": [
            "Reconstruct the main invariant without reading the lesson.",
            "Work a different small example and identify a failing boundary case.",
            "Re-derive the time and auxiliary-space bounds, stating the cost model.",
        ],
    }
    # Run the publication contract here, with an error tied to this authored unit.
    try:
        validated = LessonContent.model_validate(content).model_dump()
    except Exception as exc:
        raise ValueError(f"Invalid authored lesson {identity}: {exc}") from exc
    return dict(id=identity, topic_id=topic, title=title, tier=tier, content=validated)


def complexity(n, time, space, total, steps, cases, assumptions):
    return dict(
        applicable=True,
        input_size=n,
        time=time,
        auxiliary_space=space,
        total_space=total,
        derivation=steps,
        cases=cases,
        assumptions=assumptions,
    )
