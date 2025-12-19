"""Base instrument interface definition."""

from typing import Protocol


class InstrumentError(Exception):
    """Exception raised for instrument communication errors."""

    pass


class Instrument(Protocol):
    """Protocol defining the interface for power supply instruments."""

    def connect(self, port: str) -> None:
        """Connect to the instrument on the specified port."""
        ...

    def disconnect(self) -> None:
        """Disconnect from the instrument."""
        ...

    def identify(self) -> str:
        """Return the instrument identification string."""
        ...

    def set_voltage(self, volts: float) -> None:
        """Set the output voltage."""
        ...

    def set_current_limit(self, amps: float) -> None:
        """Set the current limit."""
        ...

    def output_on(self) -> None:
        """Enable the output."""
        ...

    def output_off(self) -> None:
        """Disable the output."""
        ...

    def measure_voltage(self) -> float:
        """Measure and return the actual output voltage."""
        ...

    def measure_current(self) -> float:
        """Measure and return the actual output current."""
        ...
