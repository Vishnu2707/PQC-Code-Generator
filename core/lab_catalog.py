"""Load the lab curriculum and package its source files deterministically."""

import json
from pathlib import Path

from .utils_zip import make_zip_from_files

LAB_ROOT = Path(__file__).resolve().parents[1] / "labs"
LABS = []
for folder in sorted(LAB_ROOT.glob("lab[0-9][0-9]")):
    lab = json.loads((folder / "lab.json").read_text(encoding="utf-8"))
    LABS.append({**lab, "pack": folder.name})

LAB_BY_SLUG = {
    slug: lab for lab in LABS for slug in (lab["slug"], *lab.get("aliases", []))
}


def pack_files(lab):
    folder = LAB_ROOT / lab["pack"]
    sources = {
        str(path.relative_to(folder)): path.read_text(encoding="utf-8")
        for path in sorted(folder.rglob("*"))
        if path.is_file() and path.suffix in {".md", ".py", ".go", ".json", ".yaml", ".conf", ".sh", ".spthy", ".csv"}
        and path.name != "lab.json"
    }
    lines = [
        "# " + lab["title"], "", lab["summary"], "",
        "## Objectives", *[f"- {item}" for item in lab["objectives"]], "",
        "## Prerequisites", *[f"- {item}" for item in lab["prerequisites"]], "",
        "## Tasks", "",
    ]
    for number, task in enumerate(lab["tasks"], start=1):
        lines.extend([f"{number}. {task['instruction']}", f"   Expected: {task['expected']}", ""])
        if task.get("command"):
            lines.extend(["   ```sh", *[f"   {line}" for line in task["command"].splitlines()], "   ```", ""])
    lines.extend([
        "## Verification", lab["verification"], "", "## Troubleshooting", lab["troubleshooting"],
        "", "## References", *[f"- {ref['title']}: {ref['url']}" for ref in lab["references"]], "",
    ])
    return {"README.md": "\n".join(lines), **sources}


def lab_zip(lab):
    return make_zip_from_files(pack_files(lab))
