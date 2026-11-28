from collections import Counter

import pytest

from backend.app.modules.code_execution.runner import execute
from backend.app.modules.code_execution.runtimes import LANGUAGES, runtime_status
from backend.app.modules.learning.dsa_foundations_content import lessons

TOPICS = [
    "roadmap-programming-fundamentals",
    "roadmap-variables-and-data-types",
    "roadmap-loops-and-conditions",
    "roadmap-functions",
    "recursion",
]


def test_first_five_topics_have_real_multilanguage_chapters_and_contract_practice(client):
    for identity in TOPICS:
        detail = client.get("/api/learning/topics/" + identity).json()
        chapter = next(u for u in detail["units"] if u["id"] == "chapter-" + identity)
        lesson = client.get("/api/learning/units/" + chapter["id"]).json()
        assert lesson["publication_state"] == "published"
        assert {c["language"] for c in lesson["content"]["implementations"]} == set(LANGUAGES)
        assert len(lesson["content"]["examples"]) >= 2
        assert "reference" not in lesson["content"]["code_tasks"][0]
        assert not lesson["progress"]["mastered"]
        distribution = Counter(p["difficulty"] for p in detail["practice"])
        assert all(distribution[level] >= 5 for level in ("Easy", "Medium", "Hard")), identity
    detail = client.get("/api/learning/topics/roadmap-programming-fundamentals").json()
    distribution = Counter(p["difficulty"] for p in detail["practice"])
    assert all(distribution[level] >= 5 for level in ("Easy", "Medium", "Hard"))
    lesson = client.get("/api/learning/units/chapter-roadmap-programming-fundamentals").json()
    assert len(lesson["content"]["practice"]) == 14
    assert len(lesson["practice_questions"]) == 14
    assert all(set(p) == {"id", "title", "difficulty"} for p in lesson["practice_questions"])
    assert lesson["practice_questions"][0]["difficulty"] == "Easy"
    assert lesson["practice_questions"][-1]["difficulty"] == "Hard"
    loop = client.get("/api/learning/units/chapter-roadmap-loops-and-conditions").json()
    assert len(loop["practice_questions"]) == 17  # All mapped exercises, excluding the visible inline assignment.
    problem = client.get("/api/problems/exercise-roadmap-programming-fundamentals-model").json()
    assert "JSON object" not in problem["data"]["contract"]
    assert "q*price+fee" in problem["data"]["constraints"]
    recursion = client.get("/api/learning/topics/recursion").json()
    assert recursion["placement"]["prerequisites"] == ["roadmap-functions"]


@pytest.mark.parametrize("language", list(LANGUAGES))
def test_debugging_starter_really_fails_the_minimal_counterexample(language):
    if not next(r for r in runtime_status()["languages"] if r["id"] == language)["available"]:
        pytest.skip(language + " isolated runtime unavailable")
    unit = next(u for u in lessons() if u["topic_id"] == "roadmap-loops-and-conditions")
    task = unit["content"]["code_tasks"][0]
    assert task["kind"] == "debug"
    result = execute(
        language,
        [{"path": LANGUAGES[language]["file"], "content": task["starter"][language]}],
        [{"stdin": "1\n1\n", "expected": "1"}],
    )
    assert not result["passed"], result
    assert result["tests"][0]["exit_code"] == 0
    assert result["tests"][0]["stdout"].strip() == "0"
