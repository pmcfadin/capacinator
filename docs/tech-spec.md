# Capacinator – Technical Specification (MVP)

This document focuses on the **technical details only**: architecture, modules, interfaces, data models, and runtime behavior for the Capacinator MVP.

---

## 1. Architecture Overview

Capacinator is a **terminal-based Python application** with three main layers:

1. **UI Layer (TUI)**

   * Implemented with `textual`.
   * Renders screens (menu, input form, live run, results) and handles user input.

2. **Control Layer (State Machine + Orchestration)**

   * Implements the capacitor reform/test logic as a finite state machine.
   * Responsible for safety (current limiting, emergency stop, abort conditions).
   * Produces telemetry and high-level events for the UI.

3. **Hardware Layer (Instrument Driver)**

   * Communicates with the OWON SPM6053 via SCPI over USB serial.
   * Provides a simple API: set voltage, set current limit, read V/I, output on/off.

All three layers communicate via in-memory method calls and data objects (no network or IPC required for MVP).

---

## 2. Runtime Environment

* **Language:** Python 3.11+
* **Dependency / Env Tool:** `uv`
* **Supported OS (MVP):** Linux, macOS
* **Terminal:** Any modern terminal with ANSI support; 80x25 layout target.

### 2.1 Dependencies

Mandatory:

* `textual` – TUI
* `pyserial` – serial access to SPM6053

Recommended:

* `pydantic` or built-in `dataclasses` – typed data models
* `toml` / `tomllib` or `pyyaml` – configuration file parsing

---

## 3. Project Structure (Proposed)

```text
capacinator/
  __init__.py
  app.py                # Textual App entry
  main.py               # CLI entry point (calls app)

  config/
    __init__.py
    loader.py           # load/save config (TOML/YAML)
    defaults.py         # embedded defaults

  instruments/
    __init__.py
    base.py             # Instrument interface definition
    owon_spm6053.py     # SCPI implementation for SPM6053

  core/
    __init__.py
    models.py           # CapacitorProfile, RunResult, Measurement, etc.
    state_machine.py    # FSM implementation
    leakage_profiles.py # max leakage logic
    logging.py          # run log writer/reader

  ui/
    __init__.py
    screens.py          # Textual Screen subclasses
    widgets.py          # reusable TUI widgets (forms, tables)
    theme.py            # colors / styles

  logs/                 # runtime logs (created at run-time)
  config/               # user config file location (optional)
```

---

## 4. Data Models

### 4.1 CapacitorProfile

Represents all parameters for a test/reform run.

Fields (Python-style):

```python
@dataclass
class CapacitorProfile:
    id: str
    rated_voltage: float
    capacitance_uf: float
    target_voltage: float
    age_category: AgeCategory        # enum
    aggressiveness: Aggressiveness   # enum

    step_voltage: float
    min_soak_time_per_step: float
    max_soak_time_per_step: float
    final_hold_time: float
    global_timeout: float

    psu_current_limit: float
    leakage_profile_name: str        # reference to named profile
```

### 4.2 Enums

```python
class AgeCategory(Enum):
    UNKNOWN = "unknown"
    LT_10_YEARS = "lt_10_years"
    Y10_TO_20 = "10_to_20_years"
    GT_20_YEARS = "gt_20_years"

class Aggressiveness(Enum):
    CONSERVATIVE = "conservative"
    NORMAL = "normal"
    FAST = "fast"

class RunStatus(Enum):
    PASS = "pass"
    FAIL = "fail"
    ABORTED = "aborted"

class State(Enum):
    IDLE = auto()
    CONNECT_INSTRUMENT = auto()
    CONFIG_PROFILE = auto()
    RAMP_TO_STEP_V = auto()
    SOAK_AT_STEP_V = auto()
    FINAL_HOLD = auto()
    DISCHARGE = auto()
    COMPLETE = auto()
    FAIL_ABORT = auto()
```

### 4.3 RunResult

```python
@dataclass
class RunResult:
    status: RunStatus
    reason: str
    final_voltage: float
    final_leakage: float
    final_step_index: int
    start_time: datetime
    end_time: datetime
```

### 4.4 Measurement

```python
@dataclass
class Measurement:
    timestamp: datetime
    state: State
    v_set: float
    v_meas: float
    i_meas: float
```

### 4.5 StateTransition

```python
@dataclass
class StateTransition:
    timestamp: datetime
    from_state: State
    to_state: State
    reason: str
```

---

## 5. Instrument Interface (SCPI Driver)

### 5.1 Base Interface

