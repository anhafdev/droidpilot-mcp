# Build prompts

How to use: open the repo in the coding agent. For each phase, paste the prompt block as the task. Do phases in order. Review the diff, run the checks, commit, then move on. Do not paste two phases at once.

Every prompt starts with the same preamble, so it is written once here and repeated at the top of each block as "Preamble".

**Preamble.** Read `AGENTS.md` and the documents it lists. Follow the code rules exactly: no comments, no docstrings, files under 200 lines, plain names, complete files, no shell=True. After the work run `ruff check .`, `ruff format --check .` and `pytest -q`. Commit with author `F. ANHAF DEV <founder@anhaf.dev>`, no co-author lines.

---

## Phase 0. Scaffold

**Preamble.** (as above)

**Build**
1. `pyproject.toml`: build backend hatchling, project `droidpilot-mcp`, version `0.0.1`, Python `>=3.10`, license Apache-2.0, authors "F. ANHAF DEV", URLs to the repo and `https://anhaf.dev`, dependencies `mcp`, `Pillow`, `platformdirs`, `tomli; python_version < "3.11"`. Dev extras: `pytest`, `pytest-asyncio`, `ruff`. Entry points `droidpilot-mcp = droidpilot.cli:serve_command` and `droidpilot = droidpilot.cli:main`. Configure ruff (line length 100, rules `E,F,I,B,UP,S,ASYNC`), pytest (`asyncio_mode = "auto"`, marker `device`, default `-m "not device"`).
2. Create every folder and module from the tree in `docs/ARCHITECTURE.md` section 3 as real files with minimal valid content (empty modules are fine only where the task says so). `__init__.py` holds `__version__`.
3. `cli.py`: `droidpilot version` prints the version. `python -m droidpilot` works.
4. `.github/workflows/ci.yml`: matrix ubuntu, windows, macos; Python 3.10 and 3.12; install dev extras; run ruff and pytest.
5. `.github/ISSUE_TEMPLATE/bug_report.md`, `feature_request.md`, `device_report.md` (model, Android version, connection type, result of `droidpilot doctor`), `PULL_REQUEST_TEMPLATE.md`.
6. `CONTRIBUTING.md`, `SECURITY.md` (private contact `founder@anhaf.dev`, 72 hour acknowledgement, responsible use paragraph), `CHANGELOG.md` with an "Unreleased" section.
7. `docs/DECISIONS.md` with D1 to D9 copied from the architecture file. Empty `docs/OPEN_QUESTIONS.md`, `docs/BENCHMARKS.md`, `docs/COMPETITORS.md`.
8. Research task: using public sources only, list the 5 most-starred open-source Android MCP servers. For each record repo link, stars, language, platforms, tool count, safety features, last commit date, and one strength and one gap. Mark anything you could not confirm as "unverified". Write it to `docs/COMPETITORS.md`.

**Acceptance**
- `pip install -e ".[dev]"` works, `droidpilot version` and `python -m droidpilot version` print `0.0.1`.
- `pytest -q` passes with at least one trivial test. `ruff check .` clean.
- No file over 200 lines.

**Do not touch** `README.md`, `LICENSE`, `assets/header.svg`, anything under `docs/` except the files named above.

**Commit** `chore: project scaffold, CI and community files`

---

## Phase 1. Foundations (errors, config, ADB runner, devices, validators)

**Preamble.** Also read `docs/ARCHITECTURE.md` sections 4 to 8 and `docs/SAFETY.md` section 3.

