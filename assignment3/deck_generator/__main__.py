"""Command line: build and check a Deck from an existing Outline, without any model."""

import argparse
import sys
from pathlib import Path

from deck_generator.building import build_deck
from deck_generator.workspace import Workspace


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m deck_generator", description=__doc__)
    parser.add_argument("outline", help="path of the outline from the workspace root")
    parser.add_argument("output_name", help="file name of the new deck, such as deck.pptx")
    parser.add_argument("--workspace", type=Path, default=Path("workspace"))
    arguments = parser.parse_args()

    workspace = Workspace(arguments.workspace)
    report = build_deck(workspace, arguments.outline, arguments.output_name)
    print(f"{report.status}: {report.slide_count} slides, {len(report.findings)} findings")
    for finding in report.findings:
        print(f"  {finding}")
    return 0 if report.status == "passed" else 1


if __name__ == "__main__":
    sys.exit(main())
