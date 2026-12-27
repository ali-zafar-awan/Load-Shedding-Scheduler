"""All three solvers on one instance (owner: Noor, task N5)."""

import pytest

from src.csp import solve_csp
from src.ga import run_ga
from src.hill_climb import run_hill_climb
from src.instance import generate
from src.simulator import order_violations, simulate, total_violations


@pytest.fixture(scope="module")
def inst():
    return generate(4, 4000, "light")


@pytest.fixture(scope="module")
def results(inst):
    return {
        "csp": solve_csp(inst, time_limit=60),
        "ga": run_ga(inst, time_limit=10, seed=0),
        "hc": run_hill_climb(inst, time_limit=10, seed=0),
    }


@pytest.mark.parametrize("algo", ["csp", "ga", "hc"])
def test_resimulation_matches(inst, results, algo):  # TC-INT-01
    res = results[algo]
    if res["assign"] is None:
        pytest.skip(f"{algo} found no schedule")
    r = simulate(inst, res["assign"])
    assert len(res["assign"]) == len(inst.tasks)
    assert res["cost"] == pytest.approx(r.cost, abs=1e-6)
    if algo == "csp":
        assert r.feasible
        assert order_violations(inst, res["assign"]) == 0
    else:
        violations = total_violations(inst, res["assign"], r)
        assert res["violations"] == violations
        assert res["feasible"] == (violations == 0)


def test_csp_is_cheapest(results):  # TC-INT-02
    csp = results["csp"]
    if csp["status"] != "complete" or csp["assign"] is None:
        pytest.skip("CSP did not prove an optimum on this instance")
    for algo in ("ga", "hc"):
        if results[algo]["feasible"]:
            assert csp["cost"] <= results[algo]["cost"] + 1e-6