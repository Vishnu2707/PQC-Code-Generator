import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from django.test import SimpleTestCase

from .pqc_codegen import KEM_ALGOS, SIG_ALGOS, CodeGenConfig, generate_code


class GeneratedPythonTests(SimpleTestCase):
    def test_existing_examples_run_on_pinned_dependencies(self):
        for algorithm in (*KEM_ALGOS, *SIG_ALGOS):
            with self.subTest(algorithm=algorithm), TemporaryDirectory() as directory:
                result = generate_code(CodeGenConfig("python", algorithm, "general"))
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
