import random

from src import ga
from src.ga import crossover, evaluate, mutate, penalty, random_genes, run_ga
from src.hill_climb import run_hill_climb
from src.instance import generate
from src.model import Battery, Instance, Task
from src.simulator import simulate


def small_house(tasks, grid_cap=5000, capacity=3600, precedence=[]):
    outage = [False] * 48
    outage[20] = True
    battery = Battery(capacity, 1.0, 0.5, 500, 1000)
    return Instance(tasks, [0] * 48, [0] * 48, outage, [45] * 48, grid_cap,
                    battery, precedence)


def get_penalty(inst, assign):
    return penalty(inst, assign, simulate(inst, assign))


def without_runtime(result):
    result = result.copy()
    del result["runtime"]
    return result


def test_genes_stay_in_domain():
    inst = generate(8, 1)
    doms = [t.domain() for t in inst.tasks]
    rng = random.Random(0)
    pop = [random_genes(doms, rng) for _ in range(20)]
    for _ in range(1000):
        c1, c2 = crossover(rng.choice(pop), rng.choice(pop), 0.9, rng)
        for child in [mutate(c1, doms, rng), mutate(c2, doms, rng)]:
            for i in range(len(child)):
                assert child[i] in doms[i]


def test_ga_same_seed_same_result():
    inst = generate(6, 1)
    a = run_ga(inst, seed=3)
    b = run_ga(inst, seed=3)
    assert without_runtime(a) == without_runtime(b)


def test_penalty_zero_when_feasible():
    inst = small_house([Task("pump", "pump", 750, 2, 0, 48)])
    assert get_penalty(inst, {0: 5}) == 0


def test_penalty_over_inverter():
    inst = small_house([Task("ac", "ac", 1500, 1, 0, 48)])
    assert simulate(inst, {0: 20}).over_inverter_w == 500
    assert get_penalty(inst, {0: 20}) == 5


def test_penalty_unserved():
    inst = small_house([Task("iron", "iron", 900, 1, 0, 48)], capacity=200)
    assert simulate(inst, {0: 20}).unserved_wh > 0
    assert get_penalty(inst, {0: 20}) > 0


def test_penalty_over_grid():
    inst = small_house([Task("ac", "ac", 1500, 1, 0, 48)], grid_cap=1000)
    assert simulate(inst, {0: 5}).over_grid_w == 500
    assert get_penalty(inst, {0: 5}) == 5


def test_penalty_wrong_order():
    tasks = [
        Task("pump", "pump", 750, 2, 0, 48),
        Task("washer", "washer", 500, 2, 0, 48),
    ]
    inst = small_house(tasks, precedence=[(0, 1)])
    assert get_penalty(inst, {0: 5, 1: 7}) == 0
    assert get_penalty(inst, {0: 5, 1: 6}) == 1


def test_elitism_never_gets_worse(monkeypatch):
    fits = []

    def save_fitness(inst, genes):
        fit, r = evaluate(inst, genes)
        fits.append(fit)
        return fit, r

    monkeypatch.setattr(ga, "evaluate", save_fitness)
    run_ga(generate(8, 1), pop_size=20, gens=30, seed=0)

    # first population has 2 extra greedy seeds
    best = [min(fits[:22])]
    for i in range(22, len(fits), 20):
        best.append(min(fits[i:i + 20]))
    assert len(best) > 5
    for i in range(1, len(best)):
        assert best[i] <= best[i - 1]


def test_ga_time_limit():
    inst = generate(20, 1, "heavy")
    result = run_ga(inst, gens=10**6, patience=10**6, time_limit=1)
    assert 1 <= result["runtime"] < 1.5


def test_climb_improves():
    inst = generate(8, 1)
    doms = [t.domain() for t in inst.tasks]
    start = random_genes(doms, random.Random(5))
    result = run_hill_climb(inst, max_evals=300, seed=5)
    end = [result["assign"][i] for i in range(len(doms))]
    assert evaluate(inst, end)[0] <= evaluate(inst, start)[0]


def test_hc_budget_and_seed():
    inst = generate(6, 1)
    a = run_hill_climb(inst, max_evals=500, seed=3)
    b = run_hill_climb(inst, max_evals=500, seed=3)
    assert a["evals"] <= 500
    assert without_runtime(a) == without_runtime(b)
