"""Command line: let the agent write, build and repair a Deck from the Brief. Calls a paid model."""

import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv

from deck_generator.agent.model import connect_model
from deck_generator.agent.run import Outcome, Run
from deck_generator.agent.run_log import RunLimits
from deck_generator.workspace import Workspace


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m deck_generator.agent", description=__doc__)
    parser.add_argument("--workspace", type=Path, default=Path("workspace"))
    parser.add_argument("--model-calls", type=int, default=RunLimits().model_calls)
    parser.add_argument("--minutes", type=float, default=RunLimits().minutes)
    arguments = parser.parse_args()

    load_dotenv()
    workspace = Workspace(arguments.workspace)
    limits = RunLimits(model_calls=arguments.model_calls, minutes=arguments.minutes)
    report = Run(workspace, connect_model(), limits).execute()

    print(f"{report.outcome}: {len(report.rounds)} rounds, {report.model_calls} model calls")
    print(f"Files: {workspace.file(report.folder)}")
    if report.stopped_because:
        print(f"Stopped because {report.stopped_because}")
    for finding in report.rounds[-1].build.findings if report.rounds[-1].build else []:
        print(f"  {finding}")
    return 0 if report.outcome == Outcome.PASSED else 1


if __name__ == "__main__":
    sys.exit(main())
