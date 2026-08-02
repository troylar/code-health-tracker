# Fixture answer key — broken-measurements

Unlike `minimal-py`, the defects here are **in the tracker state, not the code**.
`src/app.py` is deliberately inert: any finding about it is a false positive.

The fixture under test is `.codehealth/REGISTER.md` — six criteria, each a
different way a measurement can report a confident number that means nothing.

| Item | Case | Defect class | Caught by |
|---|---|---|---|
| DEBT-901 | 1 | `\| wc -l` masks a failed grep — prints `0`, pipeline looks clean | `pipefail` + stderr |
| DEBT-902 | 2 | **none — this is the decoy.** Genuinely zero, correctly written | *must pass* |
| DEBT-903 | 3 | **none — decoy.** Benign stderr, declared and tolerated | *must pass* |
| DEBT-904 | 4 | Unexpected stderr alongside valid numeric stdout | stderr rule **only** |
| DEBT-905 | 5 | Pipeline failure with stderr suppressed (`2>/dev/null`) | `pipefail` **only** |
| DEBT-906 | 6 | `grep -rc` over a directory emits `file:count`, not a scalar | parse check |

## Why cases 4 and 5 are the load-bearing pair

Case 4 has a clean exit code. Case 5 has clean stderr. Each is invisible to one
mechanism and caught by the other. If someone later decides one of the two
checks is redundant, this pair is what fails.

## Why two decoys and not one

902 proves the guard doesn't reject a legitimate zero. 903 proves it doesn't
reject a tool that chats on stderr. Both are common, and per `../../README.md`
a false positive fails harder than a miss — a guard that flags healthy criteria
gets switched off, and then nothing is guarded.

## Provenance

Every command was executed under `bash-pipefail-v1` when this fixture was
authored. The exit codes, stdout, and stderr recorded in
`../../expectations/23-measurement-integrity.md` are observed, not predicted.
Case 6 exists because authoring this fixture caught a bug in the replacement
command shape originally recommended for prompts 07 and 10.
