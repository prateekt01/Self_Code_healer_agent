"""Run Python code in a separate process.

WARNING: this is NOT a sandbox. The code has your user's file and network access.
(File backup and AST security audit will be added later.)
"""
import subprocess
import sys


def run_code(code: str, timeout: int = 10) -> dict:
    """Execute `code` and return its returncode, stdout and stderr."""
    try:
        result = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return {"returncode": -1, "stdout": "", "stderr": "Execution timed out"}
    return {"returncode": result.returncode, "stdout": result.stdout, "stderr": result.stderr}
