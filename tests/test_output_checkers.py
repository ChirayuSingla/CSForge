import pytest

from backend.app.modules.learning.publication import valid_certificate
from backend.app.modules.leetcode.judging import accepted


def test_json_comparison_accepts_layout_and_key_order_but_preserves_types():
    assert accepted("json", "", '{"b": [1, false], "a": 2}', '{"a":2,"b":[1,false]}')
    assert not accepted("json", "", '{"a":true}', '{"a":1}')
    assert not accepted("json", "", "[1,2]", "[2,1]")
    assert accepted("json", "", '{"x":4}', '{"x":4.0}')
    assert accepted("json", "", "0.3333333333", "0.3333333333333333")
    assert not accepted("json", "", "18446744073709551616.0", "18446744073709551615")
    assert not accepted("json", "", "NaN", "0")
    assert not accepted("json", "", "[" * 2000 + "0" + "]" * 2000, "0")


def test_minimum_coin_checker_accepts_alternative_optima_and_rejects_wrong_witnesses():
    request = '{"args":[[1,2,3],4]}'
    assert accepted("minimum-coins", request, "[2,2]", "[1,3]")
    assert accepted("minimum-coins", request, "[3,1]", "[1,3]")
    assert not accepted("minimum-coins", request, "[4]", "[1,3]")
    assert not accepted("minimum-coins", request, "[1,1,1,1]", "[1,3]")
    assert not accepted("minimum-coins", request, "[true,3]", "[1,3]")
    assert not accepted("minimum-coins", request, "[1,2]", "[1,3]")


@pytest.mark.parametrize(
    "certificate",
    [
        None,
        {},
        {"content_hash": "hash", "passed": True, "review_version": "csforge-review-1"},
        {
            "content_hash": "hash",
            "passed": True,
            "review_version": "csforge-review-1",
            "human_reviewed": False,
            "checks": ["x"] * 4,
            "reviewed_at": "invalid",
        },
    ],
)
def test_malformed_review_certificates_fail_closed(certificate):
    assert not valid_certificate(certificate, "hash")


def test_malformed_manifest_approves_nothing_instead_of_disrupting_last_published_content(tmp_path, monkeypatch):
    from backend.app.modules.learning import publication

    target = tmp_path / "invalid-review.json"
    target.write_text("{incomplete", encoding="utf-8")
    monkeypatch.setattr(publication, "MANIFEST", target)
    publication.manifest.cache_clear()
    try:
        result = publication.manifest()
        assert result["units"] == result["problems"] == {}
        assert result.get("error")
    finally:
        publication.manifest.cache_clear()
