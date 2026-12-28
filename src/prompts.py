"""Prompt construction and response parsing."""
import re

_CODE_BLOCK = re.compile(r"```(?:python|py)?[ \t]*\r?\n(.*?)```", re.DOTALL | re.IGNORECASE)


def build_fix_prompt(code: str, error: str) -> str:
    """Ask the LLM to fix `code` given the traceback in `error`."""
    return (
        "You are a Python debugging assistant. Fix the code below using the traceback/error.\n"
        "Return ONLY the corrected, complete Python code inside a single triple-backtick "
        "code block, with no extra explanation.\n\n"
        f"Code:\n```python\n{code}\n```\n\n"
        f"Error:\n{error or 'No error captured yet. Fix any bugs you find.'}\n"
    )


def extract_code_block(text: str) -> str:
    """Return the first fenced code block, or the stripped text if there is none."""
    match = _CODE_BLOCK.search(text)
    return match.group(1).strip() if match else text.strip()
