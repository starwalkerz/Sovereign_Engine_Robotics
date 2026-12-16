
import json
import unittest
from unittest.mock import patch

from ab_pedagogy_service import (
    ServiceClient,
    ServiceConfig,
)


class FakeResponse:
    def __init__(self, payload):
        self.payload = json.dumps(payload).encode("utf-8")

    def read(self):
        return self.payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class ServiceClientTests(unittest.TestCase):

    def setUp(self):
        config = ServiceConfig(
            base_url="https://instruction.example",
            bearer_token="test-token",
        )
        self.client = ServiceClient(config)

    @patch("ab_pedagogy_service.client.urlopen")
    def test_forwards_request(self, mock_urlopen):
        mock_urlopen.return_value = FakeResponse(
            {"status": "accepted"}
        )

        result = self.client.post_json(
            "/instruction",
            {"request": "test"},
        )

        self.assertEqual(
            result,
            {"status": "accepted"},
        )

        request = mock_urlopen.call_args.args[0]

        self.assertEqual(request.method, "POST")
        self.assertEqual(
            request.get_header("Authorization"),
            "Bearer test-token",
        )

        self.assertEqual(
            json.loads(request.data),
            {"request": "test"},
        )

    def test_rejects_absolute_endpoint(self):
        with self.assertRaises(ValueError):
            self.client.post_json(
                "https://another.example/endpoint",
                {},
            )

    def test_rejects_non_dictionary_payload(self):
        with self.assertRaises(TypeError):
            self.client.post_json(
                "/instruction",
                ["invalid"],
            )


if __name__ == "__main__":
    unittest.main()
