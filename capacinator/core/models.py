"""Data models for Capacinator."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum, auto


class AgeCategory(Enum):
    """Age category of the capacitor."""

    UNKNOWN = "unknown"
    LT_10_YEARS = "lt_10_years"
    Y10_TO_20 = "10_to_20_years"
    GT_20_YEARS = "gt_20_years"


class Aggressiveness(Enum):
    """Reform aggressiveness level."""

    CONSERVATIVE = "conservative"
    NORMAL = "normal"
    FAST = "fast"


class RunStatus(Enum):
    """Final status of a reform run."""

    PASS = "pass"
    FAIL = "fail"
    ABORTED = "aborted"


class State(Enum):
    """State machine states."""

    IDLE = auto()
    CONNECT_INSTRUMENT = auto()
    CONFIG_PROFILE = auto()
    RAMP_TO_STEP_V = auto()
    SOAK_AT_STEP_V = auto()
    FINAL_HOLD = auto()
    DISCHARGE = auto()
    COMPLETE = auto()
    FAIL_ABORT = auto()


@dataclass
class CapacitorProfile:
    """Parameters for a capacitor test/reform run."""

    id: str
    rated_voltage: float
    capacitance_uf: float
    target_voltage: float
    age_category: AgeCategory
    aggressiveness: Aggressiveness

    step_voltage: float
    min_soak_time_per_step: float
    max_soak_time_per_step: float
    final_hold_time: float
    global_timeout: float

    psu_current_limit: float
    leakage_profile_name: str


@dataclass
class RunResult:
    """Result of a completed reform run."""

    status: RunStatus
    reason: str
    final_voltage: float
    final_leakage: float
    final_step_index: int
    start_time: datetime
    end_time: datetime


@dataclass
class Measurement:
    """A single measurement sample."""

    timestamp: datetime
    state: State
    v_set: float
    v_meas: float
    i_meas: float


@dataclass
class StateTransition:
    """Record of a state transition."""

    timestamp: datetime
    from_state: State
    to_state: State
    reason: str
