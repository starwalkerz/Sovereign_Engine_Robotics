import json

import pytest

from sovereign_haystack import HaystackClient, HaystackServiceError
import sovereign_haystack.client as client_module


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, size=-1):
        return self.payload[:size]


def test_client_posts_openai_compatible_chat_request(monkeypatch):
    seen = {}

    def fake_urlopen(request, timeout):
        seen["url"] = request.full_url
        seen["auth"] = request.headers.get("Authorization")
        seen["body"] = json.loads(request.data)
        seen["timeout"] = timeout
        return FakeResponse(json.dumps({"choices": [{"message": {"content": "{\"ok\":true}"}}]}).encode())

    monkeypatch.setattr(client_module, "urlopen", fake_urlopen)
    client = HaystackClient(
        "https://example.test/v1/chat/completions",
        model="pipeline-a",
        api_key="secret",
        timeout_seconds=9,
    )
    assert client.chat(messages=[{"role": "user", "content": "hello"}]) == '{"ok":true}'
    assert seen["url"].startswith("https://")
    assert seen["auth"] == "Bearer secret"
    assert seen["body"]["model"] == "pipeline-a"
    assert seen["body"]["stream"] is False
    assert seen["timeout"] == 9


def test_client_rejects_malformed_response(monkeypatch):
    monkeypatch.setattr(client_module, "urlopen", lambda *a, **k: FakeResponse(b'{"choices": []}'))
    client = HaystackClient("http://localhost/chat", model="test")
    with pytest.raises(HaystackServiceError):
        client.chat(messages=[])


def test_client_enforces_response_size_limit(monkeypatch):
    monkeypatch.setattr(client_module, "urlopen", lambda *a, **k: FakeResponse(b"x" * 20))
    client = HaystackClient("http://localhost/chat", model="test", max_response_bytes=10)
    with pytest.raises(HaystackServiceError, match="size limit"):
        client.chat(messages=[])


def test_client_validates_configuration():
    with pytest.raises(ValueError):
        HaystackClient("file:///tmp/chat", model="test")
    with pytest.raises(ValueError):
        HaystackClient("http://localhost/chat", model="")
