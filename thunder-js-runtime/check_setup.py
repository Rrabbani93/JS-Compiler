#!/usr/bin/env python3
"""Verify Python version and JS engine availability."""

from __future__ import annotations

import sys


def main() -> int:
    print("Thunder JS Runtime — Setup Check")
    print("-" * 40)
    print(f"Python: {sys.version.split()[0]}")

    if sys.version_info < (3, 8):
        print("FAIL: Python 3.8+ required")
        return 1

    try:
        from runtime import JavaScriptRuntime

        runtime = JavaScriptRuntime()
        lines = runtime.run("console.log('setup ok'); console.log(2 + 2);")
        print(f"Engine: {runtime.engine_name}")
        print(f"Smoke test output: {lines}")

        if lines == ["setup ok", "4"]:
            print("PASS: Runtime is ready")
            return 0

        print("FAIL: Unexpected smoke test output")
        return 1
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL: {exc}")
        print("\nInstall dependencies with:")
        print("  pip install -r requirements.txt")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
