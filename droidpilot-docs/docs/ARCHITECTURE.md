# Architecture

## 1. Big picture

```mermaid
flowchart LR
    A["MCP client<br/>(agent)"] -- "stdio / local HTTP" --> S["server.py<br/>tool registry"]
    S --> V["safety<br/>validators + policy"]
    V --> U["audit<br/>logger"]
    V --> T["tools/*<br/>one module per group"]
    T --> B["adb/*<br/>runner + device commands"]
    T --> I["ui/*<br/>dump, parse, find"]
    B -- "adb" --> D["Android device / emulator"]
    I --> B
```

Rule: dependencies only point downward. `tools` may use `adb`, `ui`, `safety`, `audit`. `adb` never imports `tools`. `ui` only uses `adb.runner`.

## 2. Life of one tool call

1. Client calls a tool, for example `tap(text="Sign in")`.
2. `server.py` hands it to a wrapper that: validates arguments, resolves the device, checks the policy tier, writes an audit "start" record.
3. The tool module runs the action through `adb` and `ui` helpers.
4. The wrapper writes the audit "end" record (status, duration), shapes the result (text, JSON or image) and returns it.
5. Any exception becomes a structured error with a code and a hint. Nothing is swallowed silently.

## 3. Folder structure

```
droidpilot-mcp/
├── AGENTS.md
├── README.md  LICENSE  SECURITY.md  CONTRIBUTING.md  CHANGELOG.md
├── pyproject.toml
├── .gitignore
├── assets/
│   └── header.svg
├── docs/
│   ├── SPEC.md  ARCHITECTURE.md  TOOLS.md  SAFETY.md  AUDIT.md
│   ├── ROADMAP.md  BUILD_PROMPTS.md
│   ├── DECISIONS.md  OPEN_QUESTIONS.md  COMPETITORS.md  BENCHMARKS.md
├── src/droidpilot/
│   ├── __init__.py          version string
│   ├── __main__.py          python -m droidpilot
│   ├── cli.py               commands: serve, doctor, audit report, audit verify, version
│   ├── server.py            builds the MCP app, registers tools
│   ├── config.py            load config file and env vars into one settings object
│   ├── errors.py            error codes, DroidPilotError, hints
│   ├── adb/
│   │   ├── runner.py        run adb with timeout, return stdout/stderr/bytes
│   │   ├── locate.py        find the adb binary
│   │   ├── devices.py       list and resolve devices
│   │   ├── deviceinfo.py    getprop, wm size, battery, screen state
│   │   ├── screen.py        screencap, screenrecord
│   │   ├── inputs.py        tap, swipe, text, keys
│   │   ├── apps.py          launch, stop, list, install, uninstall, current app
│   │   └── logs.py          logcat read and crash detection
│   ├── ui/
│   │   ├── models.py        Element and Snapshot dataclasses
│   │   ├── dump.py          get uiautomator XML from device
│   │   ├── parser.py        XML to compact elements
│   │   ├── find.py          match by text, id, description, ref
│   │   └── cache.py         last snapshot per device with expiry
│   ├── safety/
│   │   ├── validators.py    package, serial, url, key, text, path checks
│   │   ├── policy.py        tiers, modes, allow and block lists
│   │   └── confirm.py       elicitation based confirmation (0.3)
│   ├── audit/
│   │   ├── logger.py        append-only JSONL with hash chain
│   │   ├── redact.py        hide typed text and secrets
│   │   └── report.py        summaries for the report command
│   └── tools/
│       ├── wrapper.py       the validate, policy, audit, run, shape pipeline
│       ├── device_tools.py  list_devices, device_info
│       ├── screen_tools.py  screenshot, ui_tree, find_elements, wait_for_element
│       ├── input_tools.py   tap, long_press, swipe, scroll, type_text, press_key
│       ├── app_tools.py     launch, stop, list, open_url, current_app, sensitive app tools
│       ├── debug_tools.py   logcat, record_screen
│       └── security_tools.py  phase 0.5 only
├── tests/
│   ├── unit/                no device needed
│   ├── fixtures/ui_dumps/   real XML samples, anonymised
│   ├── fakes.py             FakeRunner that replays canned adb output
│   └── device/              real device tests, marker "device", skipped by default
└── .github/
    ├── workflows/ci.yml     ruff + pytest on 3 systems
    ├── ISSUE_TEMPLATE/      bug_report.md, feature_request.md, device_report.md
    └── PULL_REQUEST_TEMPLATE.md
```

## 4. Key decisions

