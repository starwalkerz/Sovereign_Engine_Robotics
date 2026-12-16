
import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


class ServiceError(RuntimeError):
    def __init__(self, message, status_code=None, response_body=None):
        super().__init__(message)
        self.status_code = status_code
        self.response_body = response_body


class ServiceTransportError(ServiceError):
    pass


class ServiceClient:
    def __init__(self, config):
        self.config = config

    def post_json(self, path, payload):
        """
        Forward a JSON request to the external service.

        The endpoint path is supplied by the caller because
        the Cognitive Instruction Engine owns its API contract.
        """

        parsed = urlsplit(path)

        if parsed.scheme or parsed.netloc:
            raise ValueError("Only relative service paths are allowed")

        if not isinstance(payload, dict):
            raise TypeError("Payload must be a dictionary")

        url = f"{self.config.base_url}/{path.lstrip('/')}"

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

        if self.config.bearer_token:
            headers["Authorization"] = (
                f"Bearer {self.config.bearer_token}"
            )

        body = json.dumps(payload).encode("utf-8")

        request = Request(
            url,
            data=body,
            headers=headers,
            method="POST",
        )

        try:
            with urlopen(
                request,
                timeout=self.config.timeout_seconds,
            ) as response:
                response_body = response.read().decode("utf-8")

        except HTTPError as exc:
            response_body = exc.read().decode(
                "utf-8",
                errors="replace",
            )

            raise ServiceError(
                "External service returned an HTTP error",
                status_code=exc.code,
                response_body=response_body,
            ) from exc

        except URLError as exc:
            raise ServiceTransportError(
                f"External service unavailable: {exc.reason}"
            ) from exc

        try:
            return json.loads(response_body)

        except json.JSONDecodeError as exc:
            raise ServiceError(
                "External service returned invalid JSON",
                response_body=response_body,
            ) from exc
