"""Textual App entry point for Capacinator."""

from textual.app import App
from textual.widgets import Header, Footer, Static

from capacinator.ui.screens import MainMenuScreen


class CapacinatorApp(App):
    """Main Capacinator TUI application."""

    TITLE = "Capacinator"
    SUB_TITLE = "Capacitor Reform Tool"

    BINDINGS = [
        ("q", "quit", "Quit"),
    ]

    def compose(self):
        yield Header()
        yield Static("Welcome to Capacinator\n\nPress Q to quit.", id="main")
        yield Footer()

    def on_mount(self) -> None:
        """Called when app is mounted."""
        pass
