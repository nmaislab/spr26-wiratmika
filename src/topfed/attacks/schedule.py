"""Attack schedules: when a malicious client actually misbehaves.

TODO: add ``SingleShotAttack`` (active on one chosen round only) and
``IntermittentAttack`` (active on a random subset of rounds) once the
intermittent/adaptive attack row is implemented.
"""

from __future__ import annotations

from dataclasses import dataclass

from topfed.core.types import RoundContext


@dataclass(frozen=True, slots=True)
class AlwaysAttack:
    """Active on every round the client is sampled."""

    def is_active(self, ctx: RoundContext) -> bool:  # noqa: ARG002
        return True
