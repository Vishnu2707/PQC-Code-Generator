"""Smoke test a running development server and its public routes."""

import json
import re
import sys
from io import BytesIO
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, Request, build_opener
from xml.etree import ElementTree
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.lab_catalog import LABS

base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8765"
client = build_opener(HTTPCookieProcessor())
for path in (
    "/", "/generator/", "/api-playground/", "/labs/", "/docs/", "/blog/", "/developer/",
    "/labs/hybrid-tls-kyber-ecdhe/",
    "/static/js/noob_game.js", "/static/js/api_playground.js",
    *(f'/labs/{lab["slug"]}/' for lab in LABS),
    "/static/admin/css/base.css",
):
    with client.open(base + path, timeout=10) as result:
        assert result.status == 200 and result.read(), path
        print("GET", path, result.status)

with client.open(base + "/admin/", timeout=10) as result:
    assert "/admin/login/" in result.url

with client.open(base + "/sitemap.xml", timeout=10) as result:
    sitemap = ElementTree.fromstring(result.read())
    locations = {node.text for node in sitemap.findall(".//{*}loc")}
    assert "https://pqcarcade.com/" in locations
    assert {f'https://pqcarcade.com/labs/{lab["slug"]}/' for lab in LABS} <= locations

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

lab = LABS[0]
lab_path = f'/labs/{lab["slug"]}/'
with client.open(base + lab_path + "download/", timeout=10) as result:
    with ZipFile(BytesIO(result.read())) as archive:
        assert {"README.md", "compose.yaml", "nginx.conf", "setup.sh"} <= set(archive.namelist())
        assert not any(name.endswith(".key") for name in archive.namelist())
with client.open(base + lab_path, timeout=10) as result:
    token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', result.read().decode())[1]
answers = {f"answer{i}": question["correct"] for i, question in enumerate(lab["quiz"], 1)}
request = Request(base + lab_path, urlencode({**answers, "csrfmiddlewaretoken": token}).encode())
with client.open(request, timeout=10) as result:
    assert "/labs/verify/" in result.url
    assert b"LAB COMPLETION RECORD" in result.read()
    with client.open(result.url + "badge.svg", timeout=10) as svg:
        assert svg.headers.get_content_type() == "image/svg+xml"
        assert b"PQC ARCADE" in svg.read()

with client.open(base + "/docs/sdk.zip", timeout=10) as result:
    with ZipFile(BytesIO(result.read())) as archive:
        assert {"sdk/python/pqc_arcade_client.py", "sdk/node/pqc_arcade.js", "sdk/go/client.go"} <= set(archive.namelist())
