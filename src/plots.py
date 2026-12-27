import os
import sys

import matplotlib.pyplot as plt
import pandas as pd

from src.experiments import TIME_BUDGET_S
from src.metrics import load_runs, optimality_gap, summarise

NAMES = {"csp": "CSP", "ga": "Genetic Algorithm", "hc": "Hill Climbing"}
COLORS = {"csp": "#2a78d6", "ga": "#eb6834", "hc": "#1baf7a"}
MARKERS = {"csp": "o", "ga": "s", "hc": "^"}

VARIANTS = {
    "plain": "Plain backtracking",
    "mrv": "MRV",
    "fc": "Forward checking",
    "mrv_fc": "MRV + forward checking",
    "all": "All techniques",
}
VARIANT_COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"]
VARIANT_MARKERS = ["o", "s", "^", "D", "v"]


def finish(fig, axes, folder, name):
    for ax in axes:
        ax.set_xlabel("Number of appliances (n)")
        ax.grid(alpha=0.3)
        ax.spines[["top", "right"]].set_visible(False)
    axes[-1].legend(loc="center left", bbox_to_anchor=(1, 0.5))
    fig.tight_layout()
    fig.savefig(folder + "/" + name, dpi=200)
    plt.close(fig)


def plot_runtime(runs, folder, budget=TIME_BUDGET_S):
    """Mean runtime against n, log scale."""
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    for algo in NAMES:
        mean = runs[runs["algo"] == algo].groupby("n")["runtime_s"].mean()
        ax.plot(mean.index, mean, color=COLORS[algo], marker=MARKERS[algo],
                label=NAMES[algo])
    ax.axhline(budget, color="black", linestyle="--",
               label=f"Time budget ({budget} s)")
    ax.set_yscale("log")
    ax.set_xticks(sorted(runs["n"].unique()))
    ax.set_ylabel("Mean runtime (s)")
    ax.set_title("Runtime")
    finish(fig, [ax], folder, "runtime_vs_n.png")


def plot_feasibility(runs, folder):
    """Feasibility rate against n, light and heavy outages."""
    table = summarise(runs)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5), sharey=True)
    for ax, pressure in zip(axes, ["light", "heavy"]):
        for algo in NAMES:
            part = table[(table["algo"] == algo)
                         & (table["pressure"] == pressure)]
            ax.plot(part["n"], part["feasibility_rate"], color=COLORS[algo],
                    marker=MARKERS[algo], label=NAMES[algo])
        ax.set_ylim(0, 105)
        ax.set_xticks(sorted(runs["n"].unique()))
        ax.set_title("Feasibility, " + pressure + " outages")
    axes[0].set_ylabel("Feasible runs (%)")
    finish(fig, axes, folder, "feasibility_vs_n.png")


def plot_gap(runs, folder):
    """Median optimality gap of GA and HC with the middle 50%."""
    runs = runs.assign(gap=100 * optimality_gap(runs))
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    for algo in ["ga", "hc"]:
        groups = runs[runs["algo"] == algo].groupby("n")["gap"]
        median = groups.median()
        ax.plot(median.index, median, color=COLORS[algo],
                marker=MARKERS[algo], label=NAMES[algo])
        ax.fill_between(median.index, groups.quantile(0.25),
                        groups.quantile(0.75), color=COLORS[algo], alpha=0.2)
    ax.set_xticks(sorted(runs["n"].unique()))
    ax.set_ylabel("Gap to best known cost (%)")
    ax.set_title("Optimality gap (median, shaded = middle 50%)")
    finish(fig, [ax], folder, "gap_vs_n.png")


def plot_ablation(ablation, folder):
    """Mean CSP nodes against n for the five variants, log scale."""
    fig, ax = plt.subplots(figsize=(8.5, 4.5))
    for i, variant in enumerate(VARIANTS):
        part = ablation[ablation["variant"] == variant]
        mean = part.groupby("n")["nodes"].mean()
        ax.plot(mean.index, mean, color=VARIANT_COLORS[i],
                marker=VARIANT_MARKERS[i], label=VARIANTS[variant])
    ax.set_yscale("log")
    ax.set_xticks(sorted(ablation["n"].unique()))
    ax.set_ylabel("Mean nodes expanded")
    ax.set_title("CSP ablation")
    finish(fig, [ax], folder, "ablation_nodes.png")


def main():
    """Draw all plots from the CSV files."""
    if "--smoke" in sys.argv:
        runs = load_runs("results/smoke.csv")
        folder = "results/figures/smoke"
        budget = 5
    else:
        runs = load_runs("results/runs.csv")
        folder = "results/figures"
        budget = TIME_BUDGET_S
    os.makedirs(folder, exist_ok=True)

    plot_runtime(runs, folder, budget)
    plot_feasibility(runs, folder)
    plot_gap(runs, folder)

    if os.path.exists("results/ablation.csv"):
        plot_ablation(pd.read_csv("results/ablation.csv"), folder)
    else:
        print("no results/ablation.csv yet, skipped the ablation plot")
    print("saved plots in", folder)


if __name__ == "__main__":
    main()
