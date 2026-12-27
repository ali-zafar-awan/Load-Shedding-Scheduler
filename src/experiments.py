import csv
import sys
from multiprocessing import Pool

from src.csp import solve_csp
from src.ga import run_ga
from src.hill_climb import run_hill_climb
from src.instance import generate
from src.simulator import simulate

CSV_COLUMNS = [
    "n", "instance", "pressure", "algo", "seed", "cost_rs",
    "violations", "unserved_wh", "feasible", "runtime_s", "nodes", "evals",
    "status",
]

TIME_BUDGET_S = 20
ALGOS = ["csp", "ga", "hc"]
SIZES = [4, 6, 8, 10, 12, 15, 20]


def make_jobs(sizes, instances, seeds, budget):
    jobs = []
    for n in sizes:
        for pressure in ["light", "heavy"]:
            for k in range(instances):
                for algo in ALGOS:
                    # csp gives the same answer every time, so run it once
                    runs = 1 if algo == "csp" else seeds
                    for seed in range(runs):
                        jobs.append((n, k, pressure, algo, seed, budget))
    return jobs


def run_one(job):
    n, k, pressure, algo, seed, budget = job
    row = {"n": n, "instance": k, "pressure": pressure, "algo": algo,
           "seed": seed}
    try:
        inst = generate(n, 1000 * n + k, pressure)
        if algo == "csp":
            result = solve_csp(inst, time_limit=budget)
            row["feasible"] = result["assign"] is not None
            row["violations"] = 0
            row["nodes"] = result["nodes"]
            row["status"] = result["status"]
        else:
            if algo == "ga":
                result = run_ga(inst, time_limit=budget, seed=seed)
            else:
                result = run_hill_climb(inst, time_limit=budget, seed=seed)
            row["feasible"] = result["feasible"]
            row["violations"] = result["violations"]
            row["status"] = "ok"
        row["cost_rs"] = result["cost"]
        row["runtime_s"] = result["runtime"]
        row["evals"] = result["evals"]
        # stays empty if the csp found no schedule
        if result["assign"] is not None:
            row["unserved_wh"] = simulate(inst, result["assign"]).unserved_wh
    except Exception as e:
        print("failed:", job, e)
        row["status"] = "error"
    return row


def main():
    """Run all experiments and save one row per run."""
    if "--smoke" in sys.argv:
        path = "results/smoke.csv"
        jobs = make_jobs([4, 6], 2, 10, 5)
    else:
        path = "results/runs.csv"
        jobs = make_jobs(SIZES, 10, 10, TIME_BUDGET_S)

    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, CSV_COLUMNS)
        writer.writeheader()
        with Pool() as pool:
            done = 0
            for row in pool.imap_unordered(run_one, jobs):
                writer.writerow(row)
                f.flush()
                done += 1
                print(done, "/", len(jobs), row["algo"], "n =", row["n"],
                      row["status"])


if __name__ == "__main__":
    main()
