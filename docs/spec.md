# Capacinator – Automated Capacitor Reforming Tool

## 1. Purpose & Scope

Capacinator is a Python-based, text-UI (Textual) application that controls an OWON SPM6053 programmable DC power supply over SCPI to:

1. **Test** large electrolytic capacitors from retro equipment for basic health (screening).
2. **Reform** electrolytic capacitors by slowly ramping and holding voltage under strict current limits.
3. **Log** all relevant telemetry (voltage, current, state transitions, outcomes) for later review.

This document defines the **MVP specification** for Capacinator, including behavior, state machine, UI design, configuration, and system boundaries.

---

## 2. Target Hardware & Environment

### 2.1 Power Supply

* **Model:** OWON SPM6053 (primary target)
* **Interface:** USB (appears as serial or USBTMC, depending on driver/OS)
* **Protocol:** SCPI subset as defined by OWON SPM series programming manual.

### 2.2 Host System

* **OS:** Linux and macOS (Windows support is a stretch goal, not required for MVP).
* **Language:** Python (3.11+ recommended).
* **Package/Env Manager:** `uv` (for dependency and environment management).
* **Terminal Requirements:** Standard 80x25 text terminal compatible with Textual.

### 2.3 Dependencies (MVP)

* `textual` – TUI framework.
* `pyserial` (or equivalent) – serial communication with SPM6053.
* `pydantic` or `dataclasses` – configuration and domain models (optional but recommended).
* `tomli` / `tomllib` or `pyyaml` – configuration files (optional for MVP, required for profiles).

---

## 3. Core Concepts & Domain Model

### 3.1 Capacitor Profile

A **Capacitor Profile** captures all user-supplied and derived parameters used to run a test/reform cycle.

Fields:

* `id` (string): generated identifier for this test run (e.g., timestamp-based).
* `rated_voltage` (float, V): manufacturer-rated DC voltage.
* `capacitance` (float, µF): nameplate capacitance value.
* `age_category` (enum): `UNKNOWN`, `<10_YEARS`, `10_TO_20_YEARS`, `>20_YEARS`.
* `aggressiveness` (enum): `CONSERVATIVE`, `NORMAL`, `FAST`.
* `target_voltage` (float, V, optional): if set, final reform target; defaults to `rated_voltage`.
* `max_leakage_profile` (lookup or function): max leakage vs voltage, derived from presets and/or age.
* `psu_current_limit` (float, A): hard current limit set on PSU.
* `step_voltage` (float, V): nominal voltage increment per step.
* `min_soak_time_per_step` (float, seconds): minimum time to remain at each step.
* `max_soak_time_per_step` (float, seconds): maximum time allowed to try to reach acceptable leakage at each step.
* `final_hold_time` (float, seconds): hold time at final target voltage.
* `global_timeout` (float, seconds): max allowed total time.

### 3.2 Instrument Abstraction

An `Instrument` abstraction encapsulates SCPI communication.

Interface (for SPM6053 implementation):

* `connect(port: str) -> None`
* `disconnect() -> None`
* `identify() -> str`  // *IDN? check
* `set_voltage(v: float) -> None`
* `set_current_limit(i: float) -> None`
* `output_on() -> None`
* `output_off() -> None`
* `measure_voltage() -> float`
* `measure_current() -> float`
* `get_errors() -> list[str]` (optional; uses SCPI error query if available)

For MVP, only one concrete implementation is required:

* `OwonSpm6053Instrument(Instrument)`

### 3.3 Test Run

A **Test Run** represents a single execution of Capacinator’s state machine for one capacitor.

Fields:

* `profile: CapacitorProfile`
* `start_time: datetime`
* `end_time: datetime | None`
* `state_history: list[StateTransition]`
* `measurements: list[Measurement]`
* `result: RunResult | None`

`StateTransition`:

* `timestamp: datetime`
* `from_state: State`
* `to_state: State`
* `reason: str`

`Measurement`:

* `timestamp: datetime`
* `state: State`
* `v_set: float`
* `v_meas: float`
* `i_meas: float`

`RunResult`:

* `status: enum = PASS | FAIL | ABORTED`
* `reason: str`
* `final_voltage: float`
* `final_leakage: float`
* `final_step_index: int`

---

## 4. State Machine Specification

### 4.1 States

The state machine drives the PSU and enforces the reforming procedure.

States:

* `IDLE`
* `CONNECT_INSTRUMENT`
* `CONFIG_PROFILE`
* `RAMP_TO_STEP_V`
* `SOAK_AT_STEP_V`
* `FINAL_HOLD`
* `DISCHARGE`
* `COMPLETE`
* `FAIL_ABORT`

