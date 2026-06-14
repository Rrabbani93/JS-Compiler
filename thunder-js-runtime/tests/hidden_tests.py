"""Extra tests for hidden-case-style JavaScript features."""

from __future__ import annotations

import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from runtime import JavaScriptError, JavaScriptRuntime, create_backend  # noqa: E402

HIDDEN_STYLE_TESTS = [
    {
        "name": "Array map/filter/reduce",
        "code": """
const nums = [1, 2, 3, 4, 5];
const evens = nums.filter(n => n % 2 === 0);
const doubled = evens.map(n => n * 2);
const sum = doubled.reduce((a, b) => a + b, 0);
console.log(evens.join(","));
console.log(doubled.join(","));
console.log(sum);
""",
        "expected": "2,4\n4,8\n12\n",
    },
    {
        "name": "String methods",
        "code": """
const s = "  Hello World  ";
console.log(s.trim().toLowerCase().includes("hello"));
console.log("abc-def".replace(/-/g, "_"));
""",
        "expected": "true\nabc_def\n",
    },
    {
        "name": "Math and Date",
        "code": """
console.log(Math.floor(7 / 2));
const d = new Date("2024-01-15T00:00:00.000Z");
console.log(d.getUTCFullYear());
""",
        "expected": "3\n2024\n",
    },
    {
        "name": "Objects and spread",
        "code": """
const base = { a: 1, b: 2 };
const merged = { ...base, b: 99, c: 3 };
console.log(JSON.stringify(merged));
""",
        "expected": '{"a":1,"b":99,"c":3}\n',
    },
    {
        "name": "Switch and while",
        "code": """
let x = 2;
let label = "";
switch (x) {
  case 1: label = "one"; break;
  case 2: label = "two"; break;
  default: label = "other";
}
let n = 3;
let total = 0;
while (n > 0) { total += n; n--; }
console.log(label);
console.log(total);
""",
        "expected": "two\n6\n",
    },
]


def run_hidden_tests() -> int:
    backend = create_backend()
    print("=" * 60)
    print("Hidden-Style Feature Tests")
    print(f"Engine: {backend.name}")
    print("=" * 60)

    failed = 0
    for case in HIDDEN_STYLE_TESTS:
        buffer = io.StringIO()
        runtime = JavaScriptRuntime(output=buffer, backend=backend)
        try:
            runtime.execute(case["code"])
            actual = buffer.getvalue()
            ok = actual == case["expected"]
        except JavaScriptError as exc:
            actual = f"ERROR: {exc}"
            ok = False

        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {case['name']}")
        if not ok:
            print("  expected:", repr(case["expected"]))
            print("  actual:  ", repr(actual))
            failed += 1

    print("=" * 60)
    print(f"Hidden tests failed: {failed}/{len(HIDDEN_STYLE_TESTS)}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(run_hidden_tests())
