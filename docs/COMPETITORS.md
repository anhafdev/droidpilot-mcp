# Competitors

Research date: 19 Dec 2026. Source: public GitHub REST API (stars, language, license, last push, description) and each repository's README at `HEAD` on that date. Nothing here is a benchmark. Stars move daily. "unverified" means the README did not state it and we did not count it by hand.

Selection: public repositories that ship an MCP server able to see and drive Android devices, ranked by GitHub stars. The top five were reviewed in detail, then the next four for context.

## Top 5 by stars

| Repo | Stars | Language | Platforms | MCP tools | Safety features | Last push | Strength | Gap |
|---|---|---|---|---|---|---|---|---|
| [mobile-next/mobile-mcp](https://github.com/mobile-next/mobile-mcp) | 11,460 | TypeScript, Apache-2.0 | Android real devices and emulators, iOS simulators and devices; host Linux, Windows, macOS | 36 `mobile_*` tools counted in README on 19 Dec 2026 | None documented in README: no read-only mode, confirmations, allow lists or audit log found | 2026-12-17 | Broadest reach: Android and iOS, local and cloud devices, works with every major MCP client; screenshot plus on-screen element listing | No policy tiers, human confirmation or audit log; cloud tools add accounts and network surface; iOS support pulls attention away from Android |
| [droidrun/mobilerun](https://github.com/droidrun/mobilerun) | 10,406 | Python, MIT | Android real devices and emulators (Wi-Fi ADB pairing), iOS; host Linux, Windows, macOS | unverified; MCP path uses a hosted sign-in through `mobilerun mcp install` | None documented: README mentions `bandit` and `safety scan` for development only | 2026-12-17 | Full framework plus hosted MCP with one-line client setup; Python-scriptable; Portal app on the phone | Hosted MCP needs an account; installs Portal on the device; no policy tiers, confirmation or audit log documented |
| [firerpa/lamda](https://github.com/firerpa/lamda) | 8,835 | Python, MIT | Android devices, emulators and multi-device clusters; host Linux or macOS recommended | unverified; repo description claims 160+ APIs; MCP listed in repo topics, not in README text | None; root is required, README disclaimer limits use | 2026-12-06 | Very deep device control: Frida, MITM proxy, group control, remote desktop | Needs root, so not a non-root ADB tool; README mainly Chinese; no safety tiers, confirmation or audit; MCP support not spelled out in README |
| [DIYgod/pinky](https://github.com/DIYgod/pinky) | 3,539 | Go, Apache-2.0 | Android 10 to 17 phones over USB (bundles adb), iPhones, simulators and emulators; host macOS, Windows, Linux | unverified; MCP served by `pinkyctl mcp` | Yes: approval window for actions, off-limits-by-default safety settings, Touch ID or Windows Hello confirmation, optional saved phone PIN | 2026-12-19 | Strongest human-in-the-loop consent UX of the five; cross-platform desktop app; one-click agent connect | Pre-alpha; GUI desktop app rather than a headless stdio server; Wi-Fi ADB not listed for Android; storing a phone PIN is risky even when opt-in |
| [dungngminh/simutil](https://github.com/dungngminh/simutil) | 1,244 | Dart, MIT | Android emulators, real Android phones over USB or Wi-Fi, iOS simulators and iOS devices; host macOS, Windows, Linux | 14 tools listed in `app/README.md` | Loopback only: MCP over HTTP on `127.0.0.1`; no policy tiers, confirmation or audit documented | 2026-12-18 | Multi-device streaming grid, parallel Maestro flows, MCP for Claude Code, Codex, Cursor, Gemini CLI and VS Code | MCP is HTTP on loopback, no stdio transport; tools focus on device farm and streaming more than app UI detail; no safety layer or audit log |

## Next tier by stars

| Repo | Stars | Language | License | Last push | Note |
|---|---|---|---|---|---|
| [CursorTouch/Android-MCP](https://github.com/CursorTouch/Android-MCP) | 957 | Python | MIT | 2026-11-22 | Non-root ADB server, snapshot with optional vision annotations, USB and Wi-Fi switching; no policy or audit layer documented |
| [Zfinix/another](https://github.com/Zfinix/another) | 935 | TypeScript | MIT | 2026-12-04 | Android mirror and MCP server built with Tauri; macOS focus |
| [minhalvp/android-mcp-server](https://github.com/minhalvp/android-mcp-server) | 823 | Python | Apache-2.0 | 2026-12-04 | Non-root ADB server, closest overlap with DroidPilot; README not reviewed in detail here |
| [KnifeLemon/Droidline](https://github.com/KnifeLemon/Droidline) | 588 | Go | MIT | 2026-11-03 | Automation from Python, Node.js, CLI, HTTP and Appium; also exposes an MCP interface; no ADB or USB cable required (unverified how) |

Smaller but active, for the compatibility matrix later: [JuanCF/scrcpy-mcp](https://github.com/JuanCF/scrcpy-mcp) 159 stars (TypeScript, scrcpy-fast input), [martingeidobler/android-mcp-server](https://github.com/martingeidobler/android-mcp-server) 78 (TypeScript, 25 tools, emulator focused), [iksnerd/adb-mcp](https://github.com/iksnerd/adb-mcp) 28 (Go, 73 to 81 tools), [fullread/DeepADB](https://github.com/fullread/DeepADB) 26 (TypeScript, 209 tools), [us-all/android-mcp-server](https://github.com/us-all/android-mcp-server) 18 (TypeScript, read-only by default).

## Excluded

- `budtmo/docker-android` (16,319 stars): Android in Docker images that mention an MCP server and AI agent, not an MCP server for controlling phones over ADB.
- General agent toolkits, app builders and desktop utilities whose descriptions match "android" and "MCP" but that do not control Android devices over ADB.

## Where DroidPilot is different

- Non-root by design, with no helper app installed on the phone.
- Tiered policy (read, input, sensitive), block and allow lists, validators and human confirmation built before the input tools.
- Tamper-evident hash-chained audit log as a product feature, plus `audit report` and `audit verify` when 0.3 ships.
- Windows and Linux as first-class hosts.
- Token-efficient compact UI tree and downscaled screenshots.
- Security-testing toolkit for apps you own or are authorised to test (0.5).

None of the top five documents a tamper-evident audit log or a tiered policy engine in its README as of 19 Dec 2026.

## Notes

- "Last push" is GitHub's `pushed_at` date, not the date of the last default-branch commit.
- Star counts were read once on 19 Dec 2026 and will drift.
