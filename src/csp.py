"""CSP solver: backtracking search over task start slots (owner: Ali).

Tasks are given a start slot one at a time. After each choice the shared
simulator checks the partial schedule. If a rule is broken, the choice is
undone and the next slot is tried. This is safe because adding a task only
adds load, so a broken partial schedule can never be repaired later.

Done so far: plain backtracking (A2). Still to come: MRV + forward checking
(A3) and least-cost ordering + branch-and-bound (A4).
"""

from __future__ import annotations

import time

from src.model import Instance
from src.simulator import SimResult, order_violations, simulate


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
    r = simulate(inst, assign)
    ok = r.feasible and order_violations(inst, assign) == 0
    return ok, r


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

    Raises:
        NotImplementedError: if a switch is on that is not written yet.
    """
    if mrv or fc:
        raise NotImplementedError("mrv and fc are added in A3; pass False")
    if lcv or bnb:
        raise NotImplementedError("lcv and bnb are added in A4; pass False")

    start_time = time.perf_counter()
    domains = [task.domain() for task in inst.tasks]
    n = len(domains)
    result = {
        "assign": None,
        "cost": float("inf"),
        "status": "complete",
        "runtime": 0.0,
        "first_solution_s": None,
        "nodes": 0,
        "evals": 0,
    }

    def elapsed() -> float:
        return time.perf_counter() - start_time

    def check(assign: dict[int, int]) -> tuple[bool, SimResult]:
        """Run consistent(), but only if there is time left."""
        if elapsed() >= time_limit:
            raise Timeout
        result["evals"] += 1
        return consistent(inst, assign)

    def backtrack(assign: dict[int, int], cost: float) -> bool:
        """Extend a consistent schedule. Return True to stop the search."""
        result["nodes"] += 1
        if len(assign) == n:
            result["assign"] = assign.copy()
            result["cost"] = cost
            result["first_solution_s"] = elapsed()
            return True

        i = len(assign)  # next free task, in list order
        for slot in domains[i]:
            assign[i] = slot
            ok, r = check(assign)
            if ok and backtrack(assign, r.cost):
                return True
            del assign[i]
        return False

    try:
        # The base load alone may already break a rule.
        ok, r = check({})
        if ok:
            backtrack({}, r.cost)
    except Timeout:
        result["status"] = "timeout"

    result["runtime"] = elapsed()
    return result
