# Roadmap

## Phases and exit criteria

| Version | Theme | Contents | Exit criteria |
|---|---|---|---|
| **0.0.1** | Name reservation | Empty package published to PyPI, repo scaffold, CI | `pip install droidpilot-mcp` works, CI green |
| **0.1.0** | See and act | Foundations, validators, policy (read_only and standard), audit log writing, `list_devices`, `device_info`, `screenshot`, `ui_tree`, `find_elements`, `wait_for_element`, `tap`, `long_press`, `swipe`, `scroll`, `type_text`, `press_key`, `doctor` | All 0.1 acceptance tests pass, tested on 3 real devices and 1 emulator, demo GIF, readiness checklist in `docs/AUDIT.md` B5 done |
| **0.2.0** | Apps and debugging | `current_app`, `list_apps`, `launch_app`, `stop_app`, `open_url`, `logcat`, `clear_logcat`, `find_crashes`, `record_screen`, unicode input decision | An agent can launch an app, reproduce a crash and return the stack trace |
| **0.3.0** | Trust | Confirmation through elicitation, sensitive app tools, HTTP transport with token, rate limit and kill switch, `audit report`, `audit verify`, `audit tail` | Sensitive tools cannot run without a human decision. Audit chain verifies and detects an edited file |
| **0.4.0** | Connectivity and polish | Wi-Fi pairing helpers, multi-device canvas of results (`screenshot` of several devices), device compatibility matrix | Wi-Fi flow documented and tested on Android 11+ |
| **0.5.0** | Security toolkit | Manifest summary, exported components, debuggable and backup flags, storage inspection for debuggable apps, proxy setup tools | Findings reproduced on a deliberately vulnerable sample app that we own |
| **1.0.0** | Stable | Frozen tool names and result shapes, full docs site, signed releases, migration notes | No breaking change in 60 days, 85% coverage on safety, audit and ui |

Dates are not promised. Work moves phase by phase. Scope never moves to a later phase silently: change this file in the same commit.

## Working cadence

- Commit every working session. Small commits, clear messages.
- Tag a release when a phase meets its exit criteria. Write the changelog entry first.
- Keep `main` always green. Work in short branches and merge through pull requests, even when working alone, so history reads well.
- Every bug found on a real device becomes a fixture and a test.

## Visibility plan (open source growth)

1. Before 0.1: finish README, header, topics, social preview image, issue templates, 5 to 8 `good first issue` items, pinned repo on the profile.
2. 0.1 launch: demo GIF (an agent finishing a short flow on a real phone), PyPI release, `uvx droidpilot-mcp` one-liner on top of README.
3. Announce on the Telegram channel `@anhafdev`, on the `anhaf.dev` blog (post: why a non-root Android MCP, and what was hard), on developer communities that allow project posts.
4. Submit to public MCP server directories and the community "awesome MCP" lists once the README quick start is verified by a stranger.
5. Each release: short changelog post plus a new demo clip. Reply to issues within 48 hours.
6. Ask early users for device reports (model, Android version, result) and credit them in `docs/COMPATIBILITY.md`.

## Backlog ideas (not scheduled)

- Optional UIAutomator2 backend for faster UI queries.
- Input method helper for unicode text.
- Record and replay of agent sessions from the audit log.
- WebView inspection through the Chrome DevTools protocol on debuggable apps.
- Small local viewer window that mirrors the screen and shows the agent's last action.
- Approval over a private Telegram bot.
- iOS backend (only if there is community demand).
