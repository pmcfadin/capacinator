"""OWON SPM6053 power supply SCPI driver."""

from capacinator.instruments.base import InstrumentError


class OwonSPM6053:
    """Driver for the OWON SPM6053 programmable DC power supply."""

    def __init__(self) -> None:
        self._serial = None
        self._connected = False

    def connect(self, port: str) -> None:
        """Connect to the instrument on the specified port."""
        # TODO: Implement serial connection
        raise NotImplementedError("SCPI connection not yet implemented")

    def disconnect(self) -> None:
        """Disconnect from the instrument."""
        # TODO: Implement disconnection
        pass

    def identify(self) -> str:
        """Return the instrument identification string."""
        # TODO: Implement *IDN? query
        raise NotImplementedError("Identification not yet implemented")

    def set_voltage(self, volts: float) -> None:
        """Set the output voltage."""
        # TODO: Implement VSET command
        raise NotImplementedError("Voltage setting not yet implemented")

    def set_current_limit(self, amps: float) -> None:
        """Set the current limit."""
        # TODO: Implement ISET command
        raise NotImplementedError("Current limit setting not yet implemented")

    def output_on(self) -> None:
        """Enable the output."""
        # TODO: Implement OUT:ON command
        raise NotImplementedError("Output control not yet implemented")

    def output_off(self) -> None:
        """Disable the output."""
        # TODO: Implement OUT:OFF command
        raise NotImplementedError("Output control not yet implemented")

    def measure_voltage(self) -> float:
        """Measure and return the actual output voltage."""
        # TODO: Implement MEAS:VOLT? query
        raise NotImplementedError("Voltage measurement not yet implemented")

    def measure_current(self) -> float:
        """Measure and return the actual output current."""
        # TODO: Implement MEAS:CURR? query
        raise NotImplementedError("Current measurement not yet implemented")