**Build**
1. `errors.py`: `ErrorCode` enum and `DroidPilotError(code, message, hint)` with the codes from the architecture table.
2. `config.py`: frozen dataclass `Settings` with the fields from the architecture config sample. Loader merges defaults, TOML file (platformdirs config dir), then `DROIDPILOT_*` environment variables. Invalid values raise `INVALID_ARGUMENT`.
3. `adb/locate.py`: find adb from settings path, `ADB` env var, `ANDROID_HOME` and `ANDROID_SDK_ROOT` platform-tools, then `PATH` (use `shutil.which`). Raise `ADB_NOT_FOUND` with the hint.
4. `adb/runner.py`: `AdbResult(stdout: bytes, stderr: str, return_code: int)` with `.text`. A `Runner` protocol with `async run(serial, args, timeout, binary=False)`. `AdbRunner` implements it with `asyncio.create_subprocess_exec`, kills the process on timeout and raises `TIMEOUT`. Maps stderr patterns to `DEVICE_UNAUTHORIZED`, `DEVICE_OFFLINE`, `NO_DEVICE`, otherwise `COMMAND_FAILED` with trimmed stderr.
5. `adb/devices.py`: parse `adb devices -l` (lines look like `R58M123ABC  device usb:1-1 product:x model:SM_A556B device:a56 transport_id:3`), return `Device(serial, state, model, transport)`. Transport is `emulator` when the serial starts with `emulator-`, `wifi` when it contains `:`, else `usb`. `resolve_device(runner, serial)` applies FR-2 and raises `NO_DEVICE` or `MULTIPLE_DEVICES` (hint lists the serials).
6. `adb/deviceinfo.py`: functions for `getprop` values, `wm size` (handle `Override size` lines), `wm density`, battery level, awake state. Parsing functions are pure and tested with canned text.
7. `safety/validators.py`: one function per rule in `docs/SAFETY.md` section 3. Each returns the validated value or raises `INVALID_ARGUMENT` naming the field.
8. `tests/fakes.py`: `FakeRunner` that maps an argument list to a canned `AdbResult` and records calls.
9. Tests: devices parsing (usb, wifi, emulator, unauthorized, offline, empty), resolve rules, every validator with the hostile list from the safety doc, config precedence, runner timeout using a tiny helper command.

**Acceptance**
- Coverage on `safety/validators.py` at least 95%.
- Nothing in this phase imports from `tools/` or `server.py`.
- Every validator has at least one accepting and three rejecting tests.

**Do not touch** anything outside `src/droidpilot/{errors,config}.py`, `adb/`, `safety/validators.py`, `tests/`.

**Commit** `feat: core errors, config, adb runner, device resolution and validators`

---

## Phase 2. Policy and audit (before any tool exists)

**Preamble.** Also read `docs/SAFETY.md` sections 4 to 7 and `docs/AUDIT.md` Part A.

**Build**
1. `safety/policy.py`: `Tier` enum (R, I, S), `PolicyMode`, `PolicyDecision(allowed, reason, needs_confirmation)`. `evaluate(tool_name, tier, foreground_package, settings)` implements the mode table, `blocked_packages`, `allowed_packages`, rate limit (sliding window per session) and the kill switch (stop file in the data directory). Before 0.3, tier S in `standard` is always denied.
2. `audit/redact.py`: redaction rules from A4 as pure functions.
3. `audit/logger.py`: append-only JSONL writer, daily files, user-only permissions where the OS supports it, records `start` and `end` with `seq`, `prev_hash`, `hash` (SHA-256 of canonical JSON). Writes must not block the event loop for long and must never raise into a tool call: on failure log to stderr and continue only if `audit.fail_open` is true (default false, which denies the call).
4. `tools/wrapper.py`: a decorator `guarded_tool(name, tier)` implementing the pipeline in the architecture document: validate, resolve device, fetch foreground package for tier I and S, policy, audit start, run, audit end, error mapping.
5. Tests: every row of the mode table, block list, allow list, rate limit, kill switch, hash chain continuity across days, redaction of typed text, failing audit write denies the call.

**Acceptance**
- A fake tool wrapped with `guarded_tool` produces exactly two audit lines per call, with a valid chain.
- Editing one byte of an old record breaks `verify` logic (a helper function in `audit/logger.py` is enough, the CLI comes in 0.3).

**Do not touch** `adb/`, `safety/validators.py`, `config.py` except to add the fields this phase needs (list them in the commit body).

**Commit** `feat: policy engine, audit log with hash chain and guarded tool wrapper`

---

## Phase 3. Server and read tools

**Preamble.** Also read `docs/TOOLS.md` fully.

