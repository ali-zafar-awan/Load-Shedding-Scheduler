import random

from src.model import Instance

LAMBDA = 1000.0


def penalty(inst: Instance, assign: dict[int, int], r) -> float:
    """Score for broken rules, 0 if none."""
    raise NotImplementedError


def evaluate(inst: Instance, genes: list[int]) -> tuple:
    """Return fitness and simulator result."""
    raise NotImplementedError


def greedy_seeds(inst: Instance, doms: list) -> list[list[int]]:
    """Return two greedy schedules."""
    raise NotImplementedError


def run_ga(inst: Instance, pop_size=60, gens=300, pc=0.9, elite=2, k=3,
           patience=50, time_limit=None, seed=0) -> dict:
    """Run the genetic algorithm."""
    raise NotImplementedError
