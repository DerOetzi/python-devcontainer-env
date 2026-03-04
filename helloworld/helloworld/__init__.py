import json
from importlib.metadata import version as pkg_version
from pathlib import Path

from loguru import logger
from rich.logging import RichHandler

logger.configure(handlers=[{"sink": RichHandler(), "format": "{message}"}])

try:
    from setuptools_scm import get_version
except ImportError:
    get_version = None


__version__ = "0.0.0"

version_file = Path(__file__).parent / "version.json"
if version_file.exists():
    try:
        with version_file.open(encoding="utf-8") as f:
            __version__ = json.load(f)["version"]
    except Exception:
        pass
elif get_version is not None:
    try:
        __version__ = get_version()
    except Exception:
        pass
else:
    try:
        __version__ = pkg_version("helloworld")
    except Exception:
        pass

logger.debug(f"hello world version: {__version__}")