```python
class Instrument(Protocol):
    def connect(self, port: str) -> None: ...
    def disconnect(self) -> None: ...
    def identify(self) -> str: ...

    def set_voltage(self, volts: float) -> None: ...
    def set_current_limit(self, amps: float) -> None: ...
    def output_on(self) -> None: ...
    def output_off(self) -> None: ...

    def measure_voltage(self) -> float: ...
    def measure_current(self) -> float: ...
```

### 5.2 OWON SPM6053 Implementation

Implementation details (approximate; exact SCPI names from OWON manual):

* Connection: `pyserial` open on a configured port (e.g., `/dev/ttyUSB0`).
* Identify: send `*IDN?` → parse response.
* Voltage set: e.g., `VSET1:<volts>` or equivalent.
* Current limit set: e.g., `ISET1:<amps>`.
* Output control: e.g., `OUT1:ON` / `OUT1:OFF`.
* Measurement:

  * Voltage: `MEAS:VOLT?` → float.
  * Current: `MEAS:CURR?` → float.

All SCPI calls should:

* be wrapped in a small helper that handles write/read and error mapping,
* raise custom exceptions on communication errors.

---

## 6. State Machine Implementation

### 6.1 Controller Class

```python
class ReformController:
    def __init__(self, instrument: Instrument, profile: CapacitorProfile):
        self.instrument = instrument
        self.profile = profile
        self.state = State.IDLE
        self.measurements: list[Measurement] = []
        self.transitions: list[StateTransition] = []
        self.steps: list[float] = []
        self.current_step_index: int = 0
        self.start_time: datetime | None = None
        self.step_start_time: datetime | None = None
        self.result: RunResult | None = None
        self.abort_flag: bool = False

    async def run(self):
        # Main async loop used by Textual to drive behavior
        self.start_time = datetime.now()
        while self.state not in (State.COMPLETE, State.FAIL_ABORT):
            await self._tick()
            await asyncio.sleep(0.5)

    async def _tick(self):
        # dispatch on self.state
        ...
```

### 6.2 Tick Handlers

Each state has a handler method, e.g.:

* `_handle_idle()`
* `_handle_connect_instrument()`
* `_handle_config_profile()`
* `_handle_ramp_to_step_v()`
* `_handle_soak_at_step_v()`
* `_handle_final_hold()`
* `_handle_discharge()`

Handlers:

* Perform SCPI actions.
* Append `Measurement` entries.
* Check for failure conditions (overcurrent, timeout, etc.).
* Call a `transition(to_state, reason)` helper.

### 6.3 Transition Helper

```python
    def transition(self, new_state: State, reason: str):
        now = datetime.now()
        self.transitions.append(StateTransition(
            timestamp=now,
            from_state=self.state,
            to_state=new_state,
            reason=reason,
        ))
        self.state = new_state
        if new_state in (State.RAMP_TO_STEP_V, State.SOAK_AT_STEP_V, State.FINAL_HOLD):
            self.step_start_time = now
```

### 6.4 Safety Logic

* Overcurrent detection:

  * if `i_meas >= profile.psu_current_limit * 0.95` for N consecutive samples → call `fail("overcurrent")`.
* Global timeout:

  * if `now - start_time > profile.global_timeout` → `fail("global timeout")`.
* Step timeout:

  * if `now - step_start_time > profile.max_soak_time_per_step` and leakage > limit → `fail("step timeout")`.

`fail(reason)` transitions to `FAIL_ABORT`, ensures we:

* set voltage to 0
* turn output OFF

---

## 7. Leakage Profiles & Thresholds

### 7.1 Representation

* Loaded from configuration (TOML/YAML) into a simple structure:

```python
@dataclass
class LeakageProfile:
    name: str
    bands: list[tuple[float, float]]  # (max_voltage, max_leakage_amps)

    def max_leakage(self, volts: float) -> float:
        for max_v, leak in self.bands:
            if volts <= max_v:
                return leak
        return self.bands[-1][1]
```

### 7.2 Aggressiveness Modifiers

* Aggressiveness adjusts:

  * `step_voltage`
  * `min_soak_time_per_step`
  * `max_soak_time_per_step`
  * Possibly scales `max_leakage` by a factor (e.g., conservative = 0.7x allowed leakage).

Implementation:

* A simple function that takes base config + `AgeCategory` + `Aggressiveness` and returns a concrete `CapacitorProfile` object.

---

## 8. Configuration System

### 8.1 Config File

Location:

