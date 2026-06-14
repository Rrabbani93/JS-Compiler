#!/usr/bin/env python3
"""Run full verification and write VERIFY.log."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOG = ROOT / "VERIFY.log"

COMMANDS = [
    ["python", "--version"],
    ["python", "-m", "pip", "install", "-r", "requirements.txt"],
    ["python", "check_setup.py"],
    ["python", "tests/test_cases.py"],
    ["python", "tests/hidden_tests.py"],
    ["python", "runtime.py", "tests/tc1_odd_even.js"],
    ["python", "runtime.py", "-c", "console.log(2+2)"],
]


def run_step(command: list[str]) -> tuple[int, str, str]:
    result = subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode, result.stdout, result.stderr


def main() -> int:
    lines: list[str] = []
    all_ok = True

    for command in COMMANDS:
        lines.append(f"\n$ {' '.join(command)}")
        lines.append("-" * 60)
        code, stdout, stderr = run_step(command)
        if stdout:
            lines.append(stdout.rstrip())
        if stderr:
            lines.append(stderr.rstrip())
        lines.append(f"[exit code: {code}]")
        if code != 0:
            all_ok = False

    log_text = "\n".join(lines) + "\n"
    LOG.write_text(log_text, encoding="utf-8")

    score = "unknown"
    if "Score: 100/100" in log_text:
        score = "100/100"
    elif "Score:" in log_text:
        for line in log_text.splitlines():
            if "Score:" in line:
                score = line.strip()
                break

    summary = (
        "\n=== VERIFICATION SUMMARY ===\n"
        f"All commands ok: {all_ok}\n"
        f"Parsed score: {score}\n"
        f"Log written to: {LOG}\n"
    )
    print(summary)
    LOG.write_text(log_text + summary, encoding="utf-8")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
