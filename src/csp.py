"""CSP solver: backtracking search over task start slots (owner: Ali).

Tasks are given a start slot one at a time. After each choice the shared
simulator checks the partial schedule. If a rule is broken, the choice is
undone and the next slot is tried. This is safe because adding a task only
adds load, so a broken partial schedule can never be repaired later.

Adding a task also never lowers the cost, so the cost of a partial schedule
is a lower bound for every way to finish it. Branch-and-bound uses this. It
also adds the least that each task still to be placed must cost.

Four switches turn on MRV, forward checking, least-cost ordering and
branch-and-bound.
"""

from __future__ import annotations

import time
from collections.abc import Iterator
from dataclasses import replace

from src.model import DT_H, SLOTS, Instance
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

# Start slots of one task. Each slot maps to the simulator result with the task
# placed there, or None if that is not worked out yet.
Domain = dict[int, SimResult | None]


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


def payback_slots(inst: Instance) -> list[int | None]:
    """For each slot, return the next slot where the battery is surely full.

    This uses the highest load any schedule could have, so it holds for every
    schedule. None means the battery may not be full again before midnight.
    """
    load = list(inst.base_w)
    for t in range(SLOTS):
        load[t] += sum(
            task.power_w for task in inst.tasks
            if task.earliest <= t < task.latest_end
        )
        if inst.outage[t]:
            load[t] = min(load[t], inst.battery.inverter_w)
    soc = simulate(replace(inst, base_w=load, tasks=[]), {}).soc

    full_at = [None] * SLOTS
    next_full = None
    for t in reversed(range(SLOTS)):
        if soc[t] >= 1 - 1e-12:
            next_full = t
        full_at[t] = next_full
    return full_at


def slot_rates(
    inst: Instance, r: SimResult, full_at: list[int | None]
) -> tuple[list[float], list[float]]:
    """Return (rate, spare) per slot for load added to the schedule of r.

    spare is the solar power (W) nobody uses yet. Each W above it costs at
    least rate (Rs). In an outage, the rate is the cheapest price at which the
    battery can be charged again before it is full.
    """
    bat = inst.battery
    rate = [0.0] * SLOTS
    spare = [0.0] * SLOTS
    recharge = [None] * SLOTS  # least price of charging in this slot
    energy = bat.soc0 * bat.capacity_wh
    for t in range(SLOTS):
        net = r.load[t] - inst.solar_w[t]
        if not inst.outage[t]:
            room_w = max(bat.capacity_wh - energy, 0.0) / (bat.eff**0.5 * DT_H)
            grid_w = net + min(bat.max_charge_w, room_w)
            spare[t] = max(-grid_w, 0.0)
            rate[t] = inst.price[t] * DT_H / 1000
            recharge[t] = 0.0 if spare[t] > 0 else rate[t]
        elif net < 0:
            recharge[t] = 0.0  # solar charges the battery for free
        energy = r.soc[t] * bat.capacity_wh

    for t in range(SLOTS):
        if inst.outage[t] and recharge[t] is None and full_at[t] is not None:
            prices = [
                x for x in recharge[t + 1:full_at[t] + 1] if x is not None
            ]
            rate[t] = min(prices, default=0.0) / bat.eff
    return rate, spare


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
    full_at = []  # filled in below when bnb is on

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

    def try_slot(
        assign: dict[int, int], load: list[float], i: int, slot: int
    ) -> SimResult | None:
        """Return the result with task i added at slot, or None if not allowed.

        The quick checks (load limits, task order) come first, so the
        simulator only runs when they pass.
        """
        task = inst.tasks[i]
        # a run that passes midnight is cut off there, as in the simulator
        for t in range(slot, min(slot + task.duration, SLOTS)):
            if load[t] + task.power_w > cap_w[t]:
                return None
        trial = {**assign, i: slot}
        if order_violations(inst, trial) > 0:
            return None
        ok, r = check(trial)
        return r if ok else None

    def drop_expensive(
        assign: dict[int, int], r: SimResult, domains: list[Domain]
    ) -> list[Domain] | None:
        """Drop start slots that cannot lead to a cheaper schedule.

        A slot is dropped if the cost so far, plus this slot, plus the least
        that every other free task must cost, is not below the best cost.
        Return the new domains, or None if no cheaper schedule is possible.
        """
        rate, spare = slot_rates(inst, r, full_at)
        pay = {}    # power_w -> least cost (Rs) in each slot
        extra = {}  # free task -> {start slot: least cost of the whole run}
        for j in range(n):
            if j in assign:
                continue
            task = inst.tasks[j]
            power = task.power_w
            if power not in pay:
                pay[power] = [
                    x * max(power - y, 0.0) for x, y in zip(rate, spare)
                ]
            extra[j] = {
                slot: sum(pay[power][slot:slot + task.duration])
                for slot in domains[j]
            }
        least = {j: min(costs.values()) for j, costs in extra.items()}
        bound = r.cost + sum(least.values())
        if too_expensive(bound):
            return None

        new_domains = list(domains)
        for j, costs in extra.items():
            others = bound - least[j]
            new_domains[j] = {
                slot: old for slot, old in domains[j].items()
                if not too_expensive(others + costs[slot])
            }
        return new_domains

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
            for slot, old in domains[j].items():
                if old is not None and too_expensive(old.cost):
                    continue  # the cost can only go up from here
                r = try_slot(assign, load, j, slot)
                if r is not None and not too_expensive(r.cost):
                    left[slot] = r
            if not left:
                return None
            new_domains[j] = left
        return new_domains

    def options(
        assign: dict[int, int], load: list[float], i: int, domain: Domain
    ) -> Iterator[tuple[int, SimResult]]:
        """Yield (slot, result) for each allowed start slot of task i.

        Results saved by forward checking are used again, not simulated twice.
        """
        for slot, r in domain.items():
            if r is None:
                r = try_slot(assign, load, i, slot)
            if r is not None:
                yield slot, r

    def backtrack(
        assign: dict[int, int], domains: list[Domain], r: SimResult
    ) -> bool:
        """Extend a consistent schedule. Return True to stop the search."""
        result["nodes"] += 1
        if len(assign) == n:
            result["assign"] = dict(sorted(assign.items()))
            result["cost"] = r.cost
            if result["first_solution_s"] is None:
                result["first_solution_s"] = elapsed()
            return not bnb  # without bnb, the first schedule is enough

        if mrv:
            i = pick_task(inst, assign, domains)
        else:
            i = len(assign)  # next free task, in list order

        choices = options(assign, r.load, i, domains[i])
        if lcv:
            choices = sorted(choices, key=lambda choice: choice[1].cost)

        for slot, new_r in choices:
            if too_expensive(new_r.cost):
                continue
            new_assign = {**assign, i: slot}
            new_domains = domains
            if bnb and result["assign"] is not None:
                new_domains = drop_expensive(new_assign, new_r, new_domains)
            if fc and new_domains is not None:
                new_domains = forward_check(new_assign, new_r.load, new_domains)
            if new_domains is None:
                continue
            if backtrack(new_assign, new_domains, new_r):
                return True
        return False

    try:
        # The base load alone may already break a rule.
        ok, r = check({})
        if ok:
            if bnb:
                full_at = payback_slots(inst)
                result["evals"] += 1  # it runs the simulator once
            all_domains = [dict.fromkeys(t.domain()) for t in inst.tasks]
            backtrack({}, all_domains, r)
    except Timeout:
        result["status"] = "timeout"

    result["runtime"] = elapsed()
    return result
