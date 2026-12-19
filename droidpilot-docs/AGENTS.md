# AGENTS.md

Instructions for any coding agent working in this repository. Read this file fully before every task.

## Project

DroidPilot (`droidpilot-mcp`) is an open-source, non-root MCP server that lets AI agents see and control real Android phones and emulators over ADB. Python 3.10+, runs on Windows, Linux and macOS.

## Read order

1. `docs/SPEC.md` (what and why)
2. `docs/ARCHITECTURE.md` (how it is built, folder layout)
3. `docs/TOOLS.md` (every MCP tool, exact contract)
4. `docs/SAFETY.md` (threat model, validators, policy)
5. `docs/AUDIT.md` (audit log format, audit report, project audit)
6. `docs/ROADMAP.md` (phases and exit criteria)
7. `docs/BUILD_PROMPTS.md` (the task list: do one phase at a time, in order)

If a document and your idea disagree, the document wins. If a document is unclear, write the question into `docs/OPEN_QUESTIONS.md`, pick the safest option and continue.

## Code rules (strict)

- No comments and no docstrings anywhere. Code must explain itself through names.
- Maximum 200 lines per file. Split into more modules instead of exceeding it.
- Plain, human names for functions and variables (`find_connected_devices`, not `fcd`).
- Always write complete files. Never leave placeholders, `TODO`, `pass` stubs or "rest unchanged".
- Type hints on every function signature. Async for anything that touches ADB.
- Never use `shell=True`. Run ADB with an argument list through `asyncio.create_subprocess_exec`.
- Every value that comes from a tool call is untrusted. Validate it with `safety/validators.py` before it reaches ADB.
- Dependencies: keep them minimal. Do not add a package without writing the reason in `docs/DECISIONS.md`.

## Git rules

- Author and committer: `F. ANHAF DEV <founder@anhaf.dev>` only.
- No `Co-Authored-By` lines, no tool or AI attribution anywhere: not in commits, code, docs, tests or file names.
- Small commits, one logical change each, conventional style: `feat:`, `fix:`, `test:`, `docs:`, `chore:`.
- Never rewrite published history. Never commit secrets, device serials, screenshots of real devices or audit logs.

## Working method

- One task at a time from `docs/BUILD_PROMPTS.md`. Finish it, run the checks, commit, stop.
- Write the tests first or together with the code. Use the fake ADB runner for unit tests. Real-device tests carry the `device` marker and never run by default.
- Before finishing a task run: `ruff check .`, `ruff format --check .`, `pytest -q`. All must pass.
- Do not refactor or rename anything outside the current task. Respect each task's do-not-touch list.
- If a task needs a decision not covered by the docs, add an entry to `docs/DECISIONS.md` and keep going.

## Definition of done for a task

1. Every acceptance criterion in the task is met.
2. Checks pass.
3. No file over 200 lines, no comments, no docstrings.
4. README feature checkboxes updated only for features that really work.
5. Changes committed.
