"""Run all 5 Thunder Hackathon sample test cases."""

from __future__ import annotations

import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from runtime import JavaScriptError, JavaScriptRuntime, create_backend  # noqa: E402

TEST_CASES = [
    {
        "name": "TC-1: Odd / Even Checker",
        "file": "tc1_odd_even.js",
        "expected": "7 is Odd\n",
    },
    {
        "name": "TC-2: Triangle Pattern using For Loop",
        "file": "tc2_triangle.js",
        "expected": "*\n**\n***\n****\n*****\n",
    },
    {
        "name": "TC-3: Armstrong Number",
        "file": "tc3_armstrong.js",
        "expected": "true\nfalse\n",
    },
    {
        "name": "TC-4: Array Reverse",
        "file": "tc4_array_reverse.js",
        "expected": "Original: 1, 2, 3, 4, 5\nReversed: 5, 4, 3, 2, 1\n",
    },
    {
        "name": "TC-5: String Palindrome Check",
        "file": "tc5_palindrome.js",
        "expected": "racecar is a Palindrome\n",
    },
]


def run_tests() -> int:
    backend = create_backend()
    print("=" * 60)
    print("Thunder Hackathon 2.0 — Test Suite")
    print(f"Engine: {backend.name}")
    print("=" * 60)

    passed = 0
    failed = 0
    tests_dir = Path(__file__).resolve().parent

    for case in TEST_CASES:
        code = (tests_dir / case["file"]).read_text(encoding="utf-8")
        buffer = io.StringIO()
        runtime = JavaScriptRuntime(output=buffer, backend=backend)

        try:
            runtime.execute(code)
            actual = buffer.getvalue()
            ok = actual == case["expected"]
        except JavaScriptError as exc:
            actual = f"ERROR: {exc}"
            ok = False
        except Exception as exc:  # noqa: BLE001
            actual = f"ERROR: {exc}"
            ok = False

        status = "PASS" if ok else "FAIL"
        points = 20 if ok else 0
        print(f"\n[{status}] {case['name']} ({points}/20)")

        if not ok:
            print("Expected:")
            print(repr(case["expected"]))
            print("Actual:")
            print(repr(actual))
            failed += 1
        else:
            passed += 1

    total = passed * 20
    print("\n" + "=" * 60)
    print(f"Results: {passed}/{len(TEST_CASES)} passed — Score: {total}/100")
    print("=" * 60)

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(run_tests())
