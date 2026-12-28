"""CLI entry point: python main.py [path/to/file.py]"""
import sys
from pathlib import Path

from src.graph import build_graph
from src.state import AgentState
from src.tools.executor import run_code
from src.tools.file_manager import backup_file, read_code, write_code

DEFAULT_FILE = "sample_buggy.py"
SAMPLE_CODE = """\
def divide(a, b):
    return a / b


print(divide(10, 0))
"""


def main() -> None:
    filepath = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_FILE

    if not Path(filepath).exists():
        # Only the default sample is auto-created; a mistyped path is an error.
        if filepath != DEFAULT_FILE:
            sys.exit(f"File not found: {filepath}")
        Path(filepath).write_text(SAMPLE_CODE, encoding="utf-8")
        print(f"Created sample file: {filepath}")

    code = read_code(filepath)

    # Note: this first run executes your own file as-is, without an audit.
    initial = run_code(code, timeout=10)
    if initial["returncode"] == 0:
        print(f"{filepath} already runs successfully. Nothing to fix.")
        return

    state: AgentState = {
        "code": code,
        "error": initial["stderr"] or initial["stdout"],
        "iteration": 0,
        "passed": False,
        "history": [],
    }
    print(f"=== Initial error ===\n{state['error']}")

    final = build_graph().invoke(state, {"recursion_limit": 10})
    print("\n".join(final["history"]))

    if final["passed"]:
        backup_file(filepath)  # creates the .bak before overwriting
        write_code(filepath, final["code"])
        print(f"\n=== SUCCESS: {filepath} updated ===\n{final['code']}")
    else:
        print(f"\n=== FAILED: {filepath} left unchanged ===\n{final['error']}")


if __name__ == "__main__":
    main()