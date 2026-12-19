# Audit

This document has two parts.

- **Part A**: the audit log and audit report that DroidPilot ships as a product feature.
- **Part B**: the project audit. A pre-build review of assumptions, risks and readiness. Update it at every release.

---

# Part A. Audit log and audit report (product feature)

## A1. Purpose

Answer three questions after any agent session: what did it do, was anything risky attempted, can I trust this record.

## A2. Where and how

- Folder: `<user data dir>/droidpilot/audit/`, created with user-only permissions.
- One file per day: `audit-YYYY-MM-DD.jsonl`. Append only. One JSON object per line.
- Rotation: new file each day, optional `max_total_mb` cleanup of the oldest files.
- Enabled by default. Disabling it prints a warning at startup.

## A3. Record format

Two records per tool call: `start` and `end`. Both carry the same `call_id`.

```json
{
  "v": 1,
  "ts": "2026-12-19T13:05:11.482Z",
  "seq": 1042,
  "session_id": "b6c1...",
  "call_id": "c93e...",
  "event": "end",
  "tool": "tap",
  "tier": "I",
  "device": "R58M123ABC",
  "args": { "text": "Sign in", "index": 0 },
  "status": "ok",
  "error_code": null,
  "duration_ms": 214,
  "foreground_package": "com.example.app",
  "policy": { "mode": "standard", "decision": "allow" },
  "prev_hash": "9f2c...",
  "hash": "a41d..."
}
```

Fields:
- `seq` increases by one per record in the session file.
- `args` is stored after redaction (A4).
- `decision` is `allow`, `deny` or `confirmed` with who confirmed (`elicitation`).
- `hash` is SHA-256 over the canonical JSON of the record without `hash`, plus `prev_hash`.
- The first record of a file uses the last hash of the previous file, or 64 zeros.

## A4. Redaction

| Data | Stored |
|---|---|
| `type_text.text` | length and a short SHA-256 prefix only. Full text only if the user sets `redact_typed_text = false` |
| Screenshot bytes | never stored |
| UI tree and logcat results | never stored, only counts (`elements: 41`, `lines: 200`) |
| Password field values | never seen by DroidPilot |
| URLs | stored without query string |
| File paths | stored |
| Anything matching token patterns (`Bearer ...`, long hex or base64 strings) in args | replaced with `[redacted]` |

## A5. Tamper evidence

`droidpilot audit verify` walks the files in order, recomputes every hash and reports the first broken link, a missing file or a sequence gap. It states clearly that the chain proves consistency, not authorship: someone who can edit the whole folder can rebuild it. For stronger guarantees the user can copy the last hash somewhere else.

## A6. Commands

| Command | Output |
|---|---|
| `droidpilot audit report --since 7d --format md` | Report for the period (A7). Formats: `md`, `json`, `csv` |
| `droidpilot audit verify` | Chain verification result, exit code 0 or 1 |
| `droidpilot audit tail -n 50` | Last records, human readable |
| `droidpilot audit export --session <id>` | One session as JSON lines |

## A7. Audit report contents

1. Period, number of sessions, devices used, first and last activity.
2. Calls per tool and per tier, success and failure rates, slowest calls.
3. **Risk section**: every tier S attempt (allowed, denied, confirmed), every policy denial, every blocked-package hit, rate-limit hits.
4. Apps touched: list of foreground packages.
5. Errors grouped by code.
6. Integrity: chain verified yes or no, files covered.
7. Recommendations, generated from rules (for example "12 denied uninstall attempts: review the agent's instructions").

---

# Part B. Project audit (pre-build report)

Date: 19 Dec 2026. Scope: concept, plan and documentation. Nothing is built yet.

## B1. Evidence status

| Claim | Status | Source |
|---|---|---|
| Device MCP is a Mac app, closed source, free mirror and paid Pro, 28 MCP tools, supports iPhone, iPad, Android phones and emulators | Verified (13 Dec 2026) | devicemcp.ai |
| Device MCP positions itself as running on the Mac with a localhost MCP server behind a token | Verified | devicemcp.ai |
| Open-source Android MCP servers already exist | Believed true, not checked | Phase 0 task: list top 5 by stars in `docs/COMPETITORS.md` |
| `adb exec-out uiautomator dump /dev/tty` and `exec-out screencap -p` work on modern Android without root | Established practice, must be re-tested on at least 3 devices | Phase 4 device tests |
| MCP elicitation is available in the client the user runs | Unknown | Test in the target client before building 0.3 |
| DeepSeek via opencode can follow the phased prompts | Unknown | Review each phase's diff by hand |

## B2. Key assumptions

1. Users accept installing `adb`. (Mitigation: `doctor` explains it.)
2. `uiautomator dump` is fast enough (under about 2.5 s). If not, add the optional UIAutomator2 backend.
3. Agents do better with a compact UI tree than with screenshots alone.
4. A safety layer is a selling point and not just friction. Default mode must stay easy to start with.

## B3. Risk register

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R1 | Crowded space, project looks like a clone | High | High | Lead with differentiators: Windows and Linux, safety and audit, security toolkit, token-efficient output. Publish honest comparison |
| R2 | UI dump slow or flaky on some devices (animations, WebViews, FLAG_SECURE) | High | Medium | Retries, timeouts, device report issue template, optional second backend |
| R3 | Text input limits (`input text` and unicode) frustrate users | High | Medium | Document in README, 0.2 fallback decision, clear error |
| R4 | OEM quirks (Xiaomi, Samsung) block `input` or USB debugging security settings | Medium | Medium | `doctor` checks, community device matrix in docs |
| R5 | Prompt injection through screen content leads to damage | Medium | High | Tiers, confirmation, block lists, labelling, audit |
| R6 | Weaker coding model produces subtle bugs or oversized files | High | Medium | Small phases, tests first, strict AGENTS.md, manual diff review, CI limits |
| R7 | Security tools misused or marketed as hacking tools | Low | High | Own-app scope, disabled by default, wording in docs, no exploit features |
| R8 | Maintainer time (solo) | Medium | High | Narrow 0.1 scope, weekly cadence, automate CI and releases |
| R9 | MCP SDK API changes | Medium | Low | Wrap SDK use in `server.py` only, pin a minimum version |
| R10 | Name clash on PyPI or npm | Low | Medium | Check `droidpilot-mcp` on PyPI before first release, reserve the name early with 0.0.1 |

## B4. Documentation audit

Issues found in the current public README that must be fixed in Phase 0:
- Roadmap lists safety layer at 0.3. Decision D7 moves validators, policy and the audit log into 0.1. Update the roadmap table and the feature checklist.
- Mentions "confirmation for sensitive actions". Clarify it needs a client with elicitation support, otherwise sensitive tools stay denied.
- Add the audit report and verify commands to Features once built.
- Add a "Responsible use" paragraph.

## B5. Readiness checklist before tagging 0.1.0

- [ ] All FR for 0.1 pass acceptance tests
- [ ] Validators and policy have the hostile-input test list
- [ ] CI green on Windows, Linux, macOS
- [ ] Tested on at least 3 real devices and 1 emulator, results in `docs/BENCHMARKS.md`
- [ ] Demo GIF recorded (agent completes a short flow on a phone)
- [ ] README quick start verified by someone who has never seen the project
- [ ] `SECURITY.md`, `CONTRIBUTING.md`, issue templates present
- [ ] PyPI name reserved, trusted publishing configured
- [ ] No secrets, serials or personal data in git history

## B6. Decision log pointer

Each real decision goes into `docs/DECISIONS.md` as: date, decision, reason, alternatives, status. Start with D1 to D9 from `docs/ARCHITECTURE.md`.