| # | Decision | Reason | Alternative rejected |
|---|---|---|---|
| D1 | Call the `adb` binary through `asyncio.create_subprocess_exec` | Zero extra dependencies, easy to fake in tests, no shell parsing on the host | `adbutils` (extra dependency), `shell=True` (injection) |
| D2 | UI tree via `uiautomator dump` over ADB | Nothing is installed on the phone. Truly non-root and footprint-free | `uiautomator2` (installs a helper app on the device). Kept as an optional backend later |
| D3 | `adb exec-out` for binary output | Avoids CRLF corruption of PNG data on some Android and Windows combinations | `adb shell screencap` |
| D4 | Official MCP Python SDK (`mcp`, FastMCP style API) | Standard, maintained, supports stdio and HTTP | Hand-written protocol |
| D5 | stdio first, local HTTP later | stdio is what clients expect and is not network exposed | HTTP only |
| D6 | Pillow for image downscale and JPEG | Big token savings for agents | Raw PNG |
| D7 | Policy, validators and audit built before the tools | Safe by construction instead of bolted on | Add later |
| D8 | One lock per device serial | ADB input calls from parallel agents would interleave | Global lock, or no lock |
| D9 | Hash-chained JSONL audit log | Tamper-evident with plain files, no database | SQLite, plain log |

Dependencies allowed in 0.1: `mcp`, `Pillow`, `tomli` (only for Python 3.10), `platformdirs`. Dev: `pytest`, `pytest-asyncio`, `ruff`.

## 5. Error model

Every failure is a `DroidPilotError(code, message, hint)`. Codes:

| Code | Meaning | Hint shown to the agent |
|---|---|---|
| `ADB_NOT_FOUND` | adb binary missing | Install platform-tools or set `adb.path` |
| `NO_DEVICE` | nothing connected | Connect a device or start an emulator |
| `MULTIPLE_DEVICES` | serial required | Pass `serial`. List: ... |
| `DEVICE_UNAUTHORIZED` | RSA prompt not accepted | Unlock the phone and accept the USB debugging prompt |
| `DEVICE_OFFLINE` | adb sees it but cannot talk | Reconnect the cable, run `adb kill-server` |
| `INVALID_ARGUMENT` | validator rejected input | Says which field and why |
| `POLICY_DENIED` | tier or block list stopped it | Says which policy and how to change it |
| `CONFIRMATION_REFUSED` | human said no | Do not retry without asking the user |
| `ELEMENT_NOT_FOUND` | no UI match | Includes the nearest matches |
| `STALE_REF` | ref older than TTL or screen changed | Call `ui_tree` again |
| `TIMEOUT` | adb call too slow | Device busy or asleep |
| `SCREEN_PROTECTED` | screenshot is all black | App uses FLAG_SECURE, not capturable without root |
| `COMMAND_FAILED` | adb returned an error | Includes trimmed stderr |

## 6. Concurrency and performance

- Each device has an `asyncio.Lock`. Read tools may run in parallel, input tools serialise.
- `adb` calls have a default timeout of 15 s, screenrecord and install have their own.
- `uiautomator dump` is the slowest call. Cache the snapshot for refs (TTL 60 s) and never dump twice for one tool call.
- Large outputs are capped: UI tree 200 elements by default, logcat 200 lines by default, with a `truncated` flag.

## 7. Configuration

Search order: environment variables `DROIDPILOT_*`, then `~/.droidpilot/config.toml` (or the platform equivalent from `platformdirs`), then defaults.

```toml
[server]
transport = "stdio"

[adb]
path = ""
timeout_seconds = 15

[policy]
mode = "standard"
blocked_packages = []
allowed_packages = []
max_text_length = 2000

[audit]
enabled = true
directory = ""
redact_typed_text = true

[output]
screenshot_max_side = 1080
screenshot_quality = 70
ui_tree_max_elements = 200
```

## 8. Cross-platform notes

- Locate adb: config path, `ADB` env var, `ANDROID_HOME/platform-tools`, `PATH`. On Windows look for `adb.exe`.
- Never build device paths with `os.path`. Device paths are always POSIX.
- Local file paths use `pathlib`. Recorded videos and pulled files go to a configured output folder, never to an arbitrary path from the agent.
- Do not read from `/dev/tty` or use curses. stdio is reserved for the MCP protocol.
- Logging goes to stderr only. Never print to stdout in stdio mode.

## 9. Testing strategy

- `FakeRunner` replays recorded adb outputs, so 90% of the code is tested with no device.
- XML fixtures for the parser cover: normal screen, empty screen, keyboard open, WebView, RTL text, nested scroll views.
- Validator tests use a hostile input list (quotes, semicolons, backticks, newlines, very long strings, unicode).
- Golden tests for UI tree output shape.
- `tests/device` runs against a real phone or emulator by hand and in an optional CI job with an emulator.
- Coverage target: 85% on `safety`, `audit`, `ui`, 70% overall.

## 10. Packaging and release

- `pyproject.toml` with `hatchling`, src layout, entry points `droidpilot-mcp` and `droidpilot`.
- Run with `uvx droidpilot-mcp` or `pipx install droidpilot-mcp`.
- Releases: git tag `vX.Y.Z`, changelog entry, build, publish to PyPI with trusted publishing, GitHub Release with notes.
- `droidpilot doctor` prints: adb found and version, devices and their state, config in use, audit directory writable.
