"""CSP solver tests, GATE 2 (owner: Ali, task A5)."""

import math
import random
from dataclasses import replace
from itertools import product

import pytest

from src.csp import RESULT_KEYS, solve_csp
from src.instance import generate
from src.model import SLOTS, Battery, Instance, Task
from src.simulator import order_violations, simulate, total_violations

MAX_SCHEDULES = 6000  # most schedules the brute force tries per house


def make(tasks, outages=(), precedence=()):
    """Build a small hand-made instance with an evening price peak."""
    price = [55.0 if 34 <= t < 42 else 45.0 for t in range(SLOTS)]
    battery = Battery(3600, 1.0, 0.5, 500, 1000, 0.85)
    return Instance(list(tasks), [150.0] * SLOTS, [0.0] * SLOTS,
                    [t in outages for t in range(SLOTS)], price,
                    5000.0, battery, list(precedence))


def three_tasks():
    """Pump, then washer, and an iron. The outage is in the pump window."""
    tasks = [
        Task("pump", "pump", 750, 2, 12, 20),
        Task("washer", "washer", 500, 2, 14, 24),
        Task("iron", "iron", 1000, 1, 32, 44),
    ]
    return make(tasks, outages={14, 15}, precedence=[(0, 1)])


def ac_in_outage():
    """An AC above the inverter limit whose whole window is an outage."""
    ac = Task("ac", "ac", 1200, 4, 36, 42)
    return make([ac], outages=set(range(36, 42)))


def small_house(n, seed, pressure):
    """Generate a house with n appliances that brute force can finish.

    The 12 fridge runs alone have 4**12 (about 17 million) schedules. So only
    as many random fridge runs stay free as MAX_SCHEDULES allows. The others
    are fixed at a random legal start. All other tasks keep their full window.
    """
    inst = generate(n, seed, pressure)
    rng = random.Random(seed)
    fridge = [i for i, t in enumerate(inst.tasks) if t.appliance == "fridge"]
    rng.shuffle(fridge)

    size = math.prod(
        len(t.domain()) for t in inst.tasks if t.appliance != "fridge"
    )
    assert size <= MAX_SCHEDULES, "pick a seed with fewer schedules"
    for i in fridge:
        task = inst.tasks[i]
        size *= len(task.domain())
        if size > MAX_SCHEDULES:
            start = rng.choice(task.domain())
            inst.tasks[i] = replace(
                task, earliest=start, latest_end=start + task.duration
            )
    return inst


def brute_force(inst):
    """Try every schedule. Return the lowest cost, or inf if none is legal."""
    best = float("inf")
    for starts in product(*(t.domain() for t in inst.tasks)):
        assign = dict(enumerate(starts))
        if order_violations(inst, assign) == 0:
            r = simulate(inst, assign)
            if r.feasible:
                best = min(best, r.cost)
    return best


def assert_valid(inst, result):
    """Check a returned schedule again with the shared simulator."""
    assign = result["assign"]
    assert sorted(assign) == list(range(len(inst.tasks)))
    assert all(assign[i] in t.domain() for i, t in enumerate(inst.tasks))
    r = simulate(inst, assign)
    assert total_violations(inst, assign, r) == 0
    assert result["cost"] == pytest.approx(r.cost, abs=1e-6)


def test_small_feasible_instance():  # TC-CSP-01
    inst = three_tasks()
    result = solve_csp(inst)
    assert result["status"] == "complete"
    assert_valid(inst, result)


@pytest.mark.parametrize("seed", [3, 4, 5])
@pytest.mark.parametrize("pressure", ["light", "heavy"])
@pytest.mark.parametrize("n", [1, 2, 3, 4, 5])
def test_matches_brute_force(n, pressure, seed):  # TC-CSP-02, GATE 2
    inst = small_house(n, seed, pressure)
    best = brute_force(inst)
    result = solve_csp(inst)
    assert result["status"] == "complete"
    assert result["cost"] == pytest.approx(best, abs=1e-6)
    if best == float("inf"):
        assert result["assign"] is None
    else:
        assert_valid(inst, result)


def test_proven_infeasible():  # TC-CSP-03
    result = solve_csp(ac_in_outage())
    assert result["status"] == "complete"
    assert result["assign"] is None
    assert result["cost"] == float("inf")


def test_timeout():  # TC-CSP-04
    inst = generate(20, 0)
    result = solve_csp(inst, time_limit=0.5)
    assert result["status"] == "timeout"
    assert 0.5 <= result["runtime"] < 1.0
    if result["assign"] is not None:
        assert_valid(inst, result)


@pytest.mark.parametrize(
    "mrv, fc, lcv", list(product([True, False], repeat=3))
)
def test_switches_agree(mrv, fc, lcv):  # TC-CSP-05
    for inst in (three_tasks(), small_house(3, 4, "heavy"), ac_in_outage()):
        best = brute_force(inst)
        result = solve_csp(inst, mrv=mrv, fc=fc, lcv=lcv, bnb=True)
        assert result["status"] == "complete"
        assert result["cost"] == pytest.approx(best, abs=1e-6)

        # without branch-and-bound: any legal schedule, same verdict
        first = solve_csp(inst, mrv=mrv, fc=fc, lcv=lcv, bnb=False)
        assert first["status"] == "complete"
        if best == float("inf"):
            assert first["assign"] is None
        else:
            assert_valid(inst, first)
            assert first["cost"] >= best - 1e-6


def test_statistics():  # TC-CSP-06
    result = solve_csp(three_tasks())
    assert set(result) == set(RESULT_KEYS)
    assert result["nodes"] > 0
    assert result["evals"] > 0
    assert 0 <= result["first_solution_s"] <= result["runtime"]
