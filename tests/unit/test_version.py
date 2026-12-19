from __future__ import annotations

from pytest import CaptureFixture

from droidpilot import __version__
from droidpilot.cli import main


def test_version_constant_matches_package() -> None:
    assert __version__ == "0.0.1"


def test_version_command_prints_version(capsys: CaptureFixture[str]) -> None:
    assert main(["version"]) == 0
    assert capsys.readouterr().out.strip() == __version__
