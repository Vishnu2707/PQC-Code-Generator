"""Smoke test this client against a running server."""

import os

from pqc_arcade_client import PQCArcadeClient


def main():
    client = PQCArcadeClient(os.getenv("PQC_ARCADE_URL", "http://127.0.0.1:8000"))
    for algorithm in ("ml-kem-768", "kyber768"):
        result = client.generate_code(algorithm, "python", "key_exchange")
        assert result.config.algorithm == algorithm and "main.py" in result.files
    assert "ml-kem-768" in client.algorithms()["demos"]["kem"]
    assert client.kem_demo("ml-kem-768")["verified"]
    assert client.sign_demo("ml-dsa-44", "SDK smoke test")["verified"]
    assert client.schema()["openapi"] == "3.1.0"
    print("Python SDK passed")


if __name__ == "__main__":
    main()
