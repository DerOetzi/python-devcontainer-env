import importlib
import importlib.metadata
import runpy
import sys
import types
from builtins import __import__ as builtin_import
from pathlib import Path

import pytest
from click.testing import CliRunner

import helloworld
import helloworld.__main__ as app_main


def test_init_reads_version_from_json(monkeypatch) -> None:
    assert helloworld.__file__ is not None
    version_file = (Path(helloworld.__file__).parent / "version.json").resolve()
    original_exists = Path.exists
    original_open = Path.open

    def fake_exists(self: Path) -> bool:  # noqa: ANN001
        if self.resolve() == version_file:
            return True
        return original_exists(self)

    def fake_open(self: Path, *args, **kwargs):  # noqa: ANN002, ANN003
        if self.resolve() == version_file:
            from io import StringIO

            return StringIO('{"version": "1.2.3"}')
        return original_open(self, *args, **kwargs)

    monkeypatch.setattr(Path, "exists", fake_exists)
    monkeypatch.setattr(Path, "open", fake_open)

    reloaded = importlib.reload(helloworld)
    assert reloaded.__version__ == "1.2.3"


def test_init_falls_back_to_setuptools_scm(monkeypatch) -> None:
    assert helloworld.__file__ is not None
    version_file = (Path(helloworld.__file__).parent / "version.json").resolve()
    original_exists = Path.exists

    def fake_exists(self: Path) -> bool:  # noqa: ANN001
        if self.resolve() == version_file:
            return False
        return original_exists(self)

    fake_scm = types.SimpleNamespace(get_version=lambda **_: "9.9.9")
    monkeypatch.setitem(sys.modules, "setuptools_scm", fake_scm)
    monkeypatch.setattr(Path, "exists", fake_exists)

    reloaded = importlib.reload(helloworld)
    assert reloaded.__version__ == "9.9.9"


def test_init_falls_back_to_importlib_metadata(monkeypatch) -> None:
    assert helloworld.__file__ is not None
    version_file = (Path(helloworld.__file__).parent / "version.json").resolve()
    original_exists = Path.exists

    def fake_exists(self: Path) -> bool:  # noqa: ANN001
        if self.resolve() == version_file:
            return False
        return original_exists(self)

    def fake_import(name, *args, **kwargs):  # noqa: ANN001, ANN002, ANN003
        if name == "setuptools_scm":
            raise ImportError
        return builtin_import(name, *args, **kwargs)

    monkeypatch.setattr(Path, "exists", fake_exists)
    monkeypatch.setattr("builtins.__import__", fake_import)
    monkeypatch.setattr(importlib.metadata, "version", lambda _pkg: "3.4.5")

    reloaded = importlib.reload(helloworld)
    assert reloaded.__version__ == "3.4.5"


def test_init_ignores_invalid_version_json(monkeypatch) -> None:
    assert helloworld.__file__ is not None
    version_file = (Path(helloworld.__file__).parent / "version.json").resolve()
    original_exists = Path.exists
    original_open = Path.open

    def fake_exists(self: Path) -> bool:  # noqa: ANN001
        if self.resolve() == version_file:
            return True
        return original_exists(self)

    def fake_open(self: Path, *args, **kwargs):  # noqa: ANN002, ANN003
        if self.resolve() == version_file:
            from io import StringIO

            return StringIO("not-json")
        return original_open(self, *args, **kwargs)

    monkeypatch.setattr(Path, "exists", fake_exists)
    monkeypatch.setattr(Path, "open", fake_open)

    reloaded = importlib.reload(helloworld)
    assert reloaded.__version__ == "0.0.0"


def test_main_cli_logs_greeting(monkeypatch) -> None:
    assert helloworld.__file__ is not None
    logged: list[str] = []

    monkeypatch.setattr(app_main, "hello", lambda name: f"Hello, {name}!")
    monkeypatch.setattr(app_main.logger, "info", lambda msg: logged.append(msg))

    result = CliRunner().invoke(app_main.main, ["--name", "Python"])

    assert result.exit_code == 0
    assert logged == ["Hello, Python!"]


def test_main_module_entrypoint(monkeypatch) -> None:
    monkeypatch.setattr(sys, "argv", ["helloworld", "--name", "Entry"])

    with pytest.raises(SystemExit):
        runpy.run_module("helloworld.__main__", run_name="__main__")
