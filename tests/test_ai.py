import json

import httpx
import pytest
from fastapi import HTTPException

from backend.app.api.reviews import AIReview
from backend.app.modules.ai import provider


def test_provider_validates_structured_response_and_keeps_key_server_side(monkeypatch):
    monkeypatch.setenv("CSFORGE_AI_ENABLED", "true")
    monkeypatch.setenv("CSFORGE_AI_API_KEY", "test-key-not-a-secret")
    monkeypatch.setenv("CSFORGE_AI_MODEL", "test-model")
    monkeypatch.setenv("CSFORGE_AI_BASE_URL", "http://127.0.0.1:11434/v1")
    captured = {}
    real_client = httpx.Client

    def handler(request):
        captured["header"] = request.headers["Authorization"]
        captured["body"] = json.loads(request.content)
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "message": {
                            "content": json.dumps(
                                {
                                    "summary": "No supported issues",
                                    "findings": [],
                                    "complexity_time": "Undetermined",
                                    "complexity_space": "Undetermined",
                                    "complexity_explanation": "No proof",
                                }
                            )
                        }
                    }
                ]
            },
        )

    monkeypatch.setattr(
        provider.httpx, "Client", lambda **kwargs: real_client(transport=httpx.MockTransport(handler), **kwargs)
    )
    result = provider.ask("Review this code.", "print(1)", AIReview)
    assert result.findings == []
    assert captured["header"] == "Bearer test-key-not-a-secret"
    assert captured["body"]["response_format"] == {"type": "json_object"}
    assert "test-key-not-a-secret" not in json.dumps(provider.status())


def test_provider_rejects_remote_plaintext_and_bad_output(monkeypatch):
    monkeypatch.setenv("CSFORGE_AI_ENABLED", "true")
    monkeypatch.setenv("CSFORGE_AI_MODEL", "test")
    monkeypatch.setenv("CSFORGE_AI_BASE_URL", "http://external.example/v1")
    with pytest.raises(HTTPException) as error:
        provider.ask("Test", "Test")
    assert error.value.status_code == 422
    monkeypatch.setenv("CSFORGE_AI_BASE_URL", "https://provider.example/v1")
    real_client = httpx.Client
    transport = httpx.MockTransport(
        lambda request: httpx.Response(200, json={"choices": [{"message": {"content": "invalid json"}}]})
    )
    monkeypatch.setattr(provider.httpx, "Client", lambda **kwargs: real_client(transport=transport, **kwargs))
    with pytest.raises(HTTPException) as error:
        provider.ask("Return JSON", "data", AIReview)
    assert error.value.status_code == 502


def test_python_formatter_preserves_saved_file_until_save(client):
    p = client.post("/api/projects", json={"name": "Format", "language": "python"}).json()
    response = client.post(
        f"/api/projects/{p['id']}/format", json={"files": [{"path": "main.py", "content": "x=  1\nprint( x )"}]}
    )
    assert response.status_code == 200 and response.json()["files"][0]["content"] == "x = 1\nprint(x)\n"
    assert client.get(f"/api/projects/{p['id']}").json()["files"][0]["content"] == p["files"][0]["content"]
