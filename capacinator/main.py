"""CLI entry point for Capacinator."""

import argparse


def main() -> None:
    """Main entry point for the Capacinator application."""
    parser = argparse.ArgumentParser(
        description="Capacinator - Capacitor testing and reforming tool"
    )
    parser.add_argument(
        "--port",
        type=str,
        default=None,
        help="Serial port for the power supply (e.g., /dev/ttyUSB0)",
    )
    args = parser.parse_args()

    print("Capacinator starting...")

    from capacinator.app import CapacinatorApp

    app = CapacinatorApp()
    app.run()


if __name__ == "__main__":
    main()
