"""
Global Configuration Manager for API Keys and Settings.
"""
import json
import os
from pathlib import Path
from core.paths import BASE_DIR

CONFIG_FILE = BASE_DIR / "config.json"

DEFAULT_CONFIG = {
    "export_directory": str(BASE_DIR / "exports"),
    "theme": "dark"
}

def load_config() -> dict:
    """Loads the config file. Creates a default one if it doesn't exist."""
    if not os.path.exists(CONFIG_FILE):
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG
    
    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return DEFAULT_CONFIG

def save_config(config_data: dict):
    """Saves the configuration dictionary to a local JSON file."""
    # Ensure export directory exists
    export_dir = config_data.get("export_directory", "")
    if export_dir:
        Path(export_dir).mkdir(parents=True, exist_ok=True)
        
    with open(CONFIG_FILE, "w") as f:
        json.dump(config_data, f, indent=4)
