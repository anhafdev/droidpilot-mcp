# Security policy

## Reporting a vulnerability

Write to **founder@anhaf.dev**. Do not open a public issue, and do not attach real device screenshots, logcat dumps or audit logs.

Please include the DroidPilot version, the operating system, the tool names involved, and the smallest reproduction you can build. A test case or a patch is welcome.

You get an acknowledgement within 72 hours. After that we agree on a disclosure date, usually within 30 days, and credit you in the release notes unless you prefer to stay anonymous.

## Supported versions

| Version | Supported |
|---|---|
| 0.0.x | development, no security support yet |
| 0.1.x and newer | fixes shipped in the next patch release |

## What we protect

- The agent and everything it sends is untrusted input. Every argument is validated before it reaches ADB.
- Text from the phone screen and from logcat is untrusted data. Results label it as such and never treat it as instructions.
- Sensitive tools are denied by default in the standard policy mode and need a human confirmation once that mechanism ships.
- The audit log is append-only, hash chained, redacted and kept on the local machine with user-only permissions.
- No telemetry and no network calls. The HTTP transport, when it ships, binds to `127.0.0.1` and needs a bearer token.

## Out of scope

- Root-only attacks and anything that needs an unlocked bootloader.
- Attacks that already require code execution on the host as the same user.
- Devices where the user has deliberately disabled the Android security settings.
- Apps you do not own: the security tools are for your own applications only.

## Responsible use

DroidPilot is for devices and apps you own or have permission to test. It needs physical ADB authorisation on the device and it hides nothing from the device owner. Do not use it to monitor other people, to bypass a lock screen, or to automate services in violation of their terms. An agent that is allowed to tap can still tap the wrong thing inside an allowed app: use `read_only` mode, allow lists and a test device without real accounts when the task is untrusted.

## Secure development

- No `shell=True`, no `eval`, no `exec`, no `pickle`.
- No bare `except`. Failures become a `DroidPilotError` with a code and a hint.
- Logging goes to stderr and never contains typed text.
- `ruff` security rules are enabled, and CI runs the tests on all three desktop systems.
- Dependencies stay few and are reviewed before they are added.
