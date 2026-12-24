"""CSP solver: backtracking search over task start slots (owner: Ali).

Tasks are given a start slot one at a time. After each choice the shared
simulator checks the partial schedule. If a rule is broken, the choice is
undone and the next slot is tried. This is safe because adding a task only
adds load, so a broken partial schedule can never be repaired later.

Adding a task also never lowers the cost, so the cost of a partial schedule
is a lower bound for every way to finish it. Branch-and-bound uses this.

Four switches turn on MRV, forward checking, least-cost ordering and
branch-and-bound.
"""

from __future__ import annotations

import time
from collections.abc import Iterator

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


# Two costs closer than this (Rs) count as equal, so rounding errors do not
# make the search visit schedules that are not really cheaper.
COST_TOL = 1e-9

# Start slots of one task. Each slot maps to the cost of the partial schedule
# with the task placed there, or None if that is not worked out yet.
Domain = dict[int, float | None]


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


def pick_task(
    inst: Instance, assign: dict[int, int], domains: list[Domain]
) -> int:
    """Return the free task with the fewest start slots left (MRV).

    Ties go to the task with the most precedence links, then to the one with
    the highest power, then to the first in the list (FR-CSP-04).
    """
    def rank(i: int) -> tuple:
        links = sum(i in pair for pair in inst.precedence)
        return len(domains[i]), -links, -inst.tasks[i].power_w, i

    return min((i for i in range(len(domains)) if i not in assign), key=rank)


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
    start_time = time.perf_counter()
    n = len(inst.tasks)
    # most load allowed in each slot
    cap_w = [
        inst.battery.inverter_w if out else inst.grid_cap_w
        for out in inst.outage
    ]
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

    def too_expensive(cost: float) -> bool:
        """True if this partial cost cannot lead to a cheaper schedule."""
        return bnb and cost >= result["cost"] - COST_TOL

    def add_load(load: list[float], i: int, slot: int) -> list[float]:
        """Return a copy of load with task i running from slot."""
        task = inst.tasks[i]
        new_load = load.copy()
        for t in range(slot, slot + task.duration):
            new_load[t] += task.power_w
        return new_load

    def try_slot(
        assign: dict[int, int], load: list[float], i: int, slot: int
    ) -> float | None:
        """Return the cost with task i added at slot, or None if not allowed.

        The quick checks (load limits, task order) come first, so the
        simulator only runs when they pass.
        """
        task = inst.tasks[i]
        for t in range(slot, slot + task.duration):
            if load[t] + task.power_w > cap_w[t]:
                return None
        trial = {**assign, i: slot}
        if order_violations(inst, trial) > 0:
            return None
        ok, r = check(trial)
        return r.cost if ok else None

    def forward_check(
        assign: dict[int, int], load: list[float], domains: list[Domain]
    ) -> list[Domain] | None:
        """Keep only the start slots that still work for each free task.

        With bnb on, slots that are already too expensive are dropped too.
        Return the new domains, or None if some task has no slot left.
        """
        new_domains = list(domains)
        for j in range(n):
            if j in assign:
                continue
            left = {}
            for slot, old_cost in domains[j].items():
                if old_cost is not None and too_expensive(old_cost):
                    continue  # the cost can only go up from here
                cost = try_slot(assign, load, j, slot)
                if cost is not None and not too_expensive(cost):
                    left[slot] = cost
            if not left:
                return None
            new_domains[j] = left
        return new_domains

    def options(
        assign: dict[int, int], load: list[float], i: int, domain: Domain
    ) -> Iterator[tuple[int, float]]:
        """Yield (slot, cost) for each allowed start slot of task i.

        Costs saved by forward checking are used again, not simulated twice.
        """
        for slot, cost in domain.items():
            if cost is None:
                cost = try_slot(assign, load, i, slot)
            if cost is not None:
                yield slot, cost

    def backtrack(
        assign: dict[int, int],
        load: list[float],
        domains: list[Domain],
        cost: float,
    ) -> bool:
        """Extend a consistent schedule. Return True to stop the search."""
        result["nodes"] += 1
        if len(assign) == n:
            result["assign"] = dict(sorted(assign.items()))
            result["cost"] = cost
            if result["first_solution_s"] is None:
                result["first_solution_s"] = elapsed()
            return not bnb  # without bnb, the first schedule is enough

        if mrv:
            i = pick_task(inst, assign, domains)
        else:
            i = len(assign)  # next free task, in list order

        choices = options(assign, load, i, domains[i])
        if lcv:
            choices = sorted(choices, key=lambda choice: choice[1])

        for slot, new_cost in choices:
            if too_expensive(new_cost):
                continue
            new_assign = {**assign, i: slot}
            new_load = add_load(load, i, slot)
            new_domains = domains
            if fc:
                new_domains = forward_check(new_assign, new_load, domains)
                if new_domains is None:
                    continue
            if backtrack(new_assign, new_load, new_domains, new_cost):
                return True
        return False

    try:
        # The base load alone may already break a rule.
        ok, r = check({})
        if ok:
            all_domains = [dict.fromkeys(t.domain()) for t in inst.tasks]
            backtrack({}, list(inst.base_w), all_domains, r.cost)
    except Timeout:
        result["status"] = "timeout"

    result["runtime"] = elapsed()
    return result
