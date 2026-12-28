"""Shared state passed between the graph nodes."""
from typing import TypedDict


class AgentState(TypedDict):
    code: str           # current code to run/fix
    error: str          # error message from the runner
    iteration: int      # number of fix attempts so far
    passed: bool        # whether the last execution succeeded
    history: list[str]  # log of attempts
