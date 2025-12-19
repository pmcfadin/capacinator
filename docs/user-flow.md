# Capacinator – User Flow

This document describes the end-to-end user journeys through the Capacinator TUI for the MVP.

---

## 1. Primary Flow: Test & Reform Capacitor

### 1.1 Launch Application

1. User runs `capacinator` from the terminal.
2. App initializes Textual UI and attempts to detect the default PSU port (optional hint in status line).
3. **Screen shown:** Main Menu.

---

### 1.2 Main Menu

**Screen: Main Menu**

Visible elements:

* Title: "Capacinator"
* Options:

  * `1` – Test & Reform Capacitor
  * `2` – Quick Screening Test
  * `3` – View Previous Logs
  * `4` – Settings
  * `Q` – Quit
* Status line: PSU connection state (e.g., `PSU: Not connected` or `PSU: Connected @ /dev/ttyUSB0`).

**User action:**

* Selects `Test & Reform Capacitor` (press `1` or highlight + Enter).

**System reaction:**

* Transition to **Connect PSU flow**.

---

### 1.3 Connect PSU Flow

1. App transitions to a short "Connecting" overlay or inline status on the next screen.
2. System attempts to open serial/USB connection using configured/default port.
3. Sends `*IDN?` and validates that the instrument is OWON SPM6053.

**If success:**

* PSU status updates to `Connected (SPM6053)`.
* Flow continues to **Capacitor Input**.

**If failure:**

* Show error dialog:

  * "Unable to connect to PSU" or "Unexpected instrument response".
  * Options: `Retry`, `Change Port`, `Back to Main Menu`.
* On `Retry`: try connection again.
* On `Change Port`: show simple input for port name, then retry.
* On `Back`: return to Main Menu.

---

### 1.4 Capacitor Input Screen

**Screen: Capacitor Parameters**

Fields:

* Rated Voltage (V) – text input.
* Capacitance (µF) – text input.
* Target Voltage (V, optional) – text input (default = rated voltage).
* Age / Condition – dropdown: `Unknown`, `<10 years`, `10–20 years`, `>20 years`.
* Aggressiveness – dropdown: `Conservative`, `Normal`, `Fast`.

Buttons:

* `Start Reforming` (primary).
* `Cancel` (back to Main Menu).

**User actions:**

1. Enters/adjusts values.
2. Presses `Start Reforming`.

**Validation:**

* If a required field is missing or invalid:

  * Show inline error (e.g., "Rated voltage must be > 0").
  * Keep user on same screen.

**On success:**

* App constructs a `CapacitorProfile` (including derived step plan and limits).
* Show a **pre-run safety confirmation dialog**.

---

### 1.5 Safety Confirmation

Dialog text:

* Checklist items:

  * "Capacitor is correctly wired to PSU output."
  * "Polarity is correct."
  * "Capacitor was discharged before connection."
  * "Discharge resistor is available for end-of-test."

Options:

* `Confirm & Start`
* `Cancel`

**User action:**

* If `Confirm & Start` → start test.
* If `Cancel` → back to Capacitor Input Screen.

---

### 1.6 Run Screen – Live Test/Reform

**Screen: RunScreen**

Sections:

1. **Header**

   * Cap summary: `450V / 220µF / Normal`.
   * PSU: `SPM6053 @ /dev/ttyUSB0`.
2. **State & Step**

   * `State: RAMPING` / `SOAKING` / `FINAL_HOLD`.
   * `Step: 3 / 7`.
3. **Measurements**

   * Target Voltage.
   * Measured Voltage.
   * Leakage Current + trend arrow.
   * Current Limit.
4. **Time & Progress**

   * `Step Time: 00:02:17 / 00:05:00`.
   * `Total Time: 00:07:33 / 02:00:00`.
   * Progress bar for current step.
5. **Recent Readings**

   * Last N (e.g., 4–6) samples: `V / mA / State`.
6. **Controls (status line)**

   * `[A] Abort   [P] Pause/Resume   [L] Toggle Log View   [Q] Quit & Discharge`

**Background behavior:**

* State machine runs on a background task:

  * Ramps voltage.
  * Samples and logs readings.
  * Transitions between states.

**User interactions during run:**

* `P` – Pause/resume:

  * On Pause: PSU output set to 0 V but state machine in suspended mode.
  * On Resume: ramp back to last step voltage and continue.
* `A` – Abort:

  * Immediate transition to FAIL/Abort path.
  * PSU output off.
* `L` – Toggle compact live log pane:

  * Show more detailed scrolling logging, or hide to simplify view.
* `Q` – behaves like Abort but explicitly labeled.

