"""Demo: fix a deliberately buggy script."""
from src.graph import build_graph
from src.state import AgentState
from src.tools.executor import run_code

BUGGY_CODE = """\
def average(numbers):
    return sum(numbers) / len(numbers)

print(average([2, 4, 6]))
print(average([]))
"""


def main() -> None:
    # Run once first so the LLM's first attempt sees the real traceback.
    initial = run_code(BUGGY_CODE)
    state: AgentState = {
        "code": BUGGY_CODE,
        "error": initial["stderr"],
        "iteration": 0,
        "passed": False,
        "history": [],
    }
    print("=== Buggy code ===\n" + BUGGY_CODE)
    print("=== Initial error ===\n" + initial["stderr"])

    # recursion_limit=10 is enough for MAX_RETRIES up to 4 (2 steps per attempt).
    stream = build_graph().stream(state, {"recursion_limit": 10}, stream_mode="updates")
    for step in stream:
        for node, update in step.items():
            state.update(update)
            print(f"[{node}] {state['history'][-1]}")

    print("\n=== Result:", "SUCCESS" if state["passed"] else "GAVE UP", "===")
    print(state["code"])


if __name__ == "__main__":
    main()
