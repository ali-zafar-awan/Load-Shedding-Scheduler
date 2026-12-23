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