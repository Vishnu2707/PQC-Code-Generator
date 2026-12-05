"""PQC Arcade API client for Python 3.12+."""

import json
from dataclasses import dataclass
from urllib.request import Request, urlopen


@dataclass
class PQCConfig:
    algorithm: str
    language: str
    use_case: str


@dataclass
class PQCResponse:
    config: PQCConfig
    files: dict[str, str]


class PQCArcadeClient:
    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        self.base_url = base_url.rstrip("/")

    def _request(self, path, payload=None):
        request = Request(self.base_url + path)
        if payload is not None:
            request.data = json.dumps(payload).encode("utf-8")
            request.add_header("Content-Type", "application/json")
        with urlopen(request, timeout=15) as response:
            return json.load(response)

    def generate_code(self, algorithm: str, language: str, use_case: str) -> PQCResponse:
        data = self._request("/api/generate/", {
            "algorithm": algorithm, "language": language, "use_case": use_case,
        })
        return PQCResponse(config=PQCConfig(**data["config"]), files=data["files"])

    def algorithms(self):
        return self._request("/api/algorithms/")

    def kem_demo(self, algorithm):
        return self._request("/api/kem/demo", {"algorithm": algorithm})

    def sign_demo(self, algorithm, message):
        return self._request("/api/sign/demo", {"algorithm": algorithm, "message": message})

    def schema(self):
        return self._request("/api/schema/")
