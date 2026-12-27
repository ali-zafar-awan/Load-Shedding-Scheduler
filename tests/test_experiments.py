import pandas as pd
import pytest

from src.experiments import ALGOS, CSV_COLUMNS, run_one
from src.metrics import summarise


def test_feasible_house_has_no_unserved_energy():
    for algo in ALGOS:
        row = run_one((4, 0, "light", algo, 0, 5))
        assert set(row) <= set(CSV_COLUMNS)
        assert row["status"] != "error"
        assert row["feasible"]
        assert row["unserved_wh"] == 0


def test_no_schedule_leaves_unserved_empty():
    # n = 8, instance 0, heavy outages: no legal schedule exists
    row = run_one((8, 0, "heavy", "csp", 0, 5))
    assert row["status"] == "complete"
    assert not row["feasible"]
    assert "unserved_wh" not in row


def test_summary_gets_mean_unserved_energy():
    row = run_one((4, 0, "light", "ga", 0, 5))
    runs = pd.DataFrame([row, {**row, "seed": 1, "unserved_wh": 50}],
                        columns=CSV_COLUMNS)
    table = summarise(runs)
    assert table.loc[0, "mean_unserved_wh"] == pytest.approx(25)
