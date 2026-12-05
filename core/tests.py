import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.test import SimpleTestCase, TestCase

from .api import DEMO_LIMIT
from .models import DemoBudget

from .pqc_codegen import COMPATIBILITY, LEGACY_ALGORITHMS, CodeGenConfig, generate_code


class GeneratedPythonTests(SimpleTestCase):
    def test_every_supported_combination_emits_a_project(self):
        for algorithm, languages in COMPATIBILITY.items():
            for language, use_cases in languages.items():
                for use_case in use_cases:
                    with self.subTest(algorithm=algorithm, language=language, use_case=use_case):
                        result = generate_code(CodeGenConfig(language, algorithm, use_case))
                        self.assertIn("README.md", result.files)
                        self.assertGreaterEqual(len(result.files), 4)

    def test_python_examples_run_on_pinned_dependencies(self):
        for algorithm, languages in COMPATIBILITY.items():
            for use_case in languages.get("python", ()):
                with self.subTest(algorithm=algorithm, use_case=use_case):
                    self.run_example(algorithm, use_case)

    def test_legacy_algorithm_ids_keep_the_response_contract(self):
        for legacy, canonical in LEGACY_ALGORITHMS.items():
            with self.subTest(algorithm=legacy):
                old = generate_code(CodeGenConfig("python", legacy, "general"))
                new = generate_code(CodeGenConfig("python", canonical, "general"))
                self.assertEqual(old.config.algorithm, legacy)
                self.assertEqual(old.files, new.files)

    def run_example(self, algorithm, use_case):
        with TemporaryDirectory() as directory:
            result = generate_code(CodeGenConfig("python", algorithm, use_case))
            for name, content in result.files.items():
                (Path(directory) / name).write_text(content, encoding="utf-8")
            for script in ("main.py", "tests.py"):
                execution = subprocess.run(
                    [sys.executable, script],
                    cwd=directory,
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                self.assertEqual(execution.returncode, 0, execution.stderr)


class PlaygroundTests(TestCase):
    def post(self, path, data):
        return self.client.post(path, data, content_type="application/json")

    def test_legacy_http_contract(self):
        for legacy in LEGACY_ALGORITHMS:
            response = self.post("/api/generate/", {
                "algorithm": legacy, "language": "python", "use_case": "general",
            })
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["config"]["algorithm"], legacy)
            self.assertIn("main.py", response.json()["files"])

    def test_catalog_matches_schema_and_round_trips(self):
        catalog = self.client.get("/api/algorithms/").json()
        paths = self.client.get("/api/schema/").json()["paths"]
        for kind, algorithms in catalog["demos"].items():
            path = f"/api/{kind}/demo"
            self.assertIn(path, paths)
            for algorithm in algorithms:
                with self.subTest(algorithm=algorithm):
                    response = self.post(path, {"algorithm": algorithm})
                    self.assertEqual(response.status_code, 200)
                    result = response.json()
                    self.assertIs(result["verified"], True)
                    self.assertGreater(result["bytes"]["public_key"], 0)
                    self.assertGreaterEqual(result["elapsed_ms"], 0)

    def test_invalid_requests_and_worker_shared_quota(self):
        path = "/api/kem/demo"
        self.assertEqual(self.post(path, "[]").status_code, 400)
        self.assertEqual(self.post(path, " " * 8193).status_code, 413)
        self.assertEqual(self.post(path, {"algorithm": "ml-dsa-44"}).status_code, 400)
        self.assertEqual(DemoBudget.objects.get(pk=1).used, 0)
        DemoBudget.objects.filter(pk=1).update(window=10, used=DEMO_LIMIT)
        with patch("core.api.time", return_value=601):
            response = self.post(path, {"algorithm": "ml-kem-768"})
        self.assertEqual(response.status_code, 429)
        self.assertIn("Retry-After", response.headers)


class LabTests(TestCase):
    def test_curriculum_and_repeatable_downloads(self):
        from io import BytesIO
        from zipfile import ZipFile

        from .lab_catalog import LABS, lab_zip

        self.assertEqual(len(LABS), 22)
        self.assertEqual(len({lab["slug"] for lab in LABS}), 22)
        for lab in LABS:
            with self.subTest(lab=lab["slug"]):
                self.assertIn(len(lab["flashcards"]), range(15, 31))
                self.assertEqual(self.client.get(f'/labs/{lab["slug"]}/').status_code, 200)
                archive = lab_zip(lab)
                self.assertEqual(archive, lab_zip(lab))
                with ZipFile(BytesIO(archive)) as records:
                    self.assertIn("README.md", records.namelist())
        self.assertRedirects(self.client.get("/labs/hybrid-tls-kyber-ecdhe/"), "/labs/hybrid-tls/", status_code=301)

    def test_credential_pass_failure_retry_and_public_verification(self):
        from .lab_catalog import LAB_BY_SLUG
        from .models import LabCompletion

        path = "/labs/hybrid-tls/"
        answers = {
            f"answer{i}": question["correct"]
            for i, question in enumerate(LAB_BY_SLUG["hybrid-tls"]["quiz"], start=1)
        }
        with self.settings(LAB_CREDENTIALS_ENABLED=False):
            self.assertEqual(self.client.post(path, answers).status_code, 200)
            self.assertFalse(LabCompletion.objects.exists())
        with self.settings(LAB_CREDENTIALS_ENABLED=True):
            self.assertEqual(self.client.post(path, {}).status_code, 200)
            self.assertFalse(LabCompletion.objects.exists())
            first = self.client.post(path, answers)
            self.assertEqual(first.status_code, 302)
            self.assertRedirects(self.client.post(path, answers), first.url)
            self.assertEqual(LabCompletion.objects.count(), 1)
            self.assertContains(self.client.get("/labs/"), "Completed")
        self.client.cookies.clear()
        self.assertContains(self.client.get(first.url), "LAB COMPLETION RECORD")
        self.assertEqual(self.client.get(first.url + "badge.svg")["Content-Type"], "image/svg+xml")
