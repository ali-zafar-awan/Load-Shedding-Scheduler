"""CSP ablation: what does each search technique add? (owner: Ali)

Runs the CSP solver five ways on the same houses as the main sweep and saves
one row per run (FR-EXP-06).

Only "all" uses branch-and-bound, so only "all" looks for the cheapest
schedule. The other four stop at the first schedule that breaks no rule.
On a house with no legal schedule, all five have to do the same job: prove it.

Usage:
    python -m src.ablation            full run -> results/ablation.csv
    python -m src.ablation --smoke    quick check -> results/ablation_smoke.csv
"""

from __future__ import annotations

import csv
import sys
from multiprocessing import Pool

from src.csp import solve_csp
from src.experiments import SIZES, TIME_BUDGET_S
from src.instance import generate

# Columns of ablation.csv (SRS 11.1.5).
ABLATION_COLUMNS = [
    "n", "instance", "pressure", "variant", "status", "cost_rs",
    "nodes", "evals", "runtime_s", "first_solution_s",
]

# Variant name -> switches of solve_csp().
VARIANTS = {
    "plain": dict(mrv=False, fc=False, lcv=False, bnb=False),
    "mrv": dict(mrv=True, fc=False, lcv=False, bnb=False),
    "fc": dict(mrv=False, fc=True, lcv=False, bnb=False),
    "mrv_fc": dict(mrv=True, fc=True, lcv=False, bnb=False),
    "all": dict(mrv=True, fc=True, lcv=True, bnb=True),
}

ABLATION_SIZES = [n for n in SIZES if n <= 12]

# (n, instance, pressure, variant, time budget in s)
Job = tuple[int, int, str, str, float]


def make_jobs(sizes: list[int], instances: int, budget: float) -> list[Job]:
    """List every run: each variant on each house."""
    return [
        (n, k, pressure, variant, budget)
        for n in sizes
        for pressure in ("light", "heavy")
        for k in range(instances)
        for variant in VARIANTS
    ]


def run_one(job: Job) -> dict:
    """Run one variant on one house and return its CSV row.

    cost_rs and first_solution_s are None (empty in the CSV) if no schedule
    was found. A run that crashes gets status "error", so one bad run does not
    stop the others.
    """
    n, k, pressure, variant, budget = job
    row = {"n": n, "instance": k, "pressure": pressure, "variant": variant}
    try:
        inst = generate(n, 1000 * n + k, pressure)
        result = solve_csp(inst, time_limit=budget, **VARIANTS[variant])
    except Exception as e:
        print("failed:", job, repr(e))
        row["status"] = "error"
        return row

    found = result["assign"] is not None
    row["status"] = result["status"]
    row["cost_rs"] = result["cost"] if found else None
    row["nodes"] = result["nodes"]
    row["evals"] = result["evals"]
    row["runtime_s"] = result["runtime"]
    row["first_solution_s"] = result["first_solution_s"]
    return row


def main() -> None:
    """Run the ablation and save each row as soon as it is ready."""
    if "--smoke" in sys.argv:
        path = "results/ablation_smoke.csv"
        jobs = make_jobs([4], 2, 5)
    else:
        path = "results/ablation.csv"
        jobs = make_jobs(ABLATION_SIZES, 10, TIME_BUDGET_S)

    with open(path, "w", newline="") as f, Pool() as pool:
        writer = csv.DictWriter(f, ABLATION_COLUMNS)
        writer.writeheader()
        for done, row in enumerate(pool.imap(run_one, jobs), start=1):
            writer.writerow(row)
            f.flush()
            print(done, "/", len(jobs), row["variant"], "n =", row["n"],
                  row["status"])
    print("saved", path)


if __name__ == "__main__":
    main()
