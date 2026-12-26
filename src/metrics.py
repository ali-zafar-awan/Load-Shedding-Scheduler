"""Summary metrics from the experiment CSV files (owner: Noor, FR-MET)."""

from __future__ import annotations

import pandas as pd

INSTANCE_KEYS = ["n", "pressure", "instance"]
GROUP_KEYS = ["algo", "n", "pressure"]


def load_runs(path: str = "results/runs.csv") -> pd.DataFrame:
    """Read runs.csv, drop failed runs and make `feasible` a bool."""
    runs = pd.read_csv(path)
    runs = runs[runs["status"] != "error"].copy()
    text = runs["feasible"].astype(str).str.lower()
    runs["feasible"] = text.isin(["true", "1", "1.0"])
    return runs.reset_index(drop=True)


def feasibility_rate(runs: pd.DataFrame) -> float:
    """Percentage of runs with zero hard violations."""
    return float(100 * runs["feasible"].mean())


def optimality_gap(runs: pd.DataFrame) -> pd.Series:
    """(cost - best known) / best known per run; NaN if infeasible.

    Best known is the CSP cost if the CSP completed on that instance,
    else the lowest feasible cost any algorithm found.
    """
    cost = runs["cost_rs"].where(runs["feasible"])
    keys = [runs[k] for k in INSTANCE_KEYS]
    lowest = cost.groupby(keys).transform("min")
    proven = cost.where((runs["algo"] == "csp") & (runs["status"] == "complete"))
    best = proven.groupby(keys).transform("min").fillna(lowest)
    return (cost - best) / best


def summarise(runs: pd.DataFrame) -> pd.DataFrame:
    """One row per (algo, n, pressure), with the columns of summary.csv."""
    runs = runs.assign(gap=optimality_gap(runs))
    infeasible = runs[(runs["algo"] == "csp") & (runs["status"] == "complete")
                      & ~runs["feasible"]]
    rows = []
    for (algo, n, pressure), g in runs.groupby(GROUP_KEYS):
        same = (infeasible["n"] == n) & (infeasible["pressure"] == pressure)
        effort = g["nodes"] if algo == "csp" else g["evals"]
        unserved = (g["unserved_wh"].mean() if "unserved_wh" in g
                    else float("nan"))
        rows.append({
            "algo": algo,
            "n": n,
            "pressure": pressure,
            "feasibility_rate": feasibility_rate(g),
            "mean_violations": g["violations"].mean(),
            "mean_unserved_wh": unserved,
            "mean_cost_rs": g.loc[g["feasible"], "cost_rs"].mean(),
            "median_gap": g["gap"].median(),
            "gap_q1": g["gap"].quantile(0.25),
            "gap_q3": g["gap"].quantile(0.75),
            "mean_runtime_s": g["runtime_s"].mean(),
            "mean_effort": effort.mean(),
            "proven_infeasible": int(infeasible.loc[same, "instance"].nunique()),
        })
    return pd.DataFrame(rows)