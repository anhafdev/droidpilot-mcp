<div align="center">

<img src="assests/header.svg" alt="DroidPilot - give your AI agent an Android phone" width="100%">

<br>

**An open-source, non-root MCP server that lets AI agents see and control real Android phones and emulators over ADB.**

<br>

[![License](https://img.shields.io/badge/license-Apache--2.0-2F6BFF?style=for-the-badge&labelColor=0A0E1A)](LICENSE)
[![Status](https://img.shields.io/badge/status-early%20development-E5383B?style=for-the-badge&labelColor=0A0E1A)](#roadmap)
[![Python](https://img.shields.io/badge/python-3.10%2B-2F6BFF?style=for-the-badge&logo=python&logoColor=white&labelColor=0A0E1A)](https://www.python.org/)
[![MCP](https://img.shields.io/badge/protocol-MCP-2F6BFF?style=for-the-badge&labelColor=0A0E1A)](https://modelcontextprotocol.io)
[![Root](https://img.shields.io/badge/root-not%20required-2F6BFF?style=for-the-badge&labelColor=0A0E1A)](#what-non-root-means)

[![Stars](https://img.shields.io/github/stars/anhafdev/droidpilot-mcp?style=for-the-badge&labelColor=0A0E1A&color=2F6BFF)](https://github.com/anhafdev/droidpilot-mcp/stargazers)
[![Telegram](https://img.shields.io/badge/Telegram-%40anhafdev-2F6BFF?style=for-the-badge&logo=telegram&logoColor=white&labelColor=0A0E1A)](https://t.me/anhafdev)

[Why](#why-droidpilot) · [Features](#features) · [How it works](#how-it-works) · [Non-root](#what-non-root-means) · [Tools](#tool-reference) · [Roadmap](#roadmap) · [Contributing](#contributing)

</div>

<br>

> **Project status: early development.** The repository is being built in public. Interfaces will change and nothing below is marked as shipped until its checkbox is ticked. Star and watch the repo to follow progress.

<br>

## Why DroidPilot

AI agents can write and test code, but most of them cannot touch a real phone. The tools that do exist are either tied to one operating system, locked behind a paid license, or need a rooted device.

DroidPilot is built around four rules:

| | |
|---|---|
| **No root** | Everything runs on standard ADB and UIAutomator. The device stays stock and safe. |
| **Cross-platform** | Windows, Linux and macOS are first-class, not an afterthought. |
| **Open source** | Apache-2.0. Read it, fork it, ship it. |
| **Local and private** | Runs on your machine and talks only to your device. No cloud, no telemetry. |

<br>

## Features

Status key: `[x]` shipped, `[ ]` planned.

**Device**
- [ ] Discover devices over USB, Wi-Fi ADB and emulators
- [ ] Multi-device sessions
- [ ] Clear diagnostics: unauthorized, offline, USB debugging off

**See**
- [ ] Screenshots
- [ ] Readable UI tree (text, IDs, bounds, clickable state) so agents act by name, not by guessing pixels
- [ ] Screen recording

**Act**
- [ ] Tap, long press, swipe, scroll
- [ ] Type text, key events, hardware buttons
- [ ] Tap by text or resource ID
- [ ] Launch, stop, install and list apps
- [ ] Open links and deep links

**Debug**
- [ ] Logcat reading and filtering
- [ ] Crash and ANR detection
- [ ] Wait-for-element and screen-settled helpers

**Safety**
- [ ] Confirmation for sensitive actions (uninstall, clear data, install)
- [ ] Full audit log of every tool call
- [ ] Local-only server protected by a token

**Security testing** (for apps you own or are authorized to test)
- [ ] Traffic inspection through a local proxy
- [ ] Exported component and intent checks
- [ ] Insecure storage and debuggable-build checks

<br>

## How it works

```mermaid
flowchart LR
    A["AI agent<br/>(any MCP client)"] -- "MCP" --> B["DroidPilot<br/>MCP server"]
    B -- "ADB" --> C["Android device<br/>USB / Wi-Fi"]
    B -- "ADB" --> D["Emulator"]
    B --> E[("Audit log")]
```

1. Your agent calls an MCP tool such as `screenshot` or `tap`.
2. DroidPilot validates the request, applies the safety rules and logs it.
3. The action runs on the device through ADB and UIAutomator.
4. The result comes back to the agent as text, structured data or an image.

<br>

## What non-root means

DroidPilot never asks you to root the phone. That keeps the setup simple and your device safe, and it also sets honest limits.

| Works without root | Not possible without root |
|---|---|
| Screenshots and screen recording | Capturing apps that block screenshots (`FLAG_SECURE`) |
| UI tree and accessibility data | Reading another app's private data |
| Tap, swipe, type, key events | System-level hooks and framework patching |
| App install, launch, stop | Modifying protected system files |
| Logcat and device info | Bypassing the device lock |

<br>

## Requirements

- Python 3.10 or newer
- Android platform-tools (`adb`) on your `PATH`
- An Android phone with **USB debugging** enabled, or an Android emulator

<br>

## Installation

Packaging is not published yet. Installation steps will appear here with the first release.

<br>

## Tool reference

Planned tool names. These are a design target and may change before release.

| Tool | Purpose |
|---|---|
| `list_devices` | Show connected devices and emulators |
| `screenshot` | Capture the current screen |
| `ui_tree` | Return the on-screen elements as structured data |
| `tap` / `long_press` | Touch by coordinates, text or ID |
| `swipe` / `scroll` | Gesture input |
| `type_text` / `press_key` | Keyboard and hardware keys |
| `launch_app` / `stop_app` | App control |
| `open_url` | Open a link or deep link |
| `logcat` | Read filtered device logs |
| `record_screen` | Record the screen to a file |

<br>

## Roadmap

| Phase | Goal |
|---|---|
| **0.1** | Device discovery, screenshot, UI tree, tap, swipe, type |
| **0.2** | App management, deep links, logcat, screen recording |
| **0.3** | Safety layer: confirmations, audit log, token auth |
| **0.4** | Multi-device and Wi-Fi ADB polish |
| **0.5** | Security testing toolkit |
| **1.0** | Stable API, full docs, signed releases |

Track progress in [Issues](https://github.com/anhafdev/droidpilot-mcp/issues).

<br>

## Security

DroidPilot is designed to run locally and never requires root. Only connect agents you trust, because an agent with device access can see and change what is on the screen. Review the confirmation settings before running long, unattended sessions.

Found a vulnerability? Please follow [SECURITY.md](SECURITY.md) and do not open a public issue.

<br>

## Contributing

Contributions are welcome, especially device-compatibility reports, bug reports and tool ideas.

1. Open an issue to discuss larger changes first.
2. Fork the repo and create a feature branch.
3. Keep changes focused and tested.
4. Open a pull request.

See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

<br>

## Community

Follow development, releases and behind-the-scenes updates on Telegram: **[t.me/anhafdev](https://t.me/anhafdev)**

<br>

## Author

<table>
  <tr>
    <td>
      <strong>F. ANHAF DEV</strong><br>
      Python automation engineer and full-stack web developer.<br>
      Software you can rely on.
    </td>
  </tr>
</table>

[![Website](https://img.shields.io/badge/Website-anhaf.dev-2F6BFF?style=for-the-badge&logo=googlechrome&logoColor=white&labelColor=0A0E1A)](https://anhaf.dev)
[![GitHub](https://img.shields.io/badge/GitHub-anhafdev-2F6BFF?style=for-the-badge&logo=github&logoColor=white&labelColor=0A0E1A)](https://github.com/anhafdev)
[![Telegram Channel](https://img.shields.io/badge/Channel-%40anhafdev-2F6BFF?style=for-the-badge&logo=telegram&logoColor=white&labelColor=0A0E1A)](https://t.me/anhafdev)
[![Telegram](https://img.shields.io/badge/Chat-%40anhafxd-2F6BFF?style=for-the-badge&logo=telegram&logoColor=white&labelColor=0A0E1A)](https://t.me/anhafxd)
[![Email](https://img.shields.io/badge/Email-founder%40anhaf.dev-E5383B?style=for-the-badge&logo=gmail&logoColor=white&labelColor=0A0E1A)](mailto:founder@anhaf.dev)

<br>

## License

Released under the [Apache License 2.0](LICENSE).

<div align="center">
<br>
<sub>Built in public by <a href="https://anhaf.dev">F. ANHAF DEV</a></sub>
</div>
