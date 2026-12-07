import json
from unittest.mock import patch

import pytest

from sovereign_spacy_transformers import (
    SpaCyTransformersClient,
    SpaCyTransformersServiceError,
)


class FakeResponse:
    def __init__(self, body: bytes):
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self, size=-1):
        return self.body[:size]


def response(outputs=None):
    return json.dumps({
        "schema_version": "sovereign-spacy-transformers-response-v1",
        "service": "spacy-transformers",
        "model": "en_core_web_trf",
        "outputs": outputs if outputs is not None else {
            "tokens": ["Example", "."],
            "wordpieces": ["Example", "."],
            "alignment": [[0], [1]],
            "last_hidden_state": [[0.1, 0.2], [0.3, 0.4]],
        },
    }).encode()


def test_encode_posts_versioned_contract_and_returns_outputs():
    client = SpaCyTransformersClient(
        "http://localhost:9000/v1/transformers/encode", model="en_core_web_trf", api_key="secret"
    )
    with patch("sovereign_spacy_transformers.client.urlopen", return_value=FakeResponse(response())) as call:
        result = client.encode("Example.", request_id="r-1")
    request = call.call_args.args[0]
    body = json.loads(request.data)
    assert body["schema_version"] == "sovereign-spacy-transformers-request-v1"
    assert body["model"] == "en_core_web_trf"
    assert body["request_id"] == "r-1"
    assert request.get_header("Authorization") == "Bearer secret"
    assert "last_hidden_state" in result["outputs"]


def test_rejects_empty_text_and_duplicate_outputs():
    client = SpaCyTransformersClient("http://localhost/encode")
    with pytest.raises(ValueError):
        client.encode("  ")
    with pytest.raises(ValueError):
        client.encode("x", outputs=["tokens", "tokens"])


def test_rejects_wrong_response_schema():
    client = SpaCyTransformersClient("http://localhost/encode")
    bad = json.dumps({"schema_version": "wrong", "outputs": {}}).encode()
    with patch("sovereign_spacy_transformers.client.urlopen", return_value=FakeResponse(bad)):
        with pytest.raises(SpaCyTransformersServiceError):
            client.encode("x")


def test_rejects_response_over_limit():
    client = SpaCyTransformersClient("http://localhost/encode", max_response_bytes=20)
    with patch("sovereign_spacy_transformers.client.urlopen", return_value=FakeResponse(response())):
        with pytest.raises(SpaCyTransformersServiceError, match="size limit"):
            client.encode("x")
