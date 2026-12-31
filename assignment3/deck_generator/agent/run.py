"""A Run: the agent writes a Deck from the Brief, then repairs it at most twice."""

from datetime import datetime
from enum import StrEnum

from deepagents import (
    FilesystemPermission, GeneralPurposeSubagentProfile, HarnessProfile, create_deep_agent,
    register_harness_profile,
)
from deepagents.backends import FilesystemBackend
from langchain.agents.middleware import before_model
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage
from pydantic import BaseModel

from deck_generator.agent.model import wait_for_quota
from deck_generator.agent.round import Round, RoundReport, list_findings
from deck_generator.agent.run_log import RunLimitReached, RunLimits, RunLog
from deck_generator.workspace import Workspace

REPAIR_ROUNDS = 2
INSTRUCTIONS = """You write technical Hebrew decks. You work alone: nobody can answer questions.
Before anything else, read the full SKILL.md of the skill that matches the task, and follow it.
Write files only inside the round folder named in the task. Write several files in one reply.
Your work is finished only when build_deck has returned the status passed or failed."""


class Outcome(StrEnum):
    PASSED = "passed"
    REPAIRS_EXHAUSTED = "repairs_exhausted"
    STOPPED = "stopped"


class RunReport(BaseModel):
    outcome: Outcome
    stopped_because: str | None
    folder: str
    deck: str | None
    rounds: list[RoundReport]
    limits: RunLimits
    model_calls: int
    input_tokens: int
    output_tokens: int
    files_read: list[str]


class Run:
    def __init__(self, workspace: Workspace, model: BaseChatModel, limits: RunLimits | None = None):
        self.folder = f"/runs/{datetime.now():%Y%m%d-%H%M%S}"
        self._workspace = workspace
        self._model = model
        self._limits = limits or RunLimits()
        self._rounds: list[Round] = []
        root = workspace.file(self.folder)
        root.mkdir(parents=True)
        self._log = RunLog(root / "log.jsonl", self._limits)

    def execute(self) -> RunReport:
        """Work until an Outcome is reached. A report is saved even when an error ends the Run."""
        try:
            outcome = self._work_through_rounds()
        except RunLimitReached as limit:
            return self._save_report(Outcome.STOPPED, str(limit))
        except Exception as error:
            self._save_report(Outcome.STOPPED, f"{type(error).__name__}: {error}")
            raise
        return self._save_report(outcome)

    def _work_through_rounds(self):
        self._work_until_built(self._start_round(), (
            f"Create the deck described in /brief.json. Your round folder is {self._rounds[-1].folder}."
        ))
        while self._rounds[-1].build.status != "passed":
            if len(self._rounds) > REPAIR_ROUNDS:
                return Outcome.REPAIRS_EXHAUSTED
            self._repair(self._rounds[-1])
        return Outcome.PASSED

    def _repair(self, failed: Round):
        repair = self._start_round()
        repair.copy_slides_from(failed)
        self._work_until_built(repair, (
            f"The deck built in {failed.folder} failed these checks:\n"
            f"{list_findings(failed.build.findings)}\n\n"
            f"Your new round folder is {repair.folder}. It already holds a copy of all the slide files. "
            "Fix only the slides named above, then assemble and build again."
        ))

    def _start_round(self):
        current = Round(self._workspace, self.folder, len(self._rounds) + 1, self._log.files_read)
        self._rounds.append(current)
        self._log.record("round_started", folder=current.folder)
        return current

    def _work_until_built(self, current: Round, task: str):
        """The limits of the Run end this loop if the agent keeps stopping early."""
        agent = self._create_agent(current)
        messages = [HumanMessage(task)]
        while not current.is_built:
            messages = agent.invoke({"messages": messages}, {"callbacks": [self._log]})["messages"]
            messages.append(HumanMessage(
                f"The deck is not built yet. Continue in {current.folder}.\n"
                f"{list_findings(current.latest_findings)}"
            ))

    def _create_agent(self, current: Round):
        _disable_helper_agents(self._model)
        return create_deep_agent(
            model=self._model,
            tools=current.tools(),
            system_prompt=INSTRUCTIONS,
            skills=["/skills/"],
            middleware=[_stop_when_built(current), wait_for_quota()],
            backend=FilesystemBackend(root_dir=self._workspace.root, virtual_mode=True),
            # The first rule that matches a path decides.
            permissions=[
                FilesystemPermission(
                    ["write"], [f"{current.folder}/plan.md", f"{current.folder}/slides/*.json"]
                ),
                FilesystemPermission(["write"], ["/**"], mode="deny"),
            ],
        )

    def _save_report(self, outcome, stopped_because=None):
        built = [current for current in self._rounds if current.is_built]
        report = RunReport(
            outcome=outcome, stopped_because=stopped_because, folder=self.folder,
            deck=built[-1].build.deck if built else None,
            rounds=[current.report() for current in self._rounds],
            limits=self._limits, model_calls=self._log.model_calls,
            input_tokens=self._log.input_tokens, output_tokens=self._log.output_tokens,
            files_read=self._log.files_read,
        )
        self._log.record("run_ended", outcome=outcome, stopped_because=stopped_because)
        self._workspace.file(f"{self.folder}/run-report.json").write_text(
            report.model_dump_json(indent=2), "utf-8"
        )
        return report


def _stop_when_built(current: Round):
    """End the agent's work once the Deck exists, so that no model call is spent on a closing message."""
    @before_model(can_jump_to=["end"])
    def stop_when_built(state, runtime):
        return {"jump_to": "end"} if current.is_built else None

    return stop_when_built


def _disable_helper_agents(model):
    """Deep Agents adds a general helper agent unless the model's profile says otherwise."""
    provider = model._get_ls_params().get("ls_provider")
    register_harness_profile(
        provider, HarnessProfile(general_purpose_subagent=GeneralPurposeSubagentProfile(enabled=False))
    )
