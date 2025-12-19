"""Configuration file loader."""

from pathlib import Path
from typing import Any


def get_config_path() -> Path:
    """Get the configuration file path."""
    # TODO: Implement XDG_CONFIG_HOME and fallback logic
    return Path.home() / ".capacinator" / "config.toml"


def load_config() -> dict[str, Any]:
    """Load configuration from file, falling back to defaults."""
    # TODO: Implement TOML loading
    from capacinator.config.defaults import DEFAULT_CONFIG

    return DEFAULT_CONFIG.copy()


def save_config(config: dict[str, Any]) -> None:
    """Save configuration to file."""
    # TODO: Implement TOML saving
    pass