* First check `$XDG_CONFIG_HOME/capacinator/config.toml`.
* Fallback: `~/.capacinator/config.toml`.

Example keys:

```toml
[serial]
port = "/dev/ttyUSB0"
baudrate = 9600

[defaults]
step_voltage = 50.0
min_soak_time_per_step = 300.0    # seconds
max_soak_time_per_step = 1800.0
final_hold_time = 3600.0
global_timeout = 7200.0
psu_current_limit = 0.001         # 1 mA

[leakage_profiles.normal]
"160" = 0.001
"250" = 0.0008
"350" = 0.0006
"450" = 0.0005
```

### 8.2 Loading

* At startup, load config into `AppConfig` object.
* Provide defaults if file missing or incomplete.
* UI `Settings` screen edits selected fields then writes them back to config file.

---

## 9. Logging Implementation

### 9.1 Run Logs

Each run creates a JSON log file in `logs/`:

```jsonc
{
  "profile": { ... },
  "result": { ... },
  "measurements": [
    {"t": 0.0,   "state": "RAMP_TO_STEP_V", "v_set": 10.0, "v_meas": 9.8,  "i_meas": 0.0009},
    {"t": 2.5,   "state": "RAMP_TO_STEP_V", ...},
    {"t": 30.0,  "state": "SOAK_AT_STEP_V", ...}
  ],
  "transitions": [
    {"t": 0.0,  "from": "IDLE", "to": "CONNECT_INSTRUMENT", "reason": "start"},
    {"t": 1.0,  "from": "CONNECT_INSTRUMENT", "to": "CONFIG_PROFILE", ...}
  ]
}
```

File name pattern:

* `YYYYMMDD_HHMMSS_run.json`.

### 9.2 Log API

```python
class RunLogger:
    def __init__(self, base_path: Path): ...

    def save(self, controller: ReformController) -> Path:
        # Read profile, result, measurements, transitions
        # Serialize to JSON, write file, return path
```

A thin wrapper used by the controller when entering `COMPLETE` or `FAIL_ABORT`.

---

## 10. Textual UI Integration

### 10.1 App & Screens

* `CapacinatorApp(App)` – main Textual app.
* Screens:

  * `MainMenuScreen`
  * `CapInputScreen`
  * `RunScreen`
  * `ResultScreen`
  * `LogViewerScreen` (optional)

The app holds:

* `app_config: AppConfig`
* `instrument: Instrument | None`
* `controller: ReformController | None`

### 10.2 Background Task for Controller

`RunScreen` will:

* Start `ReformController.run()` as an async task on enter.
* Subscribe to controller’s reactive properties (e.g., state, last measurement).
* Periodically refresh widgets from controller state.

Pseudo-code:

```python
class RunScreen(Screen):
    def on_mount(self):
        self.controller = self.app.controller
        self.update_task = self.set_interval(0.5, self.refresh_view)
        self.run_task = asyncio.create_task(self.controller.run())

    def refresh_view(self):
        m = self.controller.last_measurement
        # Update labels, progress bars, etc.

    async def on_key(self, event: Key):
        if event.key == "a":
            self.controller.abort_flag = True
```

The controller checks `abort_flag` in `_tick()` and transitions to `FAIL_ABORT` when set.

---

## 11. Error Handling Strategy

* All SCPI operations wrapped with try/except, mapping to `InstrumentError` exceptions.
* Controller catches instrument errors in `_tick()` and calls `fail("instrument error")`.
* UI displays a modal overlay with error details and then routes to Result screen.
* A final safety block in `main.py` ensures that on an unhandled exception, the app attempts to:

  * set PSU voltage to 0
  * turn output OFF

---

## 12. Performance & Polling

* Poll interval: 0.5–2.0 seconds (configurable) for measurement updates.
* SCPI commands are low rate; bandwidth is not a concern.
* CPU usage should be minimal; application is I/O bound.

---

## 13. Packaging & Entry Point

* Project managed by `uv`.
* Installable as an editable or regular package.
* Entry point in `pyproject.toml`:

```toml
[project.scripts]
capacinator = "capacinator.main:main"
```

`main()`:

* Parses minimal CLI flags (optional: `--config`, `--port`).
* Instantiates `CapacinatorApp` with config.
* Runs `app.run()`.

---

## 14. MVP Constraints

* Only OWON SPM6053 is supported.
* No external plotting or GUI beyond Textual.
* No multi-run batch automation.

These constraints keep the technical surface small, focusing implementation effort on:

* robust state machine,
* safe SCPI control,
* responsive Textual UI.