**Automatic outcome:**

* When state machine finishes successfully → move to Discharge → then Result screen.
* When a failure condition is detected → move to Discharge → then Failure result.

---

### 1.7 Discharge Flow

When test finishes (PASS or FAIL):

1. PSU output is turned OFF by controller.
2. RunScreen or an overlay displays:

   * "Turn off PSU output" (already done).
   * "Attach discharge resistor across capacitor".
   * If possible: show measured voltage decreasing.
3. When measured voltage is below safe threshold (e.g., < 5 V) OR after a fixed delay:

   * Show "Safe to disconnect capacitor" message.
4. Automatically transition to Result screen after discharge completes.

User can acknowledge and continue.

---

### 1.8 Result Screen – PASS

**Screen: RunResultScreen (PASS)**

Content:

* Heading: `Reforming Complete – PASS`.
* Summary:

  * Final leakage at final voltage.
  * Total runtime.
  * Steps used.
* Log info:

  * "Log saved to: logs/2025-12-19_003214.json".
* Options:

  * `View Log`
  * `Return to Main Menu`

**User actions:**

* `View Log` → Log Viewer (if implemented) or text dump in a scrollable panel.
* `Return` → Main Menu.

---

### 1.9 Result Screen – FAIL / ABORTED

Similar layout to PASS, but:

* Heading: `Run Failed` or `Run Aborted`.
* Highlight failure reason:

  * e.g., `Leakage too high at 150V`, `Global timeout exceeded`, or `User aborted`.
* Same options: `View Log`, `Return to Main Menu`.

---

## 2. Alternate Flow: Quick Screening Test

### 2.1 From Main Menu

1. User selects `Quick Screening Test`.
2. PSU connection flow is reused if not already connected.
3. Input screen is simplified:

   * Required fields: Rated Voltage, Capacitance.
   * Optional: Age / Aggressiveness.
   * No final hold parameters; uses a shorter plan.

### 2.2 Screening Run

1. State machine runs a shorter sequence:

   * Ramp to a fraction of rated voltage (e.g., 20–30%).
   * Short soak.
   * Evaluate leakage trend.
2. Result summary classifies cap as:

   * `LIKELY GOOD – proceed to full reform`
   * `BORDERLINE – consider replacing`
   * `LIKELY BAD – do not use`
3. User can:

   * Start a full reform with same profile.
   * Return to menu.

---

## 3. View Logs Flow (Optional MVP+)

### 3.1 From Main Menu

1. User selects `View Previous Logs`.
2. Screen shows list of previous runs:

   * Date/time
   * Result
   * Cap summary (e.g., `450V / 220µF`).
3. User navigates with arrow keys and selects one.

### 3.2 Log Viewer Screen

* Display a scrollable table with rows of:

  * Time offset
  * Set V
  * Measured V
  * Current
  * State
* Provide options:

  * `Export to CSV` (write to a known path and show filename).
  * `Back`.

---

## 4. Settings Flow

### 4.1 From Main Menu

1. User selects `Settings`.

2. Simple settings screen:

   * Default serial port.
   * Global timing defaults.
   * Default leakage profile preset.

3. User edits fields and saves.

4. Settings are written to config file.

---

## 5. Error & Interrupt Flows

### 5.1 Instrument Error During Run

If the instrument stops responding or returns an error:

1. Controller immediately:

   * Turns output OFF.
   * Flags run as failed (`Instrument error`).
2. UI shows an overlay:

   * "Instrument error occurred. Output turned off."
   * `OK` → proceeds to failure Result screen.

### 5.2 User Abort

If user presses `A` or `Q` during run:

1. Controller:

   * Sets voltage to 0.
   * Turns output OFF.
2. Discharge instructions appear.
3. After discharge, failure/aborted Result screen is shown.

### 5.3 Application Crash Protection (Best-Effort)

* At each command, the controller attempts to keep PSU in a safe state.
* In case of unexpected exceptions, the program attempts one final:

  * `set_voltage(0)` + `output_off()`
  * then exits with a message in the terminal.

---

## 6. High-Level Journey Summary

1. **Start at Main Menu.**
2. **Connect to PSU** (explicit or implicit).
3. **Enter capacitor parameters** and confirm safety.
4. **Watch the live Run Screen** as the state machine ramps/soaks.
5. **Discharge** guided by the app.
6. **See PASS/FAIL result** with clear reason.
7. **Optionally view logs**.
8. **Return to Main Menu** or quit.

This flow keeps the MVP focused, predictable, and safe, while providing all the key touchpoints a bench user needs during capacitor reforming tests.

