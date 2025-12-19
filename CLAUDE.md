# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Capacinator is a Python-based TUI application that controls an OWON SPM6053 programmable DC power supply to test and reform large electrolytic capacitors from retro equipment. It uses SCPI commands over USB serial to safely ramp voltage while monitoring leakage current.

## Build & Run Commands

```bash
# Install dependencies (using uv)
uv sync

# Run the application
uv run capacinator

# Run with specific port
uv run capacinator --port /dev/ttyUSB0
```

## Architecture

### Three-Layer Design

1. **UI Layer** (`capacinator/ui/`) - Textual TUI framework
   - `screens.py` - MainMenuScreen, CapInputScreen, RunScreen, ResultScreen
   - `widgets.py` - Reusable TUI components
   - Background async task runs state machine; UI subscribes to reactive state updates

2. **Control Layer** (`capacinator/core/`) - State machine & orchestration
   - `state_machine.py` - ReformController class with async `run()` loop
   - `models.py` - CapacitorProfile, Measurement, RunResult, StateTransition dataclasses
   - `leakage_profiles.py` - Max leakage thresholds by voltage band
   - States: IDLE → CONNECT_INSTRUMENT → CONFIG_PROFILE → RAMP_TO_STEP_V ↔ SOAK_AT_STEP_V → FINAL_HOLD → DISCHARGE → COMPLETE/FAIL_ABORT

3. **Hardware Layer** (`capacinator/instruments/`)
   - `base.py` - Instrument Protocol interface
   - `owon_spm6053.py` - SCPI implementation using pyserial

### Key Data Flow

- User input creates `CapacitorProfile` with voltage steps, timing, and leakage limits
- `ReformController` owns the state machine, polls instrument every 0.5-2s
- Measurements logged to `logs/YYYYMMDD_HHMMSS_run.json`
- Safety: overcurrent detection triggers immediate output OFF and FAIL_ABORT

## Configuration

Config file location: `~/.capacinator/config.toml` (or `$XDG_CONFIG_HOME/capacinator/config.toml`)

```toml
[serial]
port = "/dev/ttyUSB0"

[defaults]
step_voltage = 50.0
psu_current_limit = 0.001  # 1 mA

[leakage_profiles.normal]
"160" = 0.001  # max mA at 160V
"250" = 0.0008
```

## Dependencies

- `textual` - TUI framework
- `pyserial` - Serial/USB communication with PSU
- `pydantic` or `dataclasses` - Data models
- `tomllib` - Config parsing

## Safety-Critical Code

The `ReformController` must:
- Never exceed PSU current limit
- Immediately output OFF on instrument errors or overcurrent
- Handle abort flag from UI (keybinding A/Ctrl-C)
- Ensure discharge sequence runs before COMPLETE or FAIL_ABORT

All SCPI operations should be wrapped with error handling that maps to `InstrumentError` and triggers safe shutdown.
