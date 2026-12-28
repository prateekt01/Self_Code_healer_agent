"""Static AST-based security audit for generated code.

Note: this is a blocklist pre-filter, not a sandbox. It can be bypassed
(for example via aliases such as `f = eval`, `getattr`, or unlisted modules
such as `builtins` or `io`), so untrusted code still needs isolated execution.
"""

import ast

FORBIDDEN_IMPORTS: set[str] = {
    "os",
    "subprocess",
    "socket",
    "shutil",
    "sys",
    "pathlib",
    "importlib",
}

FORBIDDEN_CALLS: set[str] = {"eval", "exec", "compile", "__import__", "open"}


def _get_call_name(node: ast.Call) -> str | None:
    """Return the called name for Name or Attribute calls, else None."""
    if isinstance(node.func, ast.Name):
        return node.func.id
    if isinstance(node.func, ast.Attribute):
        return node.func.attr
    return None


def _get_imported_modules(node: ast.AST) -> list[str]:
    """Return the module names imported by an import node."""
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    if isinstance(node, ast.ImportFrom) and node.module:
        return [node.module]
    return []


def audit_code(code: str) -> tuple[bool, str]:
    """Check code for syntax errors, forbidden imports and forbidden calls.

    Returns:
        (True, "Safe") if no rule matched, otherwise (False, reason).
    """
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return False, f"Syntax error: {e}"

    for node in ast.walk(tree):
        for name in _get_imported_modules(node):
            if name.split(".")[0] in FORBIDDEN_IMPORTS:
                return False, f"Forbidden import: {name}"

        if isinstance(node, ast.Call):
            call_name = _get_call_name(node)
            if call_name in FORBIDDEN_CALLS:
                return False, f"Forbidden call: {call_name}"

    return True, "Safe"