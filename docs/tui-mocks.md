# Capacinator TUI Mocks (Midnight Commander / Norton Style)

These are ASCII mockups representing the major screens of the Capacinator MVP in a retro, Norton Commander / Midnight Commander style.

---

## Main Menu

```
┌──────────────────────────────────────────────────────────┐
│                      CAPACINATOR v0.1                    │
│                 Automated Capacitor Reforming             │
├──────────────────────────────────────────────────────────┤
│                                                          │
│   [1]  Test & Reform Capacitor                           │
│   [2]  Quick Screening Test                              │
│   [3]  View Previous Logs                                │
│   [4]  Settings                                          │
│                                                          │
│   [Q]  Quit                                              │
│                                                          │
├──────────────────────────────────────────────────────────┤
│ PSU: Disconnected                                        │
└──────────────────────────────────────────────────────────┘
```

---

## Capacitor Input Screen

```
┌──────────────────────────────────────────────────────────┐
│                   Capacitor Parameters                    │
├──────────────────────────────────────────────────────────┤
│ Rated Voltage (V):        [     450      ]                │
│ Capacitance (µF):         [     220      ]                │
│ Target Voltage (optional):[     425      ]                │
│ Age / Condition:          [ Unknown    v ]               │
│ Aggressiveness:           [ Normal     v ]               │
│                                                          │
│ [ Start Reforming ]      [ Cancel ]                       │
│                                                          │
├──────────────────────────────────────────────────────────┤
│ Hints: Target voltage defaults to rated value.            │
└──────────────────────────────────────────────────────────┘
```

---

## Live Run Screen

```
┌──────────────────────────────────────────────────────────┐
│ CAPACINATOR — Reforming Run                              │
├──────────────────────────────────────────────────────────┤
│ Cap: 450V / 220µF / Normal                               │
│ PSU: SPM6053 @ /dev/ttyUSB0  |  State: SOAK (Step 3 / 7) │
│                                                          │
│ Target Voltage:     150.0 V                              │
│ Measured Voltage:   148.9 V                              │
│ Leakage Current:     0.42 mA   ↓                         │
│ Current Limit:       1.00 mA                              │
│                                                          │
│ Step Time:      00:02:17  /  00:05:00                     │
│ Total Time:     00:07:33  /  02:00:00                     │
│                                                          │
│ Step Progress:  [███████████████░░░░░░░░░░░░░]            │
│                                                          │
│ Recent Readings:                                          │
│   148.7 / 0.48   148.8 / 0.46   148.9 / 0.44   148.9 / 0.42 │
│                                                          │
├──────────────────────────────────────────────────────────┤
│ [A] Abort   [P] Pause/Resume   [L] Log   [Q] Quit & Disch │
└──────────────────────────────────────────────────────────┘
```

---

## Result Screen — PASS

```
┌──────────────────────────────────────────────────────────┐
│                   Reforming Complete — PASS              │
├──────────────────────────────────────────────────────────┤
│ Final Leakage: 0.31 mA @ 450V                            │
│ Total Time:    01:43:02                                  │
│ Steps:         7                                         │
│                                                          │
│ Log saved: logs/2025-12-19_003214.json                   │
│                                                          │
│ [ View Log ]                [ Return to Menu ]           │
└──────────────────────────────────────────────────────────┘
```

---

## Result Screen — FAIL

```
┌──────────────────────────────────────────────────────────┐
│                   Reforming Failed                        │
├──────────────────────────────────────────────────────────┤
│ Reason: Leakage too high at 150V                         │
│ Total Time: 00:12:44                                     │
│ Step Reached: 3 / 7                                      │
│                                                          │
│ Log saved: logs/2025-12-19_003214.json                   │
│                                                          │
│ [ View Log ]                [ Return to Menu ]           │
└──────────────────────────────────────────────────────────┘
```

---

## Discharge Instruction Overlay

```
┌──────────────────────────────────────────────────────────┐
│                 SAFE DISCHARGE REQUIRED                  │
├──────────────────────────────────────────────────────────┤
│ PSU output is OFF.                                       │
│ Attach discharge resistor across capacitor terminals.    │
│                                                          │
│ Measured Voltage:  12.3 V                                │
│                                                          │
│ Will proceed automatically when < 5V.                    │
│                                                          │
│ [ Confirm Manual Discharge ]                              │
└──────────────────────────────────────────────────────────┘
```

---

## Quick Screening Result Screen

```
┌──────────────────────────────────────────────────────────┐
│ Quick Screening Result                                    │
├──────────────────────────────────────────────────────────┤
│ Likely Status:  LIKELY GOOD                               │
│                                                          │
│ Leakage trend acceptable at 20% rated voltage.            │
│                                                          │
│ [ Proceed to Full Reform ]  [ Return to Menu ]            │
└──────────────────────────────────────────────────────────┘
```

---

These mocks are intentionally minimal, keyboard-driven, and stylistically similar to Norton/Midnight Commander, while clearly conveying all required information for the MVP TUI.

