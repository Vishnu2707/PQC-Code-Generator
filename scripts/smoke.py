"""Smoke test a running development server and its public routes."""

import json
import re
import sys
from io import BytesIO
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, Request, build_opener
from zipfile import ZipFile

base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8765"
client = build_opener(HTTPCookieProcessor())
for path in (
    "/", "/generator/", "/api-playground/", "/labs/", "/docs/", "/blog/", "/developer/",
    "/labs/hybrid-tls-kyber-ecdhe/", "/labs/pqc-signing-ci-cd/",
    "/labs/pqc-blockchain-dilithium/", "/labs/break-old-crypto-store-now-decrypt-later/",
    "/labs/pqc-code-generator/", "/static/js/noob_game.js", "/static/js/api_playground.js",
    "/static/admin/css/base.css",
):
    with client.open(base + path, timeout=10) as result:
        assert result.status == 200 and result.read(), path
        print("GET", path, result.status)

with client.open(base + "/admin/", timeout=10) as result:
    assert "/admin/login/" in result.url

with client.open(base + "/generator/", timeout=10) as result:
    generator = result.read().decode()
token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', generator)[1]
params = {"algorithm": "ml-kem-768", "language": "python", "use_case": "general"}
for path in ("/htmx/generate/", "/download-zip/"):
    request = Request(base + path, urlencode({**params, "csrfmiddlewaretoken": token}).encode())
    with client.open(request, timeout=10) as result:
        body = result.read()
        if path == "/download-zip/":
            with ZipFile(BytesIO(body)) as archive:
                assert "main.py" in archive.namelist()
        else:
            assert b"main.py" in body
        print("POST", path, result.status)

for path in ("/api/algorithms/", "/api/schema/"):
    with client.open(base + path, timeout=10) as result:
        assert json.load(result)
        print("GET", path, result.status)

for path, data, field in (
    ("/api/generate/", {**params, "algorithm": "kyber768"}, "files"),
    ("/api/kem/demo", {"algorithm": "ml-kem-768"}, "verified"),
    ("/api/sign/demo", {"algorithm": "ml-dsa-44"}, "verified"),
):
    request = Request(base + path, json.dumps(data).encode(), {"Content-Type": "application/json"})
    with client.open(request, timeout=10) as result:
        assert json.load(result)[field]
        print("POST", path, result.status)
