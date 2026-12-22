from dataclasses import dataclass

SLOTS = 48
DT_H = 0.5  # hours per slot


@dataclass(frozen=True)
class Task:
    name: str            # e.g. "ac#1", "fridge@14"
    appliance: str
    power_w: float
    duration: int        # slots
    earliest: int        # first allowed start slot
    latest_end: int      # must finish by this slot (exclusive)
    essential: bool = False

    def domain(self):
        return range(self.earliest, self.latest_end - self.duration + 1)


@dataclass
class Battery:
    capacity_wh: float
    soc0: float          # 0..1 at midnight
    soc_min: float       # e.g. 0.5 for lead-acid
    max_charge_w: float
    inverter_w: float
    eff: float = 0.85    # round trip


@dataclass
class Instance:
    tasks: list[Task]
    base_w: list[float]
    solar_w: list[float]
    outage: list[bool]
    price: list[float]            # Rs/kWh per slot
    grid_cap_w: float
    battery: Battery
    precedence: list[tuple[int, int]]  # (i, j): task j starts after task i ends
