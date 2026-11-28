"""Build a lesson from authored theory and a concrete executable model.

This module supplies presentation structure, not subject prose. Missing theory,
worked cases or a reference implementation fails validation instead of padding
an outline with objectives.
"""

import inspect
import json
from dataclasses import dataclass, field
from typing import Callable

from .assessment_cases import CASES, ExactOutput
from .authoring import complexity, example, implementation, question, task, unit


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def program(function, helpers=()):
    source = "\n\n".join(inspect.getsource(f) for f in [*helpers, function])
    return (
        "import json, sys, math, re, heapq, itertools, statistics, hashlib, hmac, ipaddress\n"
        "from collections import Counter, defaultdict, deque, OrderedDict\n\n"
        + source
        + f"\nif __name__=='__main__':\n    try:\n        result={function.__name__}(**json.load(sys.stdin))\n    except (ValueError,KeyError,IndexError,TypeError) as error:\n        result={{'error':str(error)}}\n    print(json.dumps(result,sort_keys=True,separators=(',',':'),ensure_ascii=False))\n"
    )


@dataclass
class Model:
    function: Callable
    contract: str
    cases: list
    steps: list
    time: str
    space: str
    size: str
    derivation: list
    case_analysis: str
    assumptions: str
    helpers: tuple = ()
    starter: str | None = None
    exercise_kind: str = "write"
    visual: list = field(default_factory=list)
    example_checker: str = "exact"


def chapter(topic, title, tier, sections, model, references, core, misconception, objectives=None):
    if len(sections) != 9:
        raise ValueError("A chapter needs nine authored explanation dimensions: " + topic)
    code = program(model.function, model.helpers)
    cases = [(canonical(values) + "\n", canonical(expected)) for values, expected in model.cases]
    examples = []
    for index in range(2):
        values, expected = model.cases[index]
        examples.append(
            example(
                "Worked case " + str(index + 1) + ": " + title,
                canonical(values),
                model.steps[index],
                canonical(expected),
                sections[2 if index == 0 else 6],
            )
        )
    prediction = []
    assessment = CASES[topic]
    for index in range(2):
        expected = model.cases[index][1]
        wrong = assessment["wrong"][index]
        if isinstance(wrong, ExactOutput):
            wrong = dict(wrong)
        elif isinstance(wrong, dict) and isinstance(expected, dict):
            wrong = {**expected, **wrong}
        options = [canonical(expected), canonical(wrong)]
        if len(set(options)) != 2:
            raise ValueError("The authored counterexample equals the reference result: " + topic)
        prediction.append(
            question(
                "predict",
                f"{title}: what does worked case {index + 1} produce?",
                options,
                0,
                " ".join(model.steps[index]),
            )
        )
    quiz = [
        question(
            "explain",
            f"Which statement describes the central contract of {title.lower()}?",
            [core, misconception],
            0,
            sections[0],
        ),
        *prediction,
        question(
            "complexity",
            f"Which cost statement follows for the executable {title.lower()} model?",
            [model.time, assessment["cost"]],
            0,
            " ".join(model.derivation),
        ),
        question(
            "debug",
            assessment["prompt"],
            assessment["choices"],
            0,
            assessment["explanation"],
        ),
    ]
    identity = "chapter-" + topic
    result = unit(
        identity,
        topic,
        title,
        tier,
        sections[0],
        sections,
        examples,
        [implementation("python", code, cases[0][0], cases[0][1], sections[2], checker=model.example_checker)],
        complexity(
            model.size,
            model.time,
            model.space,
            "Stored JSON input and output plus the auxiliary state stated above.",
            model.derivation,
            model.case_analysis,
            model.assumptions,
        ),
        quiz,
        [
            task(
                "model",
                "Implement the " + title.lower() + " model",
                model.contract,
                cases,
                sections[6],
                kind=model.exercise_kind,
                starter={
                    "python": model.starter
                    or "# Read one JSON object from stdin; print the required JSON result.\nimport json, sys\ndata=json.load(sys.stdin)\n# Implement the stated contract.\n"
                },
                concepts=[title, core],
            )
        ],
        simulation={
            "kind": "trace",
            "cells": model.visual or [canonical(model.cases[0][0]), core, canonical(model.cases[0][1])],
            "steps": model.steps[0],
        },
        references=references,
    )
    result["content"]["code_tasks"][0]["reference"] = {"python": code}
    result["content"]["code_tasks"][0]["checker"] = "json"
    if objectives:
        result["content"]["objectives"] = objectives
    result["content"]["revision"] = [
        core,
        "Reproduce both worked cases from their input and explain why "
        + misconception.lower().rstrip(".")
        + " is incorrect.",
        "Derive the reference model cost from its loops, retained state and output size.",
    ]
    return result
