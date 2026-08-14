# 05 — Security Review (exposure-focused)

**Use when:** the scorecard graded security D or worse, or the team wants a full read on exposure. This is not a pentest — it's "what is our realistic exposure today, and what must be fixed first." Authorized use on systems you/your team operate.

---

```
TRACKER_DIR: .codehealth/   [any path — e.g. ../assessments/<repo>/ — when the assessed
repo must not be written into]
ALLOW_REPOSITORY_WRITES: no
If the canonical TRACKER_DIR is equal to or inside the assessed repository, STOP
unless that line above is explicitly changed to `yes` in THIS pasted prompt.
Permission to write into the repository is never inherited from an existing
manifest — a leftover tracker from an earlier in-repo assessment would
otherwise re-grant it silently. Each paste carries its own permission.

Throughout this prompt, `.codehealth/X` means `<TRACKER_DIR>/X` by literal prefix
replacement — NOT `<TRACKER_DIR>/.codehealth/X`. Applies to the whole document, reads
and writes alike. The tracker writes nowhere else.

**Validate the tracker before reading or writing anything.** Read the
`## Tracker manifest` at the top of `.codehealth/CONTEXT.md` and confirm:
- `repo_identity` matches this repository: normalized `origin` remote —
  credentials stripped, trailing `.git` removed, host lowercased, SSH and
  HTTPS forms reduced to the same `host/org/repo`
- `assessed_repo` matches this checkout's canonical path. Identity alone
  cannot tell two clones of one repository apart, so both are required
- `tracker_root` matches the TRACKER_DIR you were given — **canonicalize the
  supplied value first** (resolve symlinks; for a path that doesn't exist yet,
  resolve its nearest existing ancestor), then compare component-for-component
  against the manifest. `../assessments/api/` and `/work/assessments/api` are
  the same directory; a literal string comparison would reject a valid run
- if `external_only: yes`, that root is NOT inside the assessed repository

A mismatch, or a missing manifest, means **stop and ask** — write nothing and
create nothing. Only [PRE-context](PRE-context.md) establishes a tracker; an
empty location here is not a first run, it means the root is wrong or a step
was skipped. Writing anyway puts findings where nobody will look, or into a
repository that was meant to stay clean.

A tracker that already contains files proves nothing by itself — it may
belong to another checkout, fork, client, or an earlier assessment. The
manifest is what proves it is this one.

Before anything else, read .codehealth/CONTEXT.md for the exposure picture
(internet-facing vs internal, what sensitive data is in scope) and the
compliance regimes that apply — both shape severity heavily. Also read
.codehealth/PROFILE.md for the system map and
.codehealth/baseline/scorecard.md if present, for its security findings as
starting leads.

Take a security reading of this codebase: a code-level assessment of
realistic current exposure, not checkbox compliance.
Findings describe the code and its exposure, never the people who wrote it —
this report will be read by the team that built the system.
Read the actual code; cite files for every finding. Rank by exploitability ×
impact, not by category count.

## Sweep these areas

### Secrets & credentials
- Hardcoded secrets, API keys, connection strings — in code, config,
  committed .env files, CI files, or git history (`git log -p` on config
  files if feasible)
- How secrets are supposed to flow (env/vault) vs how they actually do

### Authentication & session handling
- Roll-your-own auth vs framework? Password hashing algorithm and cost?
- Session/token handling: expiry, revocation, cookie flags, JWT validation
  (signature, issuer, audience, expiry actually checked?)
- Endpoints that skip the auth middleware — enumerate routes and find the
  unprotected ones. Which are unprotected on purpose?

### Authorization
- Is every request authorized server-side, or only at the UI/route level?
- IDOR: find endpoints that take an ID and check whether ownership is
  verified before access. This is the most common real-world hole — spend
  time here.

### Injection & input handling
- SQL built by concatenation/f-string anywhere (including "internal" scripts)
- Command execution, eval/exec, unsafe deserialization (pickle, yaml.load),
  SSRF via user-supplied URLs
- File upload handling: type/size validation, storage location, path traversal

### Data exposure
- PII/secrets in logs, error responses leaking stack traces or SQL,
  overly-broad API responses (returning whole user objects)
- Transport: any non-TLS calls, cert verification disabled anywhere
  (verify=False, rejectUnauthorized: false)

### Dependencies
- Run the ecosystem's audit tool (npm audit / pip-audit / etc.) if available;
  otherwise flag notably old or abandoned security-relevant deps
- EOL runtime or framework versions

## Output

### Findings (ranked, max 12)
For each: what it is (file evidence) · realistic attack scenario in one
sentence · exploitability (does it need auth? internal access?) ·
fix effort (S/M/L).

### Fix-first list
The subset that should be remediated immediately, before normal roadmap
work resumes. Be strict — this list should be short and non-negotiable.

### Accepted-risk candidates
Findings you might reasonably accept short-term (internal-only surface,
compensating controls) — stated explicitly so accepting them is a decision,
not an accident.

Calibrate honestly: if auth is solid and queries are parameterized, say so.
A short credible list beats a long padded one.

Write the full report to .codehealth/baseline/security.md. In chat, reply with
Then add `baseline/security.md` to the file list in .codehealth/README.md, so it keeps
describing what actually exists.
only the fix-first list and a one-line count of the rest.
```
