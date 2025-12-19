"""Leakage profile definitions and threshold logic."""

from dataclasses import dataclass


@dataclass
class LeakageProfile:
    """Defines maximum acceptable leakage current by voltage band."""

    name: str
    bands: list[tuple[float, float]]  # (max_voltage, max_leakage_amps)

    def max_leakage(self, volts: float) -> float:
        """Return the maximum acceptable leakage current for the given voltage."""
        for max_v, leak in self.bands:
            if volts <= max_v:
                return leak
        return self.bands[-1][1] if self.bands else 0.0


def load_leakage_profile(name: str, config: dict) -> LeakageProfile:
    """Load a leakage profile from configuration."""
    # TODO: Implement loading from config
    return LeakageProfile(name=name, bands=[])
