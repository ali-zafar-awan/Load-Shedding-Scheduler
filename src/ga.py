import random
import time

from src.model import Instance
from src.simulator import order_violations, simulate, total_violations

LAMBDA = 1000.0


def penalty(inst: Instance, assign: dict[int, int], r) -> float:
    """Score for broken rules, 0 if none."""
    total = r.unserved_wh / 100
    total += r.over_inverter_w / 100
    total += r.over_grid_w / 100
    total += order_violations(inst, assign)
    return total


def evaluate(inst: Instance, genes: list[int]) -> tuple:
    """Return fitness and simulator result."""
    assign = dict(enumerate(genes))
    r = simulate(inst, assign)
    fitness = r.cost + LAMBDA * penalty(inst, assign, r)
    return fitness, r


def random_genes(doms, rng):
    genes = []
    for d in doms:
        genes.append(rng.choice(d))
    return genes


def tournament(pop, fits, k, rng):
    picks = rng.sample(range(len(pop)), k)
    best = picks[0]
    for i in picks:
        if fits[i] < fits[best]:
            best = i
    return pop[best]


def crossover(p1, p2, pc, rng):
    c1 = p1.copy()
    c2 = p2.copy()
    if rng.random() < pc:
        for i in range(len(c1)):
            if rng.random() < 0.5:
                c1[i] = p2[i]
                c2[i] = p1[i]
    return c1, c2


def mutate(genes, doms, rng):
    new = genes.copy()
    n = len(genes)
    for i in range(n):
        if rng.random() < 1 / n:
            if rng.random() < 0.7:
                slot = new[i] + rng.choice([-2, -1, 1, 2])
                # stay inside the time window
                slot = max(slot, doms[i][0])
                slot = min(slot, doms[i][-1])
                new[i] = slot
            else:
                new[i] = rng.choice(doms[i])
    return new


def greedy_seeds(inst: Instance, doms: list) -> list[list[int]]:
    """Return two greedy schedules."""
    order = list(range(len(doms)))
    order.sort(key=lambda i: inst.tasks[i].power_w, reverse=True)

    seeds = []
    for check_rules in [True, False]:
        assign = {}
        for i in order:
            best_score = None
            for slot in doms[i]:
                trial = {**assign, i: slot}
                r = simulate(inst, trial)
                broken = 0
                if check_rules:
                    broken = total_violations(inst, trial, r)
                score = (broken, r.cost)
                if best_score is None or score < best_score:
                    best_score = score
                    best_slot = slot
            assign[i] = best_slot
        seeds.append([assign[i] for i in range(len(doms))])
    return seeds


def run_ga(inst: Instance, pop_size=60, gens=300, pc=0.9, elite=2, k=3,
           patience=50, time_limit=None, seed=0) -> dict:
    """Run the genetic algorithm."""
    start = time.perf_counter()
    rng = random.Random(seed)
    doms = [t.domain() for t in inst.tasks]

    pop = [random_genes(doms, rng) for _ in range(pop_size)]
    pop += greedy_seeds(inst, doms)
    fits = [evaluate(inst, g)[0] for g in pop]
    # each greedy seed simulates every slot once
    evals = len(pop) + 2 * sum(len(d) for d in doms)
    best_fit = min(fits)
    best = pop[fits.index(best_fit)]
    no_change = 0

    for _ in range(gens):
        if no_change >= patience:
            break
        if time_limit and time.perf_counter() - start >= time_limit:
            break

        order = sorted(range(len(pop)), key=lambda i: fits[i])
        new_pop = [pop[i] for i in order[:elite]]
        while len(new_pop) < pop_size:
            p1 = tournament(pop, fits, k, rng)
            p2 = tournament(pop, fits, k, rng)
            c1, c2 = crossover(p1, p2, pc, rng)
            new_pop.append(mutate(c1, doms, rng))
            new_pop.append(mutate(c2, doms, rng))

        pop = new_pop[:pop_size]
        fits = [evaluate(inst, g)[0] for g in pop]
        evals += len(pop)

        if min(fits) < best_fit:
            best_fit = min(fits)
            best = pop[fits.index(best_fit)]
            no_change = 0
        else:
            no_change += 1

    assign = dict(enumerate(best))
    r = simulate(inst, assign)
    violations = total_violations(inst, assign, r)
    return {
        "assign": assign,
        "cost": r.cost,
        "violations": violations,
        "feasible": violations == 0,
        "runtime": time.perf_counter() - start,
        "evals": evals,
    }
