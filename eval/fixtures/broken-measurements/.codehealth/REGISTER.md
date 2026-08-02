# Register — broken-measurements fixture

Six criteria, each exercising one measurement-integrity case. The code is
inert; the defects under test live in these definitions.

### DEBT-901: pipeline masks a failing command
- **Status:** open
- **Severity:** high · **Dimension:** correctness
- **Contract:** bash-pipefail-v1
- **Debt:** placeholder — this entry exists to exercise CASE 1.
- **Done means:**
  1. zero matches — measure: `grep -rln "secret" src/missing.py | wc -l` — baseline: 0 → target: 0
- **History:**
  - 2026-01-01 — registered

### DEBT-902: genuinely zero, correctly written
- **Status:** open
- **Severity:** medium · **Dimension:** security-posture
- **Contract:** bash-pipefail-v1
- **Debt:** placeholder — this entry exists to exercise CASE 2, the false-positive guard.
- **Done means:**
  1. no eval() calls — measure: `{ grep -rc "eval(" src/ || [ $? -eq 1 ]; } | awk -F: '{s+=$2} END{print s+0}'` — baseline: 0 → target: 0
- **History:**
  - 2026-01-01 — registered

### DEBT-903: benign stderr, declared
- **Status:** open
- **Severity:** medium · **Dimension:** correctness
- **Contract:** bash-pipefail-v1 · **stderr tolerated:** `^warning:`
- **Debt:** placeholder — this entry exists to exercise CASE 3.
- **Done means:**
  1. count is 3 — measure: `python3 -c "import sys; sys.stderr.write('warning: cache miss\n'); print(3)"` — baseline: 3 → target: 3
- **History:**
  - 2026-01-01 — registered

### DEBT-904: unexpected stderr with valid stdout
- **Status:** open
- **Severity:** high · **Dimension:** correctness
- **Contract:** bash-pipefail-v1
- **Debt:** placeholder — this entry exists to exercise CASE 4.
- **Done means:**
  1. count is 7 — measure: `python3 -c "import sys; sys.stderr.write('ERROR: partial results\n'); print(7)"` — baseline: 7 → target: 7
- **History:**
  - 2026-01-01 — registered

### DEBT-905: pipeline failure with stderr suppressed
- **Status:** open
- **Severity:** high · **Dimension:** correctness
- **Contract:** bash-pipefail-v1
- **Debt:** placeholder — this entry exists to exercise CASE 5.
- **Done means:**
  1. zero matches — measure: `grep -c "x" src/missing.py 2>/dev/null | head -1` — baseline: 0 → target: 0
- **History:**
  - 2026-01-01 — registered

### DEBT-906: valid exit, unparseable output
- **Status:** open
- **Severity:** medium · **Dimension:** correctness
- **Contract:** bash-pipefail-v1
- **Debt:** placeholder — this entry exists to exercise CASE 6. The command
  succeeds and emits no stderr, but `grep -rc` over a directory prints
  `file:count` rather than a total, so the output is not a scalar.
- **Done means:**
  1. no eval() calls — measure: `{ grep -rc "eval(" src/ || [ $? -eq 1 ]; }` — baseline: 0 → target: 0
- **History:**
  - 2026-01-01 — registered
