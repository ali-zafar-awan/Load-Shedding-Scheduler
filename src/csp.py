"""CSP solver: backtracking search over task start slots (owner: Ali).

Stub from task A1. The signatures and result keys below are the ones agreed
in SRS Section 11.1, so teammates can import and code against them now.
The search itself is added in A2 (plain backtracking), A3 (MRV + forward
checking) and A4 (least-cost ordering + branch-and-bound).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    # Only for type hints, so this file imports before Z1 and N1 are merged.
    from src.model import Instance
    from src.simulator import SimResult


# Keys of the dict returned by solve_csp() (SRS 11.1.4).
RESULT_KEYS = (
    "assign",            # dict[int, int] {task_index: start_slot}, or None if no schedule
    "cost",              # Rs; float("inf") if no schedule
    "status",            # "complete" or "timeout"
    "runtime",           # seconds for the whole search
    "first_solution_s",  # seconds until the first complete schedule, or None
    "nodes",             # backtracking nodes expanded
    "evals",             # calls to the simulator
)


class Timeout(Exception):
    """Raised inside the search when time_limit is reached."""


def consistent(inst: Instance, assign: dict[int, int]) -> tuple[bool, SimResult]:
    """Check a (possibly partial) schedule with the shared simulator.

    A schedule is consistent when it is feasible (no violated slots) and has
    no broken precedence pair (FR-CSP-02).

    Returns:
        (ok, r): ok is True if consistent; r is the SimResult of simulate().
    """
    raise NotImplementedError("consistent() is implemented in A2")


def solve_csp(
    inst: Instance,
    time_limit: float = 60.0,
    mrv: bool = True,
    fc: bool = True,
    lcv: bool = True,
    bnb: bool = True,
) -> dict:
    """Find the cheapest schedule that breaks no hard constraint.

    Args:
        inst: the problem instance.
        time_limit: stop after this many seconds and return the best so far.
        mrv: pick the task with the fewest legal start slots (degree tie-break).
        fc: forward checking after each assignment.
        lcv: try start slots in order of least marginal grid cost.
        bnb: branch-and-bound; keep searching for the cheapest schedule.
            With bnb=False the search stops at the first solution.

    Returns:
        A dict with exactly the keys in RESULT_KEYS.
        status == "complete" and assign is None means proven infeasible.
    """
    raise NotImplementedError("solve_csp() is implemented in A2 to A4")