### 4.2 Events

Events that cause transitions:

* `EV_START_RUN` – user initiated test/reform.
* `EV_INSTRUMENT_CONNECTED`
* `EV_INSTRUMENT_ERROR`
* `EV_RAMP_REACHED_STEP`
* `EV_OVER_CURRENT`
* `EV_LEAKAGE_ACCEPTABLE_AT_STEP`
* `EV_LEAKAGE_UNACCEPTABLE_AT_STEP_TIMEOUT`
* `EV_GLOBAL_TIMEOUT`
* `EV_FINAL_HOLD_COMPLETE`
* `EV_DISCHARGE_COMPLETE`
* `EV_ABORT_USER`

### 4.3 State Definitions & Transitions

#### IDLE

* **Entry:** No active run, waiting for user input.
* **On `EV_START_RUN`:**

  * Transition → `CONNECT_INSTRUMENT`.

#### CONNECT_INSTRUMENT

* **Actions:**

  * Open serial/USB connection.
  * Send `*IDN?` and verify response contains `OWON` and `SPM6053`.
* **Transitions:**

  * On success → `CONFIG_PROFILE` (event `EV_INSTRUMENT_CONNECTED`).
  * On failure → `FAIL_ABORT` with reason `Instrument not reachable` or `Unexpected IDN`.

#### CONFIG_PROFILE

* **Actions:**

  * Ensure PSU output OFF.
  * Set `V_set = 0`.
  * Set `I_limit = profile.psu_current_limit`.
  * Build list of voltage steps from 0 to `target_voltage` using `step_voltage`.
  * Initialize timers (`global_timeout`, per-step timers).
* **Transitions:**

  * Immediately → `RAMP_TO_STEP_V` for first non-zero step.

#### RAMP_TO_STEP_V

* **Purpose:** Controlled increase of PSU voltage to target step voltage.
* **Actions:**

  * Determine `V_step` = current step voltage.
  * Apply ramp strategy (step increments, e.g., 5 V per second) until `V_set` reaches `V_step`.
  * After each increment:

    * Read `v_meas`, `i_meas`; log measurement.
    * Check overcurrent and timeout conditions.
* **Failure Conditions:**

  * `i_meas` ≥ soft threshold (e.g., 95% of `I_limit`) for more than N consecutive samples → `EV_OVER_CURRENT` → `FAIL_ABORT`.
  * Instrument communication error → `EV_INSTRUMENT_ERROR` → `FAIL_ABORT`.
* **Success Condition:**

  * `v_meas` within tolerance of `V_step` (e.g., ±1 V) for at least one measurement → `EV_RAMP_REACHED_STEP` → `SOAK_AT_STEP_V`.

#### SOAK_AT_STEP_V

* **Purpose:** Allow dielectric to reform at a given step voltage.
* **Actions:**

  * Start `step_timer` and note `global_timer`.
  * At fixed interval (e.g., every 2–5 seconds):

    * Sample `v_meas`, `i_meas`.
    * Append to measurements.
    * Optionally compute simple trend (e.g., last N currents to classify ↑/→/↓).
  * Compare `i_meas` against `max_leakage_profile[V_step]`.
* **Success Condition:**

  * `i_meas <= max_leakage_profile[V_step]` AND `step_timer >= min_soak_time_per_step` → `EV_LEAKAGE_ACCEPTABLE_AT_STEP`.

    * If `V_step` is final step (>= `target_voltage`) → `FINAL_HOLD`.
    * Else → next step: `RAMP_TO_STEP_V`.
* **Failure Conditions:**

  * `i_meas` close to `I_limit` for too long → `EV_OVER_CURRENT` → `FAIL_ABORT`.
  * `step_timer > max_soak_time_per_step` and leakage still > allowed → `EV_LEAKAGE_UNACCEPTABLE_AT_STEP_TIMEOUT` → `FAIL_ABORT`.
  * `global_timer > global_timeout` → `EV_GLOBAL_TIMEOUT` → `FAIL_ABORT`.
  * Instrument error → `EV_INSTRUMENT_ERROR` → `FAIL_ABORT`.

#### FINAL_HOLD

* **Purpose:** Confirm cap stability at target voltage.
* **Actions:**

  * Maintain `V_set = target_voltage`.
  * Sample `v_meas`, `i_meas` at regular interval.
  * Record entire hold period.
