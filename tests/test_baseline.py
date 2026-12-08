"""Regression tests for the frozen baseline (S0). Standard pytest; run:  python -m pytest -q
Numbers here are the ones printed in the manuscript (see results/results.json)."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import mirror                        # noqa: E402
import methods                       # noqa: E402
import reproduce_paper as rp         # noqa: E402


def test_mirror_matches_recorded_codesys_snapshots():
    total = fails = 0
    for _l, fault, sensor, inject, scan, exp in mirror.CHECKS:
        got = mirror.run(fault, sensor, inject, scan, {scan})[scan]
        for _n, e, g in mirror.compare_fields(exp, got):
            total += 1
            fails += (e != g)
    assert (total, fails) == (63, 0)


def test_methods_selftest_reproduces_verified_first_alarms():
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        assert methods.self_test() == 0


def test_simulate_scans_parameter():
    assert len(methods.simulate(0, 1, 0)) == 3000            # default unchanged
    assert len(methods.simulate(0, 1, 0, scans=1234)) == 1234


def test_product_period_is_501():
    ev = methods.simulate(0, 1, 0, scans=1100)
    rises = [g for g, ed, _ in ev if ("R", 1) in ed]
    assert rises[:2] == [50, 551]                             # 551 - 50 = 501


def test_healthy_50000_scans_no_alarms():
    ev = methods.simulate(0, 1, 0, scans=50000)
    assert methods.b1_alarms(ev) == [] and methods.b2_alarms(ev) == []


def test_main_grid_rule_E_counts():
    rows = rp.run_grid(rp.MAIN_GRID)
    s = rp.summary(rows, "main")
    assert (s["B1"]["ruleE_on"], s["B2"]["ruleE_on"], s["B3"]["ruleE_on_correct"]) == (22, 44, 10)
    assert (s["B1"]["ruleE_off"], s["B2"]["ruleE_off"]) == (60, 60)
    assert (s["B3"]["ruleE_issued"], s["B3"]["ambiguous"]) == (74, 46)


@pytest.mark.slow
def test_reproduce_paper_all_checks_pass():
    import contextlib, io
    rp.results.clear()
    with contextlib.redirect_stdout(io.StringIO()):
        assert rp.main() == 0
    assert len(rp.results) == 57 and all(rp.results)
