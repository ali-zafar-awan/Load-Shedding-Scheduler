"""Metric tests on a small hand-made CSV (owner: Noor, TC-EXP-02)."""

import pytest

from src.metrics import feasibility_rate, load_runs, summarise

CSV = """n,instance,pressure,algo,seed,cost_rs,violations,feasible,runtime_s,nodes,evals,status
4,0,light,csp,0,100,0,True,1.0,10,20,complete
4,0,light,ga,0,110,0,True,2.0,,300,ok
4,0,light,ga,1,130,0,True,4.0,,500,ok
4,0,light,ga,2,90,3,False,3.0,,400,ok
4,1,light,csp,0,inf,0,False,1.0,30,40,complete
"""


@pytest.fixture
def runs(tmp_path):
    path = tmp_path / "runs.csv"
    path.write_text(CSV)
    return load_runs(str(path))


def test_feasibility_rate(runs):
    assert feasibility_rate(runs) == pytest.approx(60.0)


def test_ga_summary(runs):
    table = summarise(runs).set_index("algo")
    ga = table.loc["ga"]
    assert ga["mean_violations"] == pytest.approx(1.0)
    assert ga["mean_cost_rs"] == pytest.approx(120.0)
    assert ga["median_gap"] == pytest.approx(0.2)
    assert ga["gap_q1"] == pytest.approx(0.15)
    assert ga["gap_q3"] == pytest.approx(0.25)
    assert ga["mean_runtime_s"] == pytest.approx(3.0)
    assert ga["mean_effort"] == pytest.approx(400.0)


def test_proven_infeasible(runs):
    table = summarise(runs).set_index("algo")
    assert table.loc["csp", "proven_infeasible"] == 1
    assert table.loc["csp", "mean_effort"] == pytest.approx(20.0)