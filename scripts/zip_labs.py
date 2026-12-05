"""Build reproducible lab packs in a caller-selected directory."""

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from core.lab_catalog import LABS, lab_zip


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    args.destination.mkdir(parents=True, exist_ok=True)
    for lab in LABS:
        (args.destination / f'{lab["pack"]}.zip').write_bytes(lab_zip(lab))


if __name__ == "__main__":
    main()
