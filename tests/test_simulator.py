"""Simulator unit tests, GATE 1 (owner: Noor, task N3)."""

import random

import pytest

from src.model import SLOTS, Battery, Instance, Task
from src.simulator import order_violations, simulate, total_violations

ETA = 0.85 ** 0.5


def make(tasks=(), base=200.0, solar=0.0, outages=(), soc0=1.0,
         grid_cap=5000.0, precedence=()):
    """Build a small hand-made instance."""
    battery = Battery(3600, soc0, 0.5, 600, 1000, 0.85)
    return Instance(list(tasks), [base] * SLOTS, [solar] * SLOTS,
                    [t in outages for t in range(SLOTS)], [45.0] * SLOTS,
                    grid_cap, battery, list(precedence))


def task(power, duration=2, name="t"):
    return Task(name, name, power, duration, 0, SLOTS)


def test_base_cost_only():  # TC-SIM-01
    r = simulate(make(), {})
    assert r.cost == pytest.approx(48 * 200 * 0.5 / 1000 * 45, abs=1e-6)
    assert r.soc == pytest.approx([1.0] * SLOTS)


def test_outage_drains_battery():  # TC-SIM-02
    r = simulate(make(outages={10}), {})
    assert r.soc[10] == pytest.approx(1 - 200 * 0.5 / ETA / 3600, abs=1e-6)


def test_inverter_overload_is_infeasible():  # TC-SIM-03
    inst = make([task(1200)], base=0, outages={10})
    r = simulate(inst, {0: 10})
    assert r.over_inverter_w == pytest.approx(200)
    assert not r.feasible


def test_adding_a_task_never_helps():  # TC-SIM-04
    rng = random.Random(1)
    for _ in range(500):
        tasks = [task(rng.choice([150, 750, 1200])) for _ in range(4)]
        inst = make(tasks, soc0=rng.uniform(0.5, 1.0),
                    outages=set(rng.sample(range(SLOTS), 12)))
        inst.solar_w = [rng.choice([0, 400, 900]) for _ in range(SLOTS)]
        assign = {i: rng.randrange(47) for i in range(3)}
        before = simulate(inst, assign)
        after = simulate(inst, {**assign, 3: rng.randrange(47)})
        assert after.cost >= before.cost - 1e-6
        assert after.violated_slots >= before.violated_slots
        assert after.unserved_wh >= before.unserved_wh - 1e-6


def test_precedence_broken():  # TC-SIM-05
    inst = make([task(750, name="pump"), task(500, name="washer")],
                precedence=[(0, 1)])
    assign = {0: 10, 1: 11}
    assert order_violations(inst, assign) == 1
    assert total_violations(inst, assign, simulate(inst, assign)) == 1
    assert order_violations(inst, {0: 10, 1: 12}) == 0
    assert order_violations(inst, {1: 11}) == 0


def test_grid_limit():  # TC-SIM-06
    inst = make([task(1200)], grid_cap=1000)
    r = simulate(inst, {0: 5})
    assert r.over_grid_w > 0
    assert not r.feasible


def test_battery_stops_at_minimum():  # TC-SIM-07
    r = simulate(make(base=900, outages=set(range(20))), {})
    assert min(r.soc) >= 0.5 - 1e-9
    assert r.unserved_wh > 0
    assert not r.feasible


def test_surplus_solar_charges_battery():  # TC-SIM-08
    inst = make(base=0, solar=1000, outages=set(range(SLOTS)), soc0=0.5)
    r = simulate(inst, {})
    assert r.soc[0] > 0.5
    assert max(r.soc) == pytest.approx(1.0)
    assert max(r.soc) <= 1.0 + 1e-9


def test_no_outages_no_battery_violations():  # TC-EDGE-02
    r = simulate(make([task(1200)]), {0: 10})
    assert r.over_inverter_w == 0
    assert r.unserved_wh == 0


def test_load_at_inverter_limit_allowed():  # TC-EDGE-03
    r = simulate(make([task(1000)], base=0, outages={10}), {0: 10})
    assert r.over_inverter_w == 0
    assert r.feasible


def test_task_ending_at_midnight():  # TC-EDGE-04
    r = simulate(make([task(500)]), {0: 46})
    assert r.load[46:] == [700, 700]
    assert len(r.load) == len(r.soc) == SLOTS