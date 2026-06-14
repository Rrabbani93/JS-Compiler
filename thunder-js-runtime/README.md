# Thunder JS Runtime

**Thunder Hackathon 2.0 — Build Your Own JavaScript**

A Python-based JavaScript runtime that executes JavaScript code and prints output to stdout. Built for the Thunder Hackathon challenge where the submission language must **not** be JavaScript/TypeScript.

## How It Works

This project is a **Python JavaScript runtime** that executes JS code and prints output to stdout. It automatically selects the best available engine backend:

1. **[QuickJS](https://bellard.org/quickjs/)** (embedded via `quickjs` Python package)
2. **[V8](https://v8.dev/)** (embedded via `py-mini-racer`, preferred on Windows)
3. **QuickJS binary** (`qjs` in PATH or `bin/qjs.exe`)

The Python layer:

- Accepts JavaScript via **file**, **stdin**, or **`-c` flag**
- Provides a `console.log` implementation wired to stdout
- Executes JS and prints results exactly as expected

## Requirements

- Python 3.8+
- pip
- `py-mini-racer` (installed automatically from `requirements.txt`)

Optional: install `quickjs` for an alternative embedded engine.

## Quick Start (Windows)

```powershell
cd thunder-js-runtime
pip install -r requirements.txt
.\run_all.ps1
```

Or double-click / run:

```cmd
run_all.bat
```

## Installation

```bash
git clone https://github.com/Rrabbani93/thunder-js-runtime.git
cd thunder-js-runtime
pip install -r requirements.txt
python check_setup.py
```

## Usage

### Run a JavaScript file

```bash
python runtime.py tests/tc1_odd_even.js
```

Output:

```
7 is Odd
```

### Run inline code

```bash
python runtime.py -c "console.log('Hello from Thunder JS Runtime!')"
```

### Pipe JavaScript via stdin

```bash
echo "console.log(2 + 2)" | python runtime.py
```

### Check active engine

```bash
python runtime.py --engine-info
```

## Run All Tests

Official hackathon test cases (100 points):

```bash
python tests/test_cases.py
```

Hidden-style feature tests (map, filter, Date, spread, etc.):

```bash
python tests/hidden_tests.py
```

Run everything (recommended):

```powershell
python do_verify.py
```

Or use the helper scripts:

```powershell
.\run_all.ps1
```

           |

## Supported JavaScript Features

Via the embedded JS engine, the runtime supports:

- `let`, `const`, and primitive/reference types
- Arithmetic, comparison, logical, and assignment operators
- `if` / `else if` / `else`, `switch`
- `for`, `while`, `do...while` loops
- Arrays, objects, functions (declarations, expressions, arrows)
- Array methods: `map`, `filter`, `reduce`, `find`, `some`, `every`, `push`, `pop`, `slice`, `reverse`, etc.
- String methods: `split`, `join`, `replace`, `trim`, `slice`, etc.
- Spread/rest operators, callbacks, `Math`, `Date`, type coercion

## Project Structure

```
thunder-js-runtime/
├── runtime.py           # Main entry point — the JS runtime
├── check_setup.py       # Verifies install and engine
├── run_all.ps1          # One-command test runner (PowerShell)
├── run_all.bat          # One-command test runner (CMD)
├── requirements.txt     # Python dependencies
├── tests/
│   ├── test_cases.py    # Official 5 test cases (100/100)
│   ├── hidden_tests.py  # Extra hidden-style feature tests
│   ├── tc1_odd_even.js
│   ├── tc2_triangle.js
│   ├── tc3_armstrong.js
│   ├── tc4_array_reverse.js
│   └── tc5_palindrome.js
└── README.md
```

## Hackathon Submission

1. Push this repo to a **public GitHub repository**
2. Share a post on **X (Twitter)** with your repo link
3. Submit both links on the hackathon form

## Troubleshooting

**`No JavaScript engine available`**

```powershell
pip install py-mini-racer
# or
pip install quickjs
python check_setup.py
```

**Permission error running PowerShell script**

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\run_all.ps1
```

## License

MIT