**Build**
1. `ui/models.py`: `Element`, `Snapshot` dataclasses matching the element shape.
2. `ui/dump.py`: get the XML with `exec-out uiautomator dump /dev/tty`. Remove the trailing status line (the device prints a message that begins with `UI hierchary dumped to` — note the device's own spelling). Retry once on empty output.
3. `ui/parser.py`: parse with `xml.etree.ElementTree`. Before parsing, reject payloads over 5 MB or containing `<!DOCTYPE` or `<!ENTITY`. Convert bounds `[x1,y1][x2,y2]`. Apply the keep, drop, offscreen and reading-order rules from `docs/TOOLS.md`. Assign refs.
4. `ui/find.py` and `ui/cache.py`: matching rules from TOOLS.md, snapshot cache with 60 second expiry per device.
5. `adb/screen.py`: `capture_screen` through `exec-out screencap -p`, validate the PNG header, detect an all-black frame and raise `SCREEN_PROTECTED`. Resize and encode with Pillow.
6. `tools/device_tools.py`, `tools/screen_tools.py`: `list_devices`, `device_info`, `screenshot`, `ui_tree`, `find_elements`, `wait_for_element`, each wrapped with `guarded_tool`.
7. `server.py`: build the MCP app with the official SDK, register the tools, stderr logging only. `cli.py`: `droidpilot serve` (stdio) and `droidpilot doctor`.
8. XML fixtures in `tests/fixtures/ui_dumps/` (normal, empty, keyboard open, WebView, RTL, large). Parser golden tests. Tool tests with `FakeRunner`.

**Acceptance**
- With a real device: connect the server to the agent client, ask it to take a screenshot and describe the UI tree. Record the result in `docs/BENCHMARKS.md` (time, token size, device model).
- Parser handles every fixture without exceptions. A malicious XML with an entity declaration is rejected.
- No tool writes to stdout.

**Do not touch** `safety/`, `audit/` internals, validators (only call them).

**Commit** `feat: mcp server with device, screenshot and ui tree tools`

---

## Phase 4. Input tools and release 0.1.0

**Preamble.** Also read the "Typing safely" and "Matching rules" parts of `docs/TOOLS.md`.

**Build**
1. `adb/inputs.py`: `tap`, `swipe`, `long_press` (a zero-distance swipe), `press_key`, `type_text` with `escape_text` implementing the typing rules. Reject what cannot be escaped. Chunk long text.
2. `tools/input_tools.py`: `tap`, `long_press`, `swipe`, `scroll`, `type_text`, `press_key`. `tap` and `long_press` resolve targets through `ui/find.py`, support normalised coordinates, report match counts.
3. Per-device lock around all input calls.
4. Tests: escaping table, every key name, scroll geometry for portrait and landscape, target resolution including ambiguity and not found with similar suggestions, stale ref.
5. `tests/device/`: a short real-device script covering the full 0.1 flow (open Settings, scroll, tap an item, press back). Marked `device`.
6. Update the README features list (tick only what works), roadmap table (safety moved into 0.1), add Installation and Quick start sections, add the Responsible use paragraph.
7. Version `0.1.0`, changelog entry, build and publish steps documented in `CONTRIBUTING.md`.

**Acceptance**
- Run the device script on 3 phones and 1 emulator. Fill the table in `docs/BENCHMARKS.md`.
- All readiness items in `docs/AUDIT.md` B5 are ticked or have an open issue.
- `droidpilot doctor` gives actionable output in each failure case: no adb, no device, unauthorized, offline.

**Do not touch** audit format, validator rules, tool names.

**Commit** `feat: input tools, docs and 0.1.0 release prep`

---

## Phase 5 (0.2). Apps and debugging

Build the 0.2 tools from `docs/TOOLS.md`: `current_app`, `list_apps`, `launch_app`, `stop_app`, `open_url`, `logcat`, `clear_logcat`, `find_crashes`, `record_screen`. Add `adb/apps.py`, `adb/logs.py`, `tools/app_tools.py`, `tools/debug_tools.py`. Write the unicode text input decision into `docs/DECISIONS.md` with measurements. Same checks, same rules, new fixtures for logcat crashes and ANRs. Expand this prompt into the full template (Build, Acceptance, Do not touch, Commit) before starting.

## Phase 6 (0.3). Trust

`safety/confirm.py` with elicitation, sensitive app tools, HTTP transport bound to localhost with token, rate-limit and kill-switch commands, `audit report`, `audit verify`, `audit tail`, `audit export`. First confirm which client the user runs supports elicitation and record the answer in `docs/DECISIONS.md`.

## Phase 7 (0.4). Connectivity

`pair_wifi`, `connect_wifi`, multi-device screenshot composite, compatibility matrix in `docs/COMPATIBILITY.md`.

## Phase 8 (0.5). Security toolkit

The tools in `docs/TOOLS.md` Phase 0.5 section behind `[security] enabled`. Build a small deliberately vulnerable sample app (own code, in a separate repository) to test against. Never test against apps you do not own.

---

## Rules of thumb when the model gets stuck

- Make the task smaller. Ask for one module and its tests only.
- Paste the exact failing test output instead of describing it.
- If the model invents an API, ask it to read the installed package source or documentation first.
- If a file grows past 200 lines, split it before adding anything.
- Never accept a change that adds comments, a new dependency without a decision entry, or touches a do-not-touch area.
