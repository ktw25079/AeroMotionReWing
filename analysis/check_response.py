"""Quantify the two sustained 85-degree commands and review the frozen Fz audit."""
import csv
from itertools import groupby
import json
import math
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results"


def response():
    with (RESULTS / "wing_response_0p01s.csv").open(encoding="utf-8-sig") as f:
        samples = [(float(r["time_s"]), float(r["target_aoa_deg"]), float(r["actual_aoa_deg"]))
                   for r in csv.DictReader(f)]
    if len(samples) != 6601 or any(t != i/100 or not math.isfinite(goal+value)
                                   for i, (t, goal, value) in enumerate(samples)):
        raise ValueError("Check time grid and angles")
    t, goal, value = max(samples, key=lambda r: abs(r[1]-r[2]))
    print(f"Peak tracking error {abs(goal-value):.3f} deg at {t:.2f} s")
    for at_target, block in groupby(samples, key=lambda row: row[1] == 85):
        if not at_target:
            continue
        points = list(block)
        # Ignore isolated crossings. Input precision is seven decimal places.
        if len(points) == 1:
            continue
        start, _, initial = points[0]
        end = points[-1][0]
        duration = end - start  # elapsed time between the first and last 85-degree samples
        print(f"{start:.2f} to {end:.2f} s ({duration:.2f} s), initial angle {initial:.3f} deg")
        for band in (5, 2, 1):
            last_outside = max((i for i, (_, g, v) in enumerate(points) if abs(g-v) > band),
                               default=-1)
            if last_outside == len(points)-1:
                print(f"  +/-{band} deg: not maintained")
                continue
            reached = points[last_outside + 1][0]
            delay = reached - start
            print(f"  +/-{band} deg: {reached:.2f} s, delay {delay:.2f} s "
                  f"({100*delay/duration:.1f}% of interval), held for {end-reached:.2f} s")


def review_fz():
    def load(name):
        return json.loads((RESULTS / name).read_text(encoding="utf-8-sig"))

    audit = load("stage43_r2_solver_applied_aero_validation.json")
    decision = load("stage43_r2_solver_aero_acceptance.json")
    if audit["rplt_sha256"] != decision["source_rplt_sha256"]:
        raise ValueError("The two decisions use different runs")
    fz = audit["comparisons"]["fz"]
    reference = abs(fz["worst_expected"])
    error = abs(fz["worst_actual"]-fz["worst_expected"])
    if not math.isclose(error, fz["maximum_absolute_error"]):
        raise ValueError("Check the worst Fz sample")
    initial = fz["abs_tolerance"] + reference*fz["rel_tolerance"]
    print(f"At {fz['worst_time_s']} s: Fz error {error*1000:.4f} mN"
          f" vs {initial*1000:.4f} mN originally, excess {(error-initial)*1000:.4f} mN")
    basis = decision["engineering_acceptance_basis"]
    print(f"Revised max {basis['fz_max_abs_tolerance_n']*1000:g} mN"
          f" ({100*basis['fz_max_abs_tolerance_n']/reference:.3f}% of reference)"
          f", observed {100*error/reference:.3f}%, RMS {fz['rms_error']*1000:.4f} mN")
    revised = (error <= basis["fz_max_abs_tolerance_n"]
               and fz["rms_error"] <= basis["fz_rms_tolerance_n"]
               and error/reference <= basis["fz_worst_relative_tolerance"])
    if error <= initial or fz["passed"] or not revised:
        raise ValueError("Review the archived Fz decisions")


if __name__ == "__main__":
    response()
    review_fz()
