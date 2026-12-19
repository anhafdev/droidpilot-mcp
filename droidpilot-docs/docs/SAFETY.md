# Safety model

An MCP server that can operate a phone must assume the agent calling it can be wrong, confused or manipulated. This document defines what DroidPilot protects, from what, and how.

## 1. Assets and trust

| Party | Trust |
|---|---|
| The user and the host computer | Trusted |
| The Android device | Owned by the user, holds private data |
| The agent and everything it sends | **Untrusted input** |
| Text shown on the phone screen, notifications, logcat lines | **Untrusted data**. It can contain instructions aimed at the agent |

## 2. Threats and controls

| # | Threat | Control |
|---|---|---|
| T1 | Prompt injection through screen content (a web page or message tells the agent to do something harmful) | Results label device text as data. Sensitive tools need confirmation. Optional package allow list and block list. Audit log shows what happened |
| T2 | Command injection through tool arguments | Strict validators, no host shell, device-side quoting, allow-list regexes (section 3) |
| T3 | Destructive actions (uninstall, wipe data, install unknown APK) | Tier S, disabled by default in `standard` mode, confirmation required |
| T4 | Sensitive data exposure through screenshots and logs | Everything stays local. No telemetry. Screenshots are not written to disk unless the user starts a recording. Typed text is redacted in the audit log |
| T5 | Network exposure in HTTP mode | Binds to `127.0.0.1` only. Bearer token required. Token generated at first run, stored with user-only file permissions. Refuses `0.0.0.0` unless `--i-understand-the-risk` |
| T6 | Audit log tampering or leakage | Hash chain, user-only permissions, redaction, size-limited rotation |
| T7 | Supply chain (malicious dependency or release) | Few dependencies, pinned lower bounds, lock file, PyPI trusted publishing, signed tags, Dependabot, secret scanning and push protection on |
| T8 | Misuse as stalkerware | No stealth, no remote pairing without the device owner, no message or contact tools, USB debugging authorisation is required, README and SECURITY.md state permitted use |
| T9 | Runaway agent loops | `max_actions_per_minute` rate limit, per-session action cap, kill switch (`droidpilot stop` creates a stop file that makes all tools return `POLICY_DENIED`) |
| T10 | Path traversal through file tools | Local paths resolved and checked to stay inside the configured sandbox folder. Device paths limited to `/sdcard/Download/droidpilot/` |

## 3. Validators (`safety/validators.py`)

All validators raise `INVALID_ARGUMENT`. They never "fix" input silently.

| Value | Rule |
|---|---|
| `serial` | `^[A-Za-z0-9._:\-]{1,64}$` (allows `192.168.1.5:5555` and `emulator-5554`) |
| `package` | `^[a-zA-Z][a-zA-Z0-9_]*(\.[a-zA-Z0-9_]+)+$`, max 255 |
| `activity` | package rule plus optional leading `.` and `$` for inner classes |
| `permission` | `^[a-zA-Z][a-zA-Z0-9_.]*$`, must start with `android.permission.` unless the app declares it (checked in 0.3) |
| `url` | scheme matches `^[a-z][a-z0-9+.\-]*$`. Schemes `file`, `content`, `javascript` and `intent` are rejected. Max 2048 chars. No whitespace or control characters |
| `key` | must be a name in the key table. No raw numeric key codes from agents |
| `text` | length at most `max_text_length`. No control characters except space. Shell metacharacters are escaped by `inputs.escape_text`, and anything that cannot be escaped is rejected |
| `coordinates` | integers inside the current screen size. Normalised values in `[0, 1]` |
| `duration_ms` | between 1 and 10,000 |
| `lines` (logcat) | between 1 and 2,000 |
| `local path` | resolved with `Path.resolve()`, must be inside the sandbox, no symlink escape |

Device-side quoting: the Android shell re-parses the command line. Build the remote command with `shlex.quote` on every dynamic part and still validate first. Never format user input directly into a command string.

Test list for validators: `'; rm -rf /sdcard #`, `$(id)`, backticks, newline, carriage return, null byte, 10,000 characters, unicode confusables, path `..\..\`, URL with spaces, package with a dash.

## 4. Permission tiers

| Tier | Meaning | Examples |
|---|---|---|
| R | Reads state. Cannot change the device | `list_devices`, `screenshot`, `ui_tree`, `logcat` |
| I | Changes UI state in reversible ways | `tap`, `swipe`, `type_text`, `launch_app`, `open_url` |
| S | Can destroy data, install code or change system settings | `install_app`, `uninstall_app`, `clear_app_data`, `grant_permission`, `push_file`, `pull_file`, `set_device_proxy`, `press_key power` |

## 5. Policy modes

| Mode | R | I | S |
|---|---|---|---|
| `read_only` | allowed | denied | denied |
| `standard` (default) | allowed | allowed | denied unless confirmed by a human (0.3). Before 0.3 always denied |
| `full` | allowed | allowed | allowed after confirmation. `auto_approve_sensitive = true` skips confirmation and is documented as dangerous |

Extra rules, evaluated before the tier:
- `blocked_packages`: any tool targeting or operating inside these packages is denied. The foreground package is checked before every input tool. Document an example list (banking, payment and password-manager apps) in the config sample, but ship it empty because package names vary.
- `allowed_packages`: if non-empty, input tools only work while the foreground app is in the list.
- `max_actions_per_minute`: default 60.

## 6. Confirmation design (0.3)

An agent must never be able to approve its own sensitive action. A "confirm" tool the agent can call itself is therefore not acceptable.

Order of mechanisms:
1. **MCP elicitation.** If the client supports it, DroidPilot asks the human through the client UI. The answer comes from the client, not from the model.
2. **Out-of-band approval** (optional, later). A local approval channel, for example a small prompt window or a private Telegram bot approval, configured by the user.
3. **No mechanism available.** The sensitive tool is denied with `POLICY_DENIED` and a hint on how to enable one.

Confirmation text must show: the tool, the exact target (package, file), and the device.

## 7. Safe output handling

- Wrap device-originated text in a field named `untrusted_screen_text` and keep tool descriptions free of instructions that treat it as commands.
- Strip ANSI and control characters from logcat and UI text.
- Never include the audit directory path, config path or tokens in tool results.

## 8. Secure development checklist

- [ ] No `shell=True`, no `eval`, no `exec`, no `pickle`.
- [ ] No bare `except`. Errors are mapped to `DroidPilotError`.
- [ ] Logging goes to stderr and never contains typed text.
- [ ] Tests exist for every validator and every policy decision.
- [ ] `ruff` security rules (`S`) enabled in `pyproject.toml`.
- [ ] Dependency audit (`pip-audit`) in CI.
- [ ] `SECURITY.md` has a private reporting address (`founder@anhaf.dev`) and a response target (acknowledge within 72 hours).

## 9. What DroidPilot cannot protect

Be honest in the README: an agent that is allowed to tap can still tap the wrong thing inside an allowed app. Use `read_only` mode, allow lists and a test device with no real accounts for untrusted tasks.
