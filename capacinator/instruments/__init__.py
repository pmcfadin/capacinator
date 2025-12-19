"""Instrument drivers for power supplies."""

from capacinator.instruments.base import Instrument
from capacinator.instruments.owon_spm6053 import OwonSPM6053

__all__ = ["Instrument", "OwonSPM6053"]
