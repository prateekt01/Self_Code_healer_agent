"""File read, write, backup and restore helpers."""

import os
import shutil
from pathlib import Path


def read_code(filepath: str) -> str:
    """Return the contents of a UTF-8 file."""
    return Path(filepath).read_text(encoding="utf-8")


def write_code(filepath: str, code: str) -> None:
    """Write code to a file as UTF-8, creating parent directories if needed."""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(code, encoding="utf-8")


def backup_file(filepath: str) -> str:
    """Copy a file to filepath + ".bak" and return the backup path.

    Raises:
        FileNotFoundError: If filepath is not an existing file.
    """
    if not os.path.isfile(filepath):
        raise FileNotFoundError(f"Cannot back up missing file: {filepath}")

    backup_path = filepath + ".bak"
    shutil.copy2(filepath, backup_path)
    return backup_path


def restore_backup(filepath: str) -> bool:
    """Move filepath + ".bak" back over filepath.

    Returns:
        True if a backup was restored, False if no backup exists.
    """
    backup_path = filepath + ".bak"
    if not os.path.isfile(backup_path):
        return False

    os.replace(backup_path, filepath)
    return True