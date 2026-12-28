"""Tests for the executor, file manager and security audit tools."""

from pathlib import Path

from src.tools.executor import run_code
from src.tools.file_manager import (
    backup_file,
    read_code,
    restore_backup,
    write_code,
)
from src.tools.security_audit import audit_code


# Executor


def test_run_code_success() -> None:
    result = run_code("print(2+2)", timeout=5)

    assert result["returncode"] == 0
    assert "4" in result["stdout"]


def test_run_code_zero_division() -> None:
    result = run_code("print(1/0)", timeout=5)

    assert result["returncode"] != 0
    assert "ZeroDivisionError" in result["stderr"]


def test_run_code_timeout() -> None:
    result = run_code("import time; time.sleep(5)", timeout=1)

    timed_out = result.get("timed_out") or result.get("timeout")
    assert timed_out or result["returncode"] != 0


# File manager


def test_write_read_roundtrip(tmp_path: Path) -> None:
    filepath = str(tmp_path / "nested" / "script.py")
    code = "print('héllo')\n"

    write_code(filepath, code)

    assert read_code(filepath) == code


def test_backup_and_restore(tmp_path: Path) -> None:
    filepath = str(tmp_path / "script.py")
    original = "x = 1\n"
    write_code(filepath, original)

    backup_path = backup_file(filepath)

    assert backup_path == filepath + ".bak"
    assert Path(backup_path).exists()

    write_code(filepath, "x = 2\n")

    assert restore_backup(filepath) is True
    assert read_code(filepath) == original
    assert not Path(backup_path).exists()


def test_restore_backup_missing(tmp_path: Path) -> None:
    filepath = str(tmp_path / "script.py")

    assert restore_backup(filepath) is False


# Security audit


def test_audit_safe_code() -> None:
    assert audit_code("print('hi')") == (True, "Safe")


def test_audit_forbidden_import() -> None:
    is_safe, reason = audit_code("import os")

    assert is_safe is False
    assert "Forbidden import" in reason


def test_audit_forbidden_call() -> None:
    is_safe, reason = audit_code("eval('1+1')")

    assert is_safe is False
    assert "Forbidden call" in reason


def test_audit_syntax_error() -> None:
    is_safe, reason = audit_code("def f(:")

    assert is_safe is False
    assert "Syntax error" in reason