# DroidPilot specification

Status: draft v0.1, 19 Dec 2026. Evidence labels: **[verified]** checked at the source, **[unverified]** must be confirmed in Phase 0.

## 1. What it is

DroidPilot is a local MCP server. An AI agent connects to it over MCP and gets tools to look at and operate an Android device: take screenshots, read the on-screen UI as structured data, tap, swipe, type, launch apps, read logs. It talks to the device through ADB only, so the phone is never rooted and nothing has to be modified.

## 2. Why it should exist

**The problem.** Agents can write and test code but cannot use a real phone. Teams either test by hand or fight with fragile pixel-guessing scripts.

**The gap.**

| Option | Android real devices | Windows / Linux | Open source | Notes |
|---|---|---|---|---|
| Device MCP (devicemcp.ai) | Yes, USB and Wi-Fi | No, Mac app only | No, paid Pro license | **[verified]** 28 tools, mirror, auto-unlock, iOS and Android, from the Proxyman team |
| Existing open-source Android MCP servers | Varies | Varies | Yes | **[unverified]** Phase 0 benchmarks the top 5 by stars and records strengths and gaps in `docs/COMPETITORS.md` |
| DroidPilot | Yes | **Yes** | **Yes, Apache-2.0** | Non-root, safety layer, audit log, security-testing toolkit |

**Where DroidPilot wins** (the reasons to choose it):
1. Windows and Linux are first-class. Most Android developers are not on a Mac.
2. Safety by design: permission tiers, input validation, confirmation for destructive actions, tamper-evident audit log.
3. Token-efficient output: compact UI tree, downscaled screenshots, so agents stay fast and cheap.
4. A security-testing toolkit for apps you own. Almost no competitor ships one.
5. Fully open, simple to read, simple to extend.

## 3. Goals and non-goals

**Goals**
- Reliable control of any Android 8+ device or emulator without root.
- Output an agent can act on without guessing: element names, IDs and coordinates.
- Clear, actionable errors ("unauthorized: accept the prompt on the phone").
- Safe defaults. A mistake by an agent must be hard to turn into damage.
- Install in one command, run on all three desktop systems.

**Non-goals (will not be built)**
- Root-only features, system hooks, framework patching.
- Bypassing the lock screen, storing passcodes, banking or payment automation.
- Stealth or remote operation. DroidPilot always needs a device the user has physically authorised for ADB.
- A raw "run any shell command" tool in the default build.
- An iOS backend (the architecture leaves room, but it is not planned).
- A GUI mirror app. The MCP server is the product. A screen viewer may come later as a separate package.

## 4. Users and use cases

| User | Use case |
|---|---|
| App developer | Agent installs a build, walks the sign-up flow, reports what broke |
| QA engineer | Repeatable exploratory testing, regression walkthroughs, crash capture from logcat |
| Agent builder | Give a general agent a phone to complete mobile-only tasks |
| Security tester | Check your own app for exported components, debug flags, insecure storage, traffic issues |

## 5. Functional requirements

| ID | Requirement | Phase |
|---|---|---|
| FR-1 | List devices (USB, Wi-Fi, emulator) with model, Android version, state | 0.1 |
| FR-2 | Select a device by serial. Auto-select when exactly one is connected | 0.1 |
| FR-3 | Screenshot, downscaled, as an MCP image | 0.1 |
| FR-4 | UI tree as compact structured data with stable refs | 0.1 |
| FR-5 | Tap, long press, swipe, scroll by coordinates, ref, text, id or description | 0.1 |
| FR-6 | Type text and press named keys safely, including special characters | 0.1 |
| FR-7 | Wait for an element to appear or disappear | 0.1 |
| FR-8 | Launch, stop and list apps, open URLs and deep links, report foreground app | 0.2 |
| FR-9 | Read filtered logcat, detect crashes and ANRs | 0.2 |
| FR-10 | Record the screen to a local file | 0.2 |
| FR-11 | Permission tiers, policy file, input validation | 0.1 |
| FR-12 | Audit log of every call, plus `audit report` and `audit verify` commands | 0.1 log, 0.3 report |
| FR-13 | Confirmation for sensitive tools through MCP elicitation | 0.3 |
| FR-14 | Optional local HTTP transport with token | 0.3 |
| FR-15 | Wi-Fi ADB pairing helper | 0.4 |
| FR-16 | Security-testing tools for own apps | 0.5 |

## 6. Non-functional requirements

Targets to verify on real hardware in Phase 4. Record measured values in `docs/BENCHMARKS.md`.

| ID | Requirement |
|---|---|
| NFR-1 | Screenshot returned in under 1.5 s over USB (target) |
| NFR-2 | UI tree returned in under 2.5 s over USB (target) |
| NFR-3 | Default UI tree under 3,000 tokens for a typical screen |
| NFR-4 | Default screenshot under 1,200 px on the long side |
| NFR-5 | Works on Windows 10/11, Ubuntu LTS and current macOS |
| NFR-6 | No network calls at all. No telemetry |
| NFR-7 | Unit tests need no device. CI green on all three systems |
| NFR-8 | Runtime dependencies: at most 4 direct |

## 7. Compatibility

- Android 8 to the latest release. Older versions are best effort.
- Real phones with USB debugging on, Wi-Fi ADB (Android 11+ pairing), standard emulators.
- Needs `adb` from Android platform-tools. DroidPilot detects it from `PATH`, `ANDROID_HOME`, or the config file.

## 8. Connecting an agent

Generic stdio entry (any MCP client):

```json
{
  "mcpServers": {
    "droidpilot": { "command": "droidpilot-mcp" }
  }
}
```

opencode (`opencode.json`):

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "droidpilot": {
      "type": "local",
      "command": ["droidpilot-mcp"],
      "enabled": true
    }
  }
}
```

Before the package is published, use the project folder: `["python", "-m", "droidpilot"]`.

## 9. Success metrics

- Phase 0.1 released, demo GIF in README, install works on all three systems.
- Weekly commits and tagged releases.
- Stars, PyPI downloads, external issues and pull requests grow month over month.
- Time to first successful agent action for a new user: under 5 minutes.

## 10. Responsible use

DroidPilot is for devices and apps you own or have permission to test. It needs physical ADB authorisation and shows nothing hidden. Do not use it to monitor other people or to automate services in violation of their terms. This statement is part of README and SECURITY.md.

## 11. Glossary

- **MCP**: Model Context Protocol, the standard way agents call tools.
- **ADB**: Android Debug Bridge, the official device command line.
- **UIAutomator**: Android's built-in UI inspection service, reachable through ADB.
- **Ref**: short handle (`e12`) for an element in the latest UI tree.
- **Tier**: permission class of a tool: read, input or sensitive.
