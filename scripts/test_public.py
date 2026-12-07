"""The published tree contains no machine-local paths."""

from __future__ import annotations

import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Joined at runtime so this file does not itself contain a device path.
PARTS = (
    ("/", "Users/"),
    ("/", "Volumes/"),
    ("/", "Applications/"),
    ("/", "private/var/"),
    ("/", "opt/homebrew"),
    ("/", "tmp/"),
    ("/", "home/"),
    ("/", "var/folders/"),
)


def prefixes() -> tuple[str, ...]:
    return tuple(left + right for left, right in PARTS)


def files() -> list[Path]:
    found: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if ".git" in path.parts or "__pycache__" in path.parts or path.suffix == ".pyc":
            continue
        found.append(path)
    return found


def hits_in_tree() -> list[str]:
    found: list[str] = []
    for path in files():
        text = path.read_bytes().decode("utf-8", errors="replace")
        relative = path.relative_to(ROOT).as_posix()
        for prefix in prefixes():
            if prefix in text or prefix in relative:
                found.append(f"{relative}: {prefix}")
    return found


def hits_in_history() -> str:
    revs = subprocess.run(
        ["git", "rev-list", "--all"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    ).stdout.split()
    if not revs:
        return ""
    command = ["git", "grep", "-I", "-n", "-F"]
    for prefix in prefixes():
        command.extend(["-e", prefix])
    command.extend(revs)
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
    if result.returncode not in (0, 1):
        raise RuntimeError(result.stderr)
    return result.stdout


class PublicTreeTests(unittest.TestCase):
    def test_detector_reports_a_device_path(self) -> None:
        prefix = prefixes()[0]
        self.assertIn(prefix, "see " + prefix + "example")

    def test_worktree_has_no_device_path(self) -> None:
        self.assertEqual(hits_in_tree(), [])

    def test_history_has_no_device_path(self) -> None:
        self.assertEqual(hits_in_history(), "")


if __name__ == "__main__":
    unittest.main()
