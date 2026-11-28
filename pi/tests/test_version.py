import json
import tomllib
from pathlib import Path

from riftsort import __version__

ROOT = Path(__file__).resolve().parents[2]


def test_versions_match():
    pyproject = tomllib.loads((ROOT / "pi" / "pyproject.toml").read_text())["project"]["version"]
    frontend = json.loads((ROOT / "frontend" / "package.json").read_text())["version"]
    assert __version__ == pyproject == frontend