* **Success Condition:**

  * `final_hold_time` elapsed AND leakage never exceeded `max_leakage_profile[target_voltage]` AND no upward trend requiring abort → `EV_FINAL_HOLD_COMPLETE` → `DISCHARGE`.
* **Failure Conditions:**

  * Same as SOAK (overcurrent, leakage too high, global timeout, instrument error) → `FAIL_ABORT`.

#### DISCHARGE

* **Purpose:** Safely reduce capacitor voltage to near-zero.
* **Actions (MVP):**

  * Turn PSU output OFF.
  * Display on-screen instructions to ensure external discharge resistor is connected.
  * Periodically read `v_meas` (if possible) until below threshold (e.g., < 5 V), or wait fixed time.
* **Success Condition:**

  * `v_meas < safe_threshold` or user confirms manual discharge → `EV_DISCHARGE_COMPLETE`.
* **Transitions:**

  * If previous state was `FINAL_HOLD` → `COMPLETE`.
  * If previous state was `FAIL_ABORT` → remain `FAIL_ABORT` logically but show termination message.

#### COMPLETE

* **Purpose:** End state for successful runs.
* **Actions:**

  * Mark `RunResult.status = PASS`.
  * Save logs.
  * Present summary to user.
  * Wait for user input to return to `IDLE`.

#### FAIL_ABORT

* **Purpose:** End state for failed or aborted runs.
* **Actions:**

  * Ensure PSU output is OFF.
  * Attempt safe discharge sequence via `DISCHARGE`.
  * Set `RunResult.status = FAIL` or `ABORTED` with reason.
  * Save logs.
  * Present failure summary to user.

---

## 5. Safety Requirements

Capacinator must:

1. **Never** exceed the configured PSU current limit.
2. Immediately shut down (output OFF) on:

   * instrument communication errors,
   * unexpected SCPI errors,
   * detected overcurrent conditions.
3. Provide a **user-triggered emergency stop** keybinding (`A`/`Ctrl-C`) that:

   * sets voltage to 0,
   * turns output OFF,
   * moves to discharge messaging.
4. Require explicit user confirmation that the capacitor is correctly wired, discharged, and polarity is correct before starting.
5. Provide visible indication on the UI any time PSU output is ON.

---

## 6. User Interface (Textual)

### 6.1 Screens Overview

MVP screens:

1. `MainMenuScreen`
2. `CapInputScreen`
3. `RunScreen` (live test/reform)
4. `ResultScreen` (PASS/FAIL summary)
5. `LogViewerScreen` (optional MVP+)

### 6.2 Main Menu

Elements:

* Title and version (Capacinator v0.1).
* Options list:

  * `Test & Reform Capacitor`
  * `Quick Screening Test`
  * `View Previous Logs`
  * `Settings`
  * `Quit`
* Status line: PSU connectivity (`Connected` / `Disconnected`).

Navigation:

* Arrow keys or single-letter hotkeys.
* Enter to select.

### 6.3 Cap Input Screen

Elements:

* Text inputs:

  * Rated Voltage (V)
  * Capacitance (µF)
  * Optional Target Voltage (V)
* Dropdowns:

  * Age category
  * Aggressiveness profile
* Buttons:

  * `Start Reforming`
  * `Cancel`

Validation:

* Rated voltage must be > 0.
* Capacitance must be > 0.
* Target voltage must be <= rated voltage.
* Show inline error messages near invalid fields.

### 6.4 Run Screen (Live)

Layout (conceptual):

* Header with cap and PSU info.
* Current state and step index.
* Measurements block:

  * Target Voltage
  * Measured Voltage
  * Leakage Current (with trend arrow)
  * Current Limit
* Timing block:

  * Step elapsed / max step time
  * Total elapsed / global timeout
* Progress bar representing current step relative to total steps.
* Recent readings (rolling row or list of last N values).
* Status line with keybindings:

  * `[A] Abort   [P] Pause   [L] Live Log   [Q] Quit & Discharge`

Update model:

* The state machine runs in an async/background task.
* UI subscribes to state and measurement changes via reactive fields.
* Refresh frequency: ~2–5 times per second (configurable).

### 6.5 Result Screen

Elements:

* Result: `PASS` or `FAIL` / `ABORTED` (highlighted).
* Summary stats:

  * Final leakage at final voltage.
  * Total reform time.
  * Final step reached.
  * Failure reason (if applicable).
* Path to log file.
* Options:

  * `View Log`
  * `Return to Menu`

### 6.6 Log Viewer Screen (Optional MVP+)

Elements:

* Table of measurements:

  * Time offset
  * Set voltage
  * Measured voltage
  * Current
  * State
