"""Provider-neutral JSON-over-HTTP inference adapter based on urllib."""
from __future__ import annotations
import json
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

class ExternalInferenceError(RuntimeError): pass

class HTTPInferenceProvider:
    """Configurable JSON endpoint; does not assume Ollama/llama.cpp wire formats.

    request_builder(payload) and response_reader(decoded_json) let callers map
    provider-specific schemas without adding provider dependencies.
    """
    def __init__(self, endpoint: str, timeout: float = 10.0, headers=None,
                 request_builder=None, response_reader=None):
        if not endpoint.startswith(("http://","https://")): raise ValueError("endpoint must be HTTP(S)")
        if timeout <= 0: raise ValueError("timeout must be positive")
        self.endpoint=endpoint; self.timeout=timeout; self.headers=dict(headers or {})
        self.request_builder=request_builder or (lambda p:p)
        self.response_reader=response_reader or (lambda r:r)

    def infer(self, payload: dict):
        body=json.dumps(self.request_builder(payload)).encode("utf-8")
        headers={"Content-Type":"application/json",**self.headers}
        request=Request(self.endpoint,data=body,headers=headers,method="POST")
        try:
            with urlopen(request,timeout=self.timeout) as response:
                decoded=json.loads(response.read().decode("utf-8"))
        except (HTTPError,URLError,TimeoutError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise ExternalInferenceError(str(exc)) from exc
        return self.response_reader(decoded)
