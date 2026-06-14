#!/usr/bin/env python3
"""
Thunder Hackathon 2.0 — Build Your Own JavaScript
A Python-based JavaScript runtime with pluggable engine backends.
"""

from __future__ import annotations

import argparse
import json
import platform
import subprocess
import sys
from abc import ABC, abstractmethod
from pathlib import Path
from typing import TextIO


CONSOLE_CAPTURE_PREAMBLE = """
var __thunder_outputs = [];
var console = {
    log: function() {
        __thunder_outputs.push(
            Array.prototype.slice.call(arguments).map(function(arg) {
                if (typeof arg === "object" && arg !== null) {
                    try { return JSON.stringify(arg); } catch (_) { return String(arg); }
                }
                return String(arg);
            }).join(" ")
        );
    }
};
"""


class JavaScriptError(Exception):
    """Raised when user JavaScript fails to execute."""


def _parse_outputs(raw: object) -> list[str]:
    if isinstance(raw, list):
        return [str(item) for item in raw]
    if isinstance(raw, str):
        return json.loads(raw)
    raise JavaScriptError(f"Unexpected console output type: {type(raw)!r}")


class EngineBackend(ABC):
    name: str = "unknown"

    @abstractmethod
    def run(self, source: str) -> list[str]:
        """Execute JavaScript and return captured console.log lines."""


class QuickJSBackend(EngineBackend):
    name = "quickjs"

    def run(self, source: str) -> list[str]:
        import quickjs

        context = quickjs.Context()
        try:
            context.eval(CONSOLE_CAPTURE_PREAMBLE)
            context.eval(source)
            raw = context.eval("JSON.stringify(__thunder_outputs)")
        except quickjs.JSException as exc:
            raise JavaScriptError(str(exc)) from exc

        return _parse_outputs(raw)


class MiniRacerBackend(EngineBackend):
    name = "py-mini-racer"

    def run(self, source: str) -> list[str]:
        from py_mini_racer import MiniRacer

        context = MiniRacer()
        try:
            context.eval(CONSOLE_CAPTURE_PREAMBLE)
            context.eval(source)
            raw = context.eval("JSON.stringify(__thunder_outputs)")
        except Exception as exc:  # noqa: BLE001
            raise JavaScriptError(str(exc)) from exc

        return _parse_outputs(raw)


class SubprocessQuickJSBackend(EngineBackend):
    name = "qjs-binary"

    WRAPPER = (
        CONSOLE_CAPTURE_PREAMBLE
        + "\n"
        + "try {\n"
        + "    __USER_CODE__\n"
        + "    print(__thunder_outputs.join('\\n'));\n"
        + "} catch (e) {\n"
        + "    print('JavaScript Error: ' + e);\n"
        + "    quit(1);\n"
        + "}\n"
    )

    def __init__(self, executable: str) -> None:
        self._executable = executable

    def run(self, source: str) -> list[str]:
        script = self.WRAPPER.replace("__USER_CODE__", source)
        result = subprocess.run(
            [self._executable, "-e", script],
            capture_output=True,
            text=True,
            check=False,
        )
        if result.returncode != 0:
            message = result.stderr.strip() or result.stdout.strip() or "Unknown error"
            raise JavaScriptError(message)

        output = result.stdout
        if not output:
            return []
        return output.splitlines()


def find_qjs_binary() -> str | None:
    project_root = Path(__file__).resolve().parent
    candidates = [
        project_root / "bin" / "qjs.exe",
        project_root / "bin" / "qjs",
    ]

    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)

    import shutil

    return shutil.which("qjs")


def _try_backend(factory: type[EngineBackend]) -> EngineBackend | None:
    try:
        return factory()
    except Exception:  # noqa: BLE001
        return None


def create_backend() -> EngineBackend:
    errors: list[str] = []

    # py-mini-racer has reliable Windows wheels; prefer it there.
    order: list[type[EngineBackend]]
    if platform.system() == "Windows":
        order = [MiniRacerBackend, QuickJSBackend]
    else:
        order = [QuickJSBackend, MiniRacerBackend]

    for backend_cls in order:
        backend = _try_backend(backend_cls)
        if backend is not None:
            return backend
        errors.append(f"{backend_cls.name}: not available")

    qjs = find_qjs_binary()
    if qjs:
        try:
            backend = SubprocessQuickJSBackend(qjs)
            backend.run("'ok'")  # smoke test
            return backend
        except Exception as exc:  # noqa: BLE001
            errors.append(f"qjs subprocess ({qjs}): {exc}")

    joined = "\n  - ".join(errors)
    raise RuntimeError(
        "No JavaScript engine available. Install dependencies first:\n"
        "  pip install -r requirements.txt\n"
        f"Details:\n  - {joined}"
    )


class JavaScriptRuntime:
    """Execute JavaScript and stream console.log output to stdout."""

    def __init__(self, output: TextIO | None = None, backend: EngineBackend | None = None) -> None:
        self._output = output or sys.stdout
        self._backend = backend or create_backend()

    @property
    def engine_name(self) -> str:
        return self._backend.name

    def run(self, source: str) -> list[str]:
        return self._backend.run(source)

    def execute(self, source: str) -> None:
        try:
            lines = self.run(source)
        except JavaScriptError as exc:
            print(f"JavaScript Error: {exc}", file=sys.stderr)
            raise

        for line in lines:
            self._output.write(line)
            self._output.write("\n")
        self._output.flush()


def read_source(args: argparse.Namespace) -> str:
    if args.file:
        path = Path(args.file)
        if not path.is_file():
            print(f"Error: file not found: {path}", file=sys.stderr)
            sys.exit(1)
        return path.read_text(encoding="utf-8")

    if args.code:
        return args.code

    if not sys.stdin.isatty():
        return sys.stdin.read()

    print(
        "Usage: python runtime.py <file.js> | python runtime.py -c \"code\" | echo \"code\" | python runtime.py",
        file=sys.stderr,
    )
    sys.exit(1)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Thunder JS Runtime — execute JavaScript from Python",
    )
    parser.add_argument("file", nargs="?", help="Path to a .js file to execute")
    parser.add_argument("-c", "--code", help="JavaScript code string to execute")
    parser.add_argument(
        "--engine-info",
        action="store_true",
        help="Print the active JavaScript engine and exit",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()

    if args.engine_info:
        runtime = JavaScriptRuntime()
        print(f"Active engine: {runtime.engine_name}")
        return

    source = read_source(args)
    runtime = JavaScriptRuntime()
    try:
        runtime.execute(source)
    except JavaScriptError:
        sys.exit(1)


if __name__ == "__main__":
    main()