* Navigation:

  * Scroll up/down.
  * Filter by state (optional, later).
* Actions:

  * `Export` (e.g., write CSV/JSON file path to screen).
  * `Back`.

---

## 7. Configuration & Profiles

### 7.1 Global Configuration File

A simple TOML or YAML file (e.g., `~/.capacinator/config.toml`) containing:

* Serial port defaults (e.g., `/dev/ttyUSB0`).
* Default leakage profiles for typical caps (by voltage range and age category).
* Default timing and step parameters:

  * `step_voltage`
  * `min_soak_time_per_step`
  * `max_soak_time_per_step`
  * `final_hold_time`
  * `global_timeout`
* UI preferences (update frequency, etc.).

### 7.2 Leakage Profiles

Represented as a simple mapping (conceptual example):

```toml
[leakage_profiles.normal]
"<=160V" = 0.001   # 1 mA max at 160V
"<=250V" = 0.0008  # 0.8 mA
"<=350V" = 0.0006
"<=450V" = 0.0005
```

These can be turned into a function `max_leakage_profile(V)` that interpolates or picks the appropriate band.

Aggressiveness and age category modify:

* step size,
* soak time,
* allowed max leakage (more conservative = smaller allowed leakage and/or longer time).

---

## 8. Logging & Persistence

### 8.1 Log Format

Per test run, write a structured log file (JSON or CSV+metadata) to `logs/` folder.

Minimum contents:

* Metadata:

  * cap profile fields
  * start/end timestamps
  * result summary
* Measurement data:

  * time offset (s)
  * state
  * `v_set`
  * `v_meas`
  * `i_meas`

### 8.2 Naming Convention

Suggested: `YYYYMMDD_HHMMSS_capacinator_run.json` or similar, using run start time.

### 8.3 Error Logging

In case of instrument or system errors, write a separate error log entry (or include `errors` section) indicating:

* SCPI command sent
* Response/error received
* Exception traceback (if applicable)

---

## 9. Development Plan (MVP)

### Phase 1 – Core Backend

1. Create `OwonSpm6053Instrument` with connect/identify/set/measure methods.
2. Implement a simple script (no TUI) that:

   * connects to PSU,
   * ramps voltage,
   * reads voltage/current,
   * prints measurements.
3. Validate communication and basic control on bench.

### Phase 2 – State Machine & CLI Loop

1. Implement state machine as a pure Python controller (no UI):

   * states, events, transitions, timers.
   * simple CLI prints for progress.
2. Implement logging of measurements and final result.
3. Validate reform behavior manually on a test capacitor.

### Phase 3 – Textual UI Integration

1. Wrap the state machine in a Textual app:

   * `MainMenuScreen`, `CapInputScreen`, `RunScreen`, `ResultScreen`.
2. Bind state/measurement updates to reactive UI widgets.
3. Add emergency stop keybinding.

### Phase 4 – Config & Polishing

1. Add configuration file support (TOML/YAML).
2. Implement configurable leakage profiles and timing.
3. Add log viewer (if time allows).
4. Package with `uv` commands for installation and running.

---

## 10. Non-Goals for MVP

The following are explicitly out of scope for the MVP:

* Support for instruments other than OWON SPM6053.
* Graphical plotting (e.g., ASCII charts or real-time graphs) beyond basic progress bar and text updates.
* ESR/DF measurement or frequency-domain characterization.
* Automated hardware-controlled discharge networks.
* Network/socket control of remote PSUs.
* Multi-capacitor batch processing.

These features may be considered in future iterations.

---

## 11. Future Enhancements (Post-MVP)

* Multi-instrument abstraction (Rigol, Keysight, etc.).
* Saved capacitor profiles library and tagging (e.g., "Marantz receiver main filter cap #1").
* Advanced analytics:

  * plotting leakage vs time
  * capacitance estimation from charge curves.
* Automated decision heuristics per manufacturer specs (if known).
* Integration with a small web UI for remote monitoring.
* Plug-in architecture for different reforming strategies.

---

## 12. Summary

Capacinator MVP is a focused tool: given a large electrolytic capacitor and an OWON SPM6053, it safely and automatically ramps voltage, monitors leakage, and decides whether the capacitor is serviceable. The core pillars are:

* robust **state machine**,
* strict **safety constraints**,
* clear **Textual-based TUI**, and
* reliable **logging**.

This spec defines the minimum necessary behavior and structure to make Capacinator a genuinely useful bench tool for retro electronics work while leaving ample room for evolution in future versions.

