"""Configuration management for Capacinator."""

from capacinator.config.loader import load_config
from capacinator.config.defaults import DEFAULT_CONFIG

__all__ = ["load_config", "DEFAULT_CONFIG"]
