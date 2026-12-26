CSV_COLUMNS = [
    "n", "instance", "pressure", "algo", "seed", "cost_rs",
    "violations", "feasible", "runtime_s", "nodes", "evals", "status",
]

TIME_BUDGET_S = 20
ALGOS = ["csp", "ga", "hc"]


def main():
    """Run all experiments."""
    raise NotImplementedError
