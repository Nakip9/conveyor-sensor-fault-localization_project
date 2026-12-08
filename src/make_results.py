"""
make_results.py

Recomputes every baseline number of the paper from the code in this folder and writes
results/results.json. Rule of the project (MASTER_PLAN Part A.1): a number may appear in the
manuscript only if it is in results.json, and results.json is written only by this script.

Standard library only. Run from the repository root:
    python src/make_results.py
Deterministic: running it twice gives byte-identical output (no timestamps).
"""

import contextlib
import hashlib
import io
import json
import platform
import statistics as st
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
sys.path.insert(0, str(SRC))

import mirror                                   # noqa: E402
import methods                                  # noqa: E402
import reproduce_paper as rp                    # noqa: E402


def quiet(fn, *a, **k):
    """Run fn with stdout suppressed; return (result, captured_text)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        res = fn(*a, **k)
    return res, buf.getvalue()


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git_commit():
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                             capture_output=True, text=True, check=True)
        return out.stdout.strip()
    except Exception:
        return None


def mirror_checks():
    total = failures = 0
    for _label, fault, sensor, inject, scan, exp in mirror.CHECKS:
        got = mirror.run(fault, sensor, inject, scan, {scan})[scan]
        for _name, e, g in mirror.compare_fields(exp, got):
            total += 1
            failures += (e != g)
    return {"field_checks": total, "failures": failures, "snapshots": len(mirror.CHECKS)}


def grid_block(injections):
    """All algorithm counts for one injection grid, split by fault type (rule E unless stated)."""
    rows = rp.run_grid(injections)
    s = rp.summary(rows, "grid")
    block = {"n_scenarios": len(rows), "moments": [injections[0], injections[-1], len(injections)],
             "summary": s}
    for fault, name in ((1, "stuck_ON"), (2, "stuck_OFF")):
        sub = [r for r in rows if r["fault"] == fault]
        block[name] = {
            "n": len(sub),
            "B1_correct": sum(1 for r in sub if r["a1"] and r["a1"][0][2] == r["sensor"]),
            "B2_correct": sum(1 for r in sub if r["a2"] and r["a2"][0][2] == r["sensor"]),
            "B3_correct": sum(1 for r in sub if r["b3"] and r["b3"]["e"] == r["sensor"]),
            "B3_issued": sum(1 for r in sub if r["b3"] and r["b3"]["e"] is not None),
            "B3_ambiguous": sum(1 for r in sub if r["b3"] and r["b3"]["e"] is None),
        }
    return rows, block


def main():
    out = {"_about": "Written only by src/make_results.py. Do not edit by hand."}

    out["meta"] = {
        "python": platform.python_version(),
        "git_commit": git_commit(),
        "plant": {"product_period_scans": 501, "nominal_edges": {"R": [50, 250, 450], "F": [100, 300, 500]},
                  "ON_NOM": methods.ON_NOM, "GAP_NOM": methods.GAP_NOM, "GAP31_NOM": methods.GAP31_NOM},
        "source_sha256": {p.name: sha256(p) for p in sorted(SRC.glob("*.py"))},
    }

    out["mirror_vs_codesys"] = mirror_checks()
    fails, _ = quiet(methods.self_test)
    out["methods_selftest"] = {"runs": len(methods.VERIFIED), "failures": fails}

    main_rows, out["main_grid_25_to_500_step25"] = grid_block(rp.MAIN_GRID)
    _, out["shifted_grid_13_to_488_step25"] = grid_block(rp.SHIFTED_GRID)
    _, out["every_moment_2_to_500"] = grid_block(rp.ALL_MOMENTS)

    # B3 wrong committed answers and B1/B2 overlap on the main grid
    wrong = [(r["sensor"], "ON" if r["fault"] == 1 else "OFF", r["inj"]) for r in main_rows
             if r["b3"] and r["b3"]["e"] is not None and r["b3"]["e"] != r["sensor"]]
    out["main_grid_b3_wrong_commits"] = wrong

    # delays, main grid
    delays = {}
    for m in ("B1", "B2", "B3"):
        for fault, name in ((1, "ON"), (2, "OFF")):
            d, zero = rp.delay_stats(main_rows, m, fault)
            entry = {"n_gt0": len(d), "median": st.median(d) if d else None,
                     "min": min(d) if d else None, "max": max(d) if d else None, "n_zero": zero}
            if m in ("B1", "B2"):
                v = rp.visibility_delays(main_rows, m, fault)
                entry["from_visibility"] = {"median": st.median(v), "min": min(v), "max": max(v)}
            delays[f"{m}_{name}"] = entry
    out["main_grid_delays_scans"] = delays

    # healthy runs
    healthy = {}
    for scans in (3000, 50000):
        ev = methods.simulate(0, 1, 0, scans=scans)
        a1, a2 = methods.b1_alarms(ev), methods.b2_alarms(ev)
        healthy[str(scans)] = {"products": round(scans / 501, 1), "B1_alarms": len(a1),
                               "B2_alarms": len(a2), "B3_alarm": bool(a1) and bool(a2)}
    out["healthy_runs"] = healthy

    # the paper-consistency script (57 checks against the numbers printed in the paper)
    rp.results.clear()
    code, _ = quiet(rp.main)
    out["reproduce_paper"] = {"checks": len(rp.results), "passed": rp.results.count(True),
                              "failed": rp.results.count(False), "exit_code": code}

    path = ROOT / "results" / "results.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Written {path.relative_to(ROOT)}")
    print(f"  mirror vs CODESYS : {out['mirror_vs_codesys']}")
    print(f"  methods self-test : {out['methods_selftest']}")
    print(f"  reproduce_paper   : {out['reproduce_paper']}")
    return 0 if (out["mirror_vs_codesys"]["failures"] == 0 and fails == 0
                 and out["reproduce_paper"]["failed"] == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
