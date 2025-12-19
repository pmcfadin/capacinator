"""Reusable TUI widgets for Capacinator."""

from textual.widgets import Static


class StatusBar(Static):
    """Status bar widget showing current state and measurements."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.update("Status: Idle")


class MeasurementDisplay(Static):
    """Widget for displaying voltage and current measurements."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.update("V: ---.-- V  I: ---.-- mA")
