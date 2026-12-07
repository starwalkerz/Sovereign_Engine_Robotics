import json
from unittest.mock import patch
import pytest

from sovereign_spacy import SpaCyServiceClient, SpaCyServiceError


class FakeResponse:
    def __init__(self, body): self.body = body
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self, size=-1): return self.body[:size]


def good_body():
    return json.dumps({"schema_version": "sovereign-spacy-response-v1", "results": {"entities": []}}).encode()


def test_posts_contract_and_returns_results():
    client = SpaCyServiceClient("http://localhost:8000/analyze", api_key="secret")
    with patch("sovereign_spacy.client.urlopen", return_value=FakeResponse(good_body())) as call:
        result = client.analyze("Ada visited Paris", tasks=["entities"], request_id="r1")
    req = call.call_args.args[0]
    payload = json.loads(req.data)
    assert req.get_header("Authorization") == "Bearer secret"
    assert payload["schema_version"] == "sovereign-spacy-request-v1"
    assert payload["tasks"] == ["entities"]
    assert payload["request_id"] == "r1"
    assert result["results"] == {"entities": []}


def test_rejects_empty_text_and_duplicate_tasks():
    client = SpaCyServiceClient("http://localhost/analyze")
    with pytest.raises(ValueError): client.analyze(" ")
    with pytest.raises(ValueError): client.analyze("hello", tasks=["entities", "entities"])


def test_rejects_wrong_response_schema():
    client = SpaCyServiceClient("http://localhost/analyze")
    body = json.dumps({"schema_version": "wrong", "results": {}}).encode()
    with patch("sovereign_spacy.client.urlopen", return_value=FakeResponse(body)):
        with pytest.raises(SpaCyServiceError): client.analyze("hello")


def test_enforces_response_limit():
    client = SpaCyServiceClient("http://localhost/analyze", max_response_bytes=8)
    with patch("sovereign_spacy.client.urlopen", return_value=FakeResponse(good_body())):
        with pytest.raises(SpaCyServiceError, match="size limit"): client.analyze("hello")
