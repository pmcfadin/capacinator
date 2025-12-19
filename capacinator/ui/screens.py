"""Textual Screen subclasses for Capacinator."""

from textual.screen import Screen
from textual.widgets import Static


class MainMenuScreen(Screen):
    """Main menu screen."""

    def compose(self):
        yield Static("Main Menu - Not yet implemented")


class CapInputScreen(Screen):
    """Capacitor parameter input screen."""

    def compose(self):
        yield Static("Capacitor Input - Not yet implemented")


class RunScreen(Screen):
    """Live reform run screen."""

    def compose(self):
        yield Static("Run Screen - Not yet implemented")


class ResultScreen(Screen):
    """Results display screen."""

    def compose(self):
        yield Static("Result Screen - Not yet implemented")
