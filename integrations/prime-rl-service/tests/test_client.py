from __future__ import annotations

import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from sovereign_prime_rl import PrimeRLClient, PrimeRLConfig, PrimeRLServiceError  # noqa: E402


class FakeResponse:
    def __init__(self, body: dict):
        self.body = json.dumps(body).encode()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, size=-1):
        return self.body[:size]


def test_chat_completions_posts_to_router_and_returns_payload():
    body = {"choices": [{"message": {"role": "assistant", "content": "proposal"}}]}
    client = PrimeRLClient("http://localhost:8000", model="test-model")
    with patch("sovereign_prime_rl.client.urlopen", return_value=FakeResponse(body)) as call:
        result = client.chat_completions([{"role": "user", "content": "hello"}], max_tokens=20)
    assert result == body
    request = call.call_args.args[0]
    assert request.full_url == "http://localhost:8000/v1/chat/completions"
    sent = json.loads(request.data)
    assert sent["model"] == "test-model"
    assert sent["max_tokens"] == 20
    assert sent["stream"] is False


def test_auth_header_is_optional_and_supported():
    client = PrimeRLClient("https://example.test", model="m", api_key="secret")
    with patch("sovereign_prime_rl.client.urlopen", return_value=FakeResponse({"data": []})) as call:
        client.list_models()
    assert call.call_args.args[0].get_header("Authorization") == "Bearer secret"


def test_rejects_empty_messages():
    client = PrimeRLClient("http://localhost:8000", model="m")
    with pytest.raises(ValueError):
        client.chat_completions([])


def test_rejects_response_without_choices():
    client = PrimeRLClient("http://localhost:8000", model="m")
    with patch("sovereign_prime_rl.client.urlopen", return_value=FakeResponse({"id": "x"})):
        with pytest.raises(PrimeRLServiceError):
            client.chat_completions([{"role": "user", "content": "hello"}])


def test_config_builds_client(monkeypatch):
    monkeypatch.setenv("SOVEREIGN_PRIME_RL_BASE_URL", "http://localhost:8000")
    monkeypatch.setenv("SOVEREIGN_PRIME_RL_MODEL", "test")
    config = PrimeRLConfig.from_env()
    assert isinstance(config.create_client(), PrimeRLClient)
