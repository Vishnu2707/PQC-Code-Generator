from dataclasses import dataclass
from typing import Dict, Any
import requests


@dataclass
class PQCConfig:
    algorithm: str
    language: str
    use_case: str


@dataclass
class PQCResponse:
    config: PQCConfig
    files: Dict[str, str]


class QuardianPQCClient:
    """
    Simple Python client for the Quardian PQC Code Generator API.

    Usage:

        client = QuardianPQCClient("http://127.0.0.1:8000")
        res = client.generate_code("kyber512", "python", "key_exchange")
        print(res.files["README.md"])
    """

    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        # No trailing slash
        self.base_url = base_url.rstrip("/")

    def generate_code(self, algorithm: str, language: str, use_case: str) -> PQCResponse:
        url = f"{self.base_url}/api/generate/"

        payload = {
            "algorithm": algorithm,
            "language": language,
            "use_case": use_case,
        }

        resp = requests.post(url, json=payload, timeout=15)
        resp.raise_for_status()
        data: Dict[str, Any] = resp.json()

        cfg_raw = data["config"]
        cfg = PQCConfig(
            algorithm=cfg_raw["algorithm"],
            language=cfg_raw["language"],
            use_case=cfg_raw["use_case"],
        )

        files = data["files"]

        return PQCResponse(config=cfg, files=files)
