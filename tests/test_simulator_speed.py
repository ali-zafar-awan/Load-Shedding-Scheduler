"""Regression test for the faster simulator (owner: Noor, task N6)."""

import random

import pytest

from src.model import DT_H, SLOTS, Battery, Instance, Task
from src.simulator import load_profile, simulate


def old_simulate(inst, assign):
    """The simulator as it was before the speed-up, kept as the reference."""
    bat = inst.battery
    load = load_profile(inst, assign)
    eta = bat.eff ** 0.5  # one-way efficiency
    energy = bat.soc0 * bat.capacity_wh
    energy_min = bat.soc_min * bat.capacity_wh

    cost = unserved_wh = over_inverter_w = over_grid_w = 0.0
    violated_slots = 0
    soc = []

    for t in range(SLOTS):
        net = load[t] - inst.solar_w[t]  # positive: solar is not enough
        surplus = max(-net, 0.0)
        # charging power (W) that would fill the battery in this slot
        room_w = max(bat.capacity_wh - energy, 0.0) / (eta * DT_H)
        from_solar = min(surplus, bat.max_charge_w, room_w)
        bad = False

        if inst.outage[t]:
            if load[t] > bat.inverter_w:
                over_inverter_w += load[t] - bat.inverter_w
                bad = True
            if net > 0:
                needed = net * DT_H / eta
                available = max(energy - energy_min, 0.0)
                used = min(needed, available)
                energy -= used
                if needed - available > 1e-9:
                    unserved_wh += (needed - used) * eta
                    bad = True
            else:
                energy += from_solar * DT_H * eta
        else:
            if load[t] > inst.grid_cap_w:
                over_grid_w += load[t] - inst.grid_cap_w
                bad = True
            from_grid = min(bat.max_charge_w - from_solar, room_w - from_solar)
            energy += (from_solar + from_grid) * DT_H * eta
            grid_w = max(net, 0.0) + from_grid
            cost += grid_w * DT_H / 1000 * inst.price[t]

        violated_slots += bad
        soc.append(energy / bat.capacity_wh)

    return (cost, unserved_wh, over_inverter_w, over_grid_w,
            violated_slots, soc, load)


def random_case(rng):
    """One random instance and a random, possibly partial, schedule."""
    tasks = [Task(f"t{i}", "t", rng.choice([150, 500, 750, 1200, 3000]),
                  rng.choice([1, 2, 4]), 0, SLOTS) for i in range(8)]
    battery = Battery(3600, rng.uniform(0.3, 1.0), 0.5,
                      rng.choice([0, 300, 600]), 1000, 0.85)
    inst = Instance(
        tasks,
        [rng.choice([0, 100, 400, 1100]) for _ in range(SLOTS)],
        [rng.choice([0, 0, 300, 900, 2000]) for _ in range(SLOTS)],
        [rng.random() < 0.3 for _ in range(SLOTS)],
        [rng.choice([45, 55]) for _ in range(SLOTS)],
        rng.choice([2000, 5000]), battery, [])
    chosen = rng.sample(range(8), rng.randrange(9))
    return inst, {i: rng.randrange(SLOTS - tasks[i].duration + 1)
                  for i in chosen}


def test_matches_old_simulator():
    rng = random.Random(6)
    for _ in range(200):
        inst, assign = random_case(rng)
        new = simulate(inst, assign)
        *numbers, soc, load = old_simulate(inst, assign)
        got = [new.cost, new.unserved_wh, new.over_inverter_w,
               new.over_grid_w, new.violated_slots]
        assert got == pytest.approx(numbers, abs=1e-6)
        assert new.soc == pytest.approx(soc, abs=1e-6)
        assert new.load == pytest.approx(load, abs=1e-6)