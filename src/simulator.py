"""Shared simulator: scores a schedule slot by slot (owner: Noor).

Solar serves the load first. With grid on, the grid covers the rest and
tops up the battery. In an outage, the battery covers the rest.
"""

from __future__ import annotations

from dataclasses import dataclass

from src.model import DT_H, SLOTS, Instance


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
    load = list(inst.base_w)
    for i, start in assign.items():
        task = inst.tasks[i]
        for t in range(start, min(start + task.duration, SLOTS)):
            load[t] += task.power_w
    return load


def simulate(inst: Instance, assign: dict[int, int]) -> SimResult:
    """Play the schedule through the day and return cost and violations.

    assign is {task_index: start_slot} and may be partial.
    """
    bat = inst.battery
    load = load_profile(inst, assign)

    # Local variables are faster than attribute lookups inside the loop.
    capacity = bat.capacity_wh
    inverter_w = bat.inverter_w
    max_charge_w = bat.max_charge_w
    grid_cap_w = inst.grid_cap_w
    eta = bat.eff ** 0.5  # one-way efficiency
    stored_per_w = DT_H * eta  # Wh stored per W of charging power
    drawn_per_w = DT_H / eta  # Wh taken from the battery per W supplied
    energy = bat.soc0 * capacity
    energy_min = bat.soc_min * capacity

    cost = unserved_wh = over_inverter_w = over_grid_w = 0.0
    violated_slots = 0
    soc = []
    record_soc = soc.append

    for watts, solar, outage, price in zip(
            load, inst.solar_w, inst.outage, inst.price):
        net = watts - solar  # positive: solar is not enough

        if outage:
            bad = watts > inverter_w
            if bad:
                over_inverter_w += watts - inverter_w
            if net > 0:
                needed = net * drawn_per_w
                available = energy - energy_min
                if needed <= available:
                    energy -= needed
                else:
                    if available < 0:
                        available = 0.0
                    energy -= available
                    if needed - available > 1e-9:
                        unserved_wh += (needed - available) * eta
                        bad = True
            elif net < 0 and energy < capacity:
                charge = -net
                if charge > max_charge_w:
                    charge = max_charge_w
                energy += charge * stored_per_w
                if energy > capacity:
                    energy = capacity
        else:
            bad = watts > grid_cap_w
            if bad:
                over_grid_w += watts - grid_cap_w
            grid_w = net if net > 0 else 0.0
            if energy < capacity:
                # solar charges first, the grid tops up the rest
                charge = (capacity - energy) / stored_per_w
                if charge > max_charge_w:
                    charge = max_charge_w
                energy += charge * stored_per_w
                if net < 0:
                    charge += net
                if charge > 0:
                    grid_w += charge
            cost += grid_w * DT_H / 1000 * price

        if bad:
            violated_slots += 1
        record_soc(energy / capacity)

    return SimResult(cost, unserved_wh, over_inverter_w, over_grid_w,
                     violated_slots, soc, load)


def order_violations(inst: Instance, assign: dict[int, int]) -> int:
    """Return the number of broken precedence pairs."""
    count = 0
    for i, j in inst.precedence:
        if i in assign and j in assign:
            if assign[j] < assign[i] + inst.tasks[i].duration:
                count += 1
    return count


def total_violations(
    inst: Instance, assign: dict[int, int], r: SimResult
) -> int:
    """Return r.violated_slots plus the broken precedence pairs."""
    return r.violated_slots + order_violations(inst, assign)