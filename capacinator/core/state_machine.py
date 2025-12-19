"""State machine implementation for capacitor reform control."""

import asyncio
from datetime import datetime
from typing import TYPE_CHECKING

from capacinator.core.models import (
    CapacitorProfile,
    Measurement,
    RunResult,
    StateTransition,
    State,
    RunStatus,
)

if TYPE_CHECKING:
    from capacinator.instruments.base import Instrument


class ReformController:
    """Controls the capacitor reform process via state machine."""

    def __init__(self, instrument: "Instrument", profile: CapacitorProfile) -> None:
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

    async def run(self) -> None:
        """Main async loop to drive the state machine."""
        self.start_time = datetime.now()
        while self.state not in (State.COMPLETE, State.FAIL_ABORT):
            await self._tick()
            await asyncio.sleep(0.5)

    async def _tick(self) -> None:
        """Process one tick of the state machine."""
        # TODO: Implement state dispatch
        pass

    def transition(self, new_state: State, reason: str) -> None:
        """Transition to a new state."""
        now = datetime.now()
        self.transitions.append(
            StateTransition(
                timestamp=now,
                from_state=self.state,
                to_state=new_state,
                reason=reason,
            )
        )
        self.state = new_state
        if new_state in (State.RAMP_TO_STEP_V, State.SOAK_AT_STEP_V, State.FINAL_HOLD):
            self.step_start_time = now

    def fail(self, reason: str) -> None:
        """Transition to FAIL_ABORT state and ensure safe shutdown."""
        # TODO: Implement safe shutdown (output off, voltage to 0)
        self.transition(State.FAIL_ABORT, reason)
