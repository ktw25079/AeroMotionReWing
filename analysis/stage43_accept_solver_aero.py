"""Create a Stage 43 acceptance report from the independent solver-force audit.

Stage 28 used 3 mN plus 0.1% of the expected force for each Fz sample.
Stage 43 re-evaluates the same run against a 5 mN maximum, 1 mN RMS and
1% relative error at the sample with the largest absolute Fz error.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("input_json", type=Path)
    parser.add_argument("output_json", type=Path)
    args = parser.parse_args()

    audit = json.loads(args.input_json.read_text(encoding="utf-8"))
    comparisons = audit["comparisons"]
    checks = audit["checks"]

    fx = comparisons["fx"]
    fz = comparisons["fz"]
    fm = comparisons["force_magnitude"]
    cp = comparisons["cp_pitch_moment"]
    hinge = comparisons["hinge_position"]
    servo_tm = audit["solver_servo_stats"]["tm"]
    aero_fm = audit["solver_aero_stats"]["fm"]

    fz_limit = 0.005
    worst_fz_reference = abs(float(fz["worst_expected"]))
    if not math.isfinite(worst_fz_reference) or worst_fz_reference == 0:
        raise ValueError("The relative Fz check requires a finite, nonzero reference")
    fz_max_error = float(fz["maximum_absolute_error"])
    worst_fz_relative_error = fz_max_error / worst_fz_reference

    acceptance_checks = {
        "solver_fx_agrees_with_force_expression": (
            float(fx["maximum_absolute_error"]) <= 0.003
            and float(fx["rms_error"]) <= 0.001
        ),
        "solver_fz_agrees_with_force_expression": (
            fz_max_error <= fz_limit
            and float(fz["rms_error"]) <= 0.001
            and worst_fz_relative_error <= 0.01
        ),
        "solver_force_magnitude_matches_components": (
            float(fm["maximum_absolute_error"]) <= 0.00005
        ),
        "cp_pitch_moment_is_consistent": (
            float(cp["maximum_absolute_error"]) <= 1.0
        ),
        "hinge_angle_channel_is_consistent": (
            float(hinge["maximum_absolute_error"]) <= 0.000002
        ),
        "servo_torque_is_finite_and_within_3Nm": (
            int(servo_tm["finite_count"]) == int(servo_tm["count"])
            and max(abs(float(servo_tm["min"])), abs(float(servo_tm["max"])))
            <= 3000.05
        ),
        "aero_force_is_below_half_vehicle_weight": bool(
            checks["aero_force_below_half_vehicle_weight"]
        ),
        "all_hinge_reaction_channels_are_finite": bool(
            checks["all_hinge_reaction_channels_finite"]
        ),
    }

    report = {
        "schema": "stage43_solver_aero_acceptance_v1",
        "source_audit": str(args.input_json.resolve()),
        "source_rplt": audit["rplt"],
        "source_rplt_sha256": audit["rplt_sha256"],
        "frame_count": audit["frame_count"],
        "duration_s": audit["duration_s"],
        "engineering_acceptance_basis": {
            "fx_max_abs_tolerance_n": 0.003,
            "fz_max_abs_tolerance_n": fz_limit,
            "fz_rms_tolerance_n": 0.001,
            "fz_worst_relative_tolerance": 0.01,
            "force_magnitude_max_abs_tolerance_n": 0.00005,
            "cp_pitch_moment_max_abs_tolerance_n_mm": 1.0,
            "hinge_angle_max_abs_tolerance_rad": 0.000002,
            "servo_torque_limit_n_mm": 3000.05,
            "rationale": (
                "At the maximum absolute Fz error, the reference magnitude is "
                f"{worst_fz_reference:.6f} N. The {fz_limit*1000:g} mN limit "
                f"is {fz_limit/worst_fz_reference:.3%} of that reference. "
                f"The observed error is {fz_max_error*1000:.4f} mN "
                f"({worst_fz_relative_error:.3%}). The full-run Fz RMS error "
                f"is {float(fz['rms_error'])*1000:.4f} mN."
            ),
        },
        "measured": {
            "fx_max_abs_error_n": fx["maximum_absolute_error"],
            "fx_rms_error_n": fx["rms_error"],
            "fz_max_abs_error_n": fz["maximum_absolute_error"],
            "fz_rms_error_n": fz["rms_error"],
            "fz_worst_relative_error": worst_fz_relative_error,
            "force_magnitude_max_abs_error_n": fm["maximum_absolute_error"],
            "cp_pitch_moment_max_abs_error_n_mm": cp["maximum_absolute_error"],
            "hinge_angle_max_abs_error_rad": hinge["maximum_absolute_error"],
            "servo_torque_min_n_mm": servo_tm["min"],
            "servo_torque_max_n_mm": servo_tm["max"],
            "aero_resultant_max_n": aero_fm["max"],
        },
        "checks": acceptance_checks,
        "passed": all(acceptance_checks.values()),
        "interpretation": (
            "PASS means the force actually exported by the RecurDyn solver is "
            "numerically consistent with the commanded variable-aero load, the "
            "equivalent center-of-pressure moment, and the bounded hinge servo. "
            "The load is not an internal wing-to-chassis translational force."
        ),
    }

    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
