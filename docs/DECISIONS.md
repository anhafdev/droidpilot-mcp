# Decision log

One entry per real decision. Date, decision, reason, alternatives, status. Start with D1 to D9 from `docs/ARCHITECTURE.md` section 4.

---

## D1. Call the `adb` binary through `asyncio.create_subprocess_exec`

- Date: 19 Dec 2026
- Status: accepted
- Decision: DroidPilot spawns the `adb` executable directly with an argument list and never goes through a host shell.
- Reason: Zero extra dependencies, the call is easy to fake in tests, and there is no shell parsing on the host that an agent could exploit.
- Alternatives rejected: `adbutils` adds a dependency and hides the exact command line; `shell=True` invites command injection.

## D2. UI tree through `uiautomator dump` over ADB

- Date: 19 Dec 2026
- Status: accepted
- Decision: The UI tree comes from the device's own `uiautomator dump`, parsed on the host.
- Reason: Nothing is installed on the phone. It stays non-root and leaves no footprint.
- Alternatives rejected: `uiautomator2` installs a helper app on the device. It stays a candidate as an optional backend if dumps turn out too slow.

## D3. `adb exec-out` for binary output

- Date: 19 Dec 2026
- Status: accepted
- Decision: Screenshots and other binary payloads are read with `adb exec-out`.
- Reason: `exec-out` skips the device-side pty, so PNG data is not damaged by line ending translation on some Android and Windows combinations.
- Alternatives rejected: `adb shell screencap` can corrupt binary output.

## D4. Official MCP Python SDK

- Date: 19 Dec 2026
- Status: accepted
- Decision: Build the server on the official `mcp` package with the FastMCP style API.
- Reason: It is the standard, it is maintained, and it supports stdio now and HTTP later without a second protocol stack.
- Alternatives rejected: A hand-written protocol implementation is more code to keep correct.

## D5. stdio first, local HTTP later

- Date: 19 Dec 2026
- Status: accepted
- Decision: 0.1 speaks stdio only. HTTP arrives in 0.3 with a token and a loopback bind.
- Reason: stdio is what clients expect, it needs no port, and it is not reachable from the network.
- Alternatives rejected: HTTP only would expose the device controller by default.

## D6. Pillow for image downscale and JPEG

- Date: 19 Dec 2026
- Status: accepted
- Decision: Screenshots are resized and encoded with Pillow before they are returned.
- Reason: Big token savings for agents and a predictable maximum side.
- Alternatives rejected: Returning raw PNG costs far more tokens and bandwidth.

## D7. Policy, validators and audit built before the tools

- Date: 19 Dec 2026
- Status: accepted
- Decision: The safety layer ships in 0.1 before any tool that can change the device.
- Reason: Safe by construction instead of bolted on after the tools exist.
- Alternatives rejected: Adding safety in 0.3, which would have left three releases of unprotected input tools.

## D8. One lock per device serial

- Date: 19 Dec 2026
- Status: accepted
- Decision: Each device gets its own `asyncio.Lock`; read tools may run in parallel, input tools serialise.
- Reason: Parallel input calls from several agents would interleave taps and swipes on the same screen.
- Alternatives rejected: A single global lock serialises unrelated devices; no lock at all produces unreproducible failures.

## D9. Hash-chained JSONL audit log

- Date: 19 Dec 2026
- Status: accepted
- Decision: The audit log is one JSON object per line, with a SHA-256 chain over `prev_hash`.
- Reason: Tamper-evident with plain files the user can read, copy and diff. No database, no service.
- Alternatives rejected: SQLite adds a dependency and a binary file; a plain log cannot show that a record was edited.
