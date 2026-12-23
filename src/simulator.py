"""Shared simulator: scores a schedule slot by slot (owner: Noor).

Stub from task N1. The names and signatures are the ones agreed in
SRS Section 11.1. The logic is added in N2.
"""

from __future__ import annotations

from dataclasses import dataclass

from src.model import Instance


@dataclass
class SimResult:
    """Result of simulating one (possibly partial) schedule."""

    cost: float             # Rs
    unserved_wh: float      # energy the battery could not supply in outages
    over_inverter_w: float  # sum of watts above inverter limit in outage slots
    over_grid_w: float      # sum of watts above sanctioned load
    violated_slots: int     # slots with any hard violation
    soc: list[float]        # battery state of charge per slot
    load: list[float]       # load in W per slot

    @property
    def feasible(self) -> bool:
        """True when no slot has a hard violation."""
        return self.violated_slots == 0


def load_profile(inst: Instance, assign: dict[int, int]) -> list[float]:
    """Return the load in W per slot: base load plus running tasks."""
    raise NotImplementedError("load_profile() is implemented in N2")


def simulate(inst: Instance, assign: dict[int, int]) -> SimResult:
    """Play the schedule through the day and return cost and violations.

    assign is {task_index: start_slot} and may be partial.
    """
    raise NotImplementedError("simulate() is implemented in N2")


def order_violations(inst: Instance, assign: dict[int, int]) -> int:
    """Return the number of broken precedence pairs."""
    raise NotImplementedError("order_violations() is implemented in N2")


def total_violations(
    inst: Instance, assign: dict[int, int], r: SimResult
) -> int:
    """Return r.violated_slots plus the broken precedence pairs."""
    raise NotImplementedError("total_violations() is implemented in N2")