import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import SimpleTestCase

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
