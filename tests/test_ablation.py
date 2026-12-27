"""CSP ablation tests (owner: Ali, task A7)."""

import pytest

from src import ablation
from src.ablation import (
    ABLATION_COLUMNS, ABLATION_SIZES, VARIANTS, make_jobs, run_one,
)
from src.csp import solve_csp
from src.instance import generate


def test_full_run_covers_every_house_once_per_variant():
    jobs = make_jobs(ABLATION_SIZES, 10, 20)
    assert ABLATION_SIZES == [4, 6, 8, 10, 12]
    assert len(jobs) == len(set(jobs)) == 5 * 2 * 10 * 5
    assert list(VARIANTS) == ["plain", "mrv", "fc", "mrv_fc", "all"]


@pytest.mark.parametrize("pressure", ["light", "heavy"])
def test_all_variant_matches_csp_optimum(pressure):  # TC-EXP-03
    rows = {v: run_one((4, 0, pressure, v, 20)) for v in VARIANTS}
    best = solve_csp(generate(4, 4000, pressure), time_limit=20)
    assert best["status"] == "complete"
    for row in rows.values():
        assert list(row) == ABLATION_COLUMNS
        assert row["status"] == "complete"
        assert row["cost_rs"] >= best["cost"] - 1e-6
    assert rows["all"]["cost_rs"] == pytest.approx(best["cost"], abs=1e-6)


def test_infeasible_house_has_empty_cost():
    # n = 8, instance 0, heavy outages: no legal schedule exists
    row = run_one((8, 0, "heavy", "all", 20))
    assert row["status"] == "complete"
    assert row["cost_rs"] is None
    assert row["first_solution_s"] is None
    assert row["nodes"] > 0


def test_crash_becomes_error_row(monkeypatch):
    def crash(*args, **kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(ablation, "solve_csp", crash)
    row = run_one((4, 0, "light", "plain", 1))
    assert row["status"] == "error"
    assert row["n"] == 4
