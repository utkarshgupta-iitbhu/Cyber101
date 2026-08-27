"""
Path resolution helper for portable and local execution.
"""
import os
import sys
from pathlib import Path


def get_base_dir() -> Path:
    """Returns the root directory of the application."""
    if getattr(sys, "frozen", False):
        # Running inside PyInstaller packaged app
        return Path(sys.executable).resolve().parent
    # Running from normal source Python script
    return Path(__file__).resolve().parent.parent


BASE_DIR: Path = get_base_dir()
BIN_DIR: Path = BASE_DIR / "bin"
WORDLISTS_DIR: Path = BASE_DIR / "wordlists"
ASSETS_DIR: Path = BASE_DIR / "gui" / "assets"

# Ensure directories exist
BIN_DIR.mkdir(parents=True, exist_ok=True)
WORDLISTS_DIR.mkdir(parents=True, exist_ok=True)


def get_bin_path(binary_name: str) -> str:
    """Returns the full path to an executable in the bin folder."""
    if sys.platform.startswith("win") and not binary_name.endswith(".exe"):
        binary_name += ".exe"
    target = BIN_DIR / binary_name
    return str(target)


def get_wordlist_path(filename: str) -> str:
    """Returns the full path to a wordlist file."""
    return str(WORDLISTS_DIR / filename)