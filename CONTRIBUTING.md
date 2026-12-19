# Contributing to DroidPilot

Thanks for helping. DroidPilot controls real phones, so changes are small, reviewed and tested.

## Before you start

- Read `AGENTS.md` and the documents it lists, in the order it gives.
- Open an issue before a large change. Small fixes can go straight to a pull request.
- One task at a time from `docs/BUILD_PROMPTS.md`.

## Set up

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Linux and macOS
pip install -e ".[dev]"
```

You also need `adb` from Android platform-tools on `PATH`, and a device or emulator for the device tests.

## Checks

Run all three before you push. CI runs them on Windows, Linux and macOS.

```bash
ruff check .
ruff format --check .
pytest -q
```

`pytest -q` skips tests marked `device`. Run them by hand with a phone attached:

```bash
pytest -m device
```

## Code rules

- No comments and no docstrings. Names carry the meaning.
- Maximum 200 lines per file. Split the module instead of growing it.
- Plain names: `find_connected_devices`, not `fcd`.
- Type hints on every signature. Anything that touches ADB is async.
- Complete files only. No placeholders, no `TODO`, no `pass` stubs.
- Never use `shell=True`. ADB runs through `asyncio.create_subprocess_exec` with an argument list.
- Every value from a tool call is untrusted and goes through `safety/validators.py` first.
- New dependencies need a reason written in `docs/DECISIONS.md`.

## Tests

- Write the test with the code, not after it.
- Unit tests never need a device. Use the fake runner from `tests/fakes.py`.
- Real device tests carry the `device` marker and live in `tests/device/`.
- Every bug found on a device becomes a fixture and a test.
- Coverage target: 85% on `safety`, `audit` and `ui`, 70% overall.

## Documentation

- If a change alters a contract, update the matching document in `docs/` in the same pull request.
- Tick a README feature only when it really works.
- Decisions go into `docs/DECISIONS.md`: date, decision, reason, alternatives, status.

## Commits and pull requests

- Author and committer: `F. ANHAF DEV <founder@anhaf.dev>`.
- Conventional messages: `feat:`, `fix:`, `test:`, `docs:`, `chore:`.
- One logical change per commit. No co-author lines and no tool or AI attribution anywhere.
- Keep `main` green. Work in short branches and merge through a pull request, even when working alone.

## Responsible use

Only test devices and apps you own or have written permission to test. DroidPilot needs physical ADB authorisation on the device and hides nothing. Do not use it to monitor other people or to automate services against their terms.

## Releases

1. Update the version in `pyproject.toml` and `src/droidpilot/__init__.py`.
2. Write the changelog entry for the new version.
3. Run the three checks and the device script.
4. Tag `vX.Y.Z`, build with `python -m build`, publish to PyPI with trusted publishing, then publish the GitHub release notes.

## Security reports

Do not open a public issue for a vulnerability. Follow `SECURITY.md`.
