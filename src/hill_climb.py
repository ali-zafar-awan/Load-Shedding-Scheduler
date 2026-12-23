import random
import time

from src.ga import evaluate, random_genes
from src.model import Instance
from src.simulator import simulate, total_violations


def neighbours(slot, dom, rng):
    options = []
    for step in [-2, -1, 1, 2]:
        if slot + step in dom:
            options.append(slot + step)
    for _ in range(3):
        options.append(rng.choice(dom))
    return options


def run_hill_climb(inst: Instance, max_evals=20000, time_limit=None,
                   seed=0) -> dict:
    """Run hill climbing with random restarts."""
    start = time.perf_counter()
    rng = random.Random(seed)
    doms = [t.domain() for t in inst.tasks]
    order = list(range(len(doms)))
    evals = 0
    restarts = 0
    best = None
    best_fit = float("inf")

    def budget_left():
        if evals >= max_evals:
            return False
        if time_limit and time.perf_counter() - start >= time_limit:
            return False
        return True

    while best is None or budget_left():
        genes = random_genes(doms, rng)
        fit = evaluate(inst, genes)[0]
        evals += 1

        improved = True
        while improved:
            improved = False
            rng.shuffle(order)
            for i in order:
                for slot in neighbours(genes[i], doms[i], rng):
                    if not budget_left():
                        break
                    new = genes.copy()
                    new[i] = slot
                    new_fit = evaluate(inst, new)[0]
                    evals += 1
                    if new_fit < fit:
                        genes = new
                        fit = new_fit
                        improved = True
                        break
                if improved:
                    break

        if fit < best_fit:
            best = genes
            best_fit = fit
        restarts += 1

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
        "restarts": restarts,
    }
