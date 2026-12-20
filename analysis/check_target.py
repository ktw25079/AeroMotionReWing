"""Trace the 29–32 s target changes back to the archived Plot and RMD."""
import argparse
import csv
from math import degrees, isfinite, radians
from pathlib import Path
from zipfile import ZipFile

from read_plot import samples

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
CSV = RESULTS / "target_trace.csv"
FIELDS = ("time_s", "speed_kmh", "yaw_deg_s", "lateral_g", "corner_fraction",
          "brake_fraction", "park_fraction", "straight_q_rad", "base_q_rad",
          "brake_q_rad", "target_q_rad", "request_q_rad", "target_deg", "actual_deg",
          "command_Nm", "applied_Nm")
REQ = "Request/Expressions/"
COLUMNS = [
    "TIME", REQ+"ExRq_chassis_vel/F1(Ex_mea_chassis_vx)",
    REQ+"ExRq_chassis_vel/F6(Ex_mea_chassis_yaw_rate)",
    REQ+"ExRq_chassis_acc/F2(Ex_mea_chassis_accy)",
    *("Expression/TRX27_EXPR_WING_"+x+"/Value" for x in (
        "CORNER_FRACTION", "BRAKE_FRACTION", "PARK_FRACTION", "STRAIGHT_TARGET_Q_RAD",
        "BASE_TARGET_Q_RAD", "BRAKE_TARGET_Q_RAD")),
    "Expression/TRX25_EXPR_WING_TARGET_Q_RAD/Value",
    REQ+"TRX28_REQ_STARTUP_STABILIZATION/F6(TRX25_EXPR_WING_TARGET_Q_RAD)",
    REQ+"TRX43_REQ_ACTIVE_WING_PROOF/F2(TRX27_EXPR_WING_TARGET_AOA_DEG)",
    REQ+"TRX43_REQ_ACTIVE_WING_PROOF/F3(TRX27_EXPR_WING_ACTUAL_AOA_DEG)",
    REQ+"TRX43_REQ_ACTIVE_WING_HEALTH/F1(TRX25_EXPR_WING_SERVO_TORQUE_N_MM)",
    "Force/Rotational Single(Axial) Force/TRX25_FORCE_REAR_WING_SPEED_SERVO/TZ_Rotat_Axial",
]


def extract():
    with ZipFile(RESULTS / "Plot_66s.zip") as archive:
        data = archive.read("TypeB_TEST.rplt")
    window = []
    for i, row in enumerate(samples(data, COLUMNS, rows=6601, columns=3501)):
        if abs(row[0] - i/100) > 1e-7:
            raise ValueError("Unexpected Plot time grid")
        if 2900 <= i <= 3200:
            row[-2:] = [v/1000 for v in row[-2:]]
            window.append(row)
    return window


def step5(x):
    u = max(0., min(1., (abs(x)-0.12)/(0.55-0.12)))
    return u**3 * (10 - 15*u + 6*u*u)


def load():
    with CSV.open(encoding="utf-8") as src:
        table = csv.reader(src)
        if tuple(next(table)) != FIELDS:
            raise ValueError("Check units and channels")
        rows = [list(map(float, row)) for row in table]
    if len(rows) != 301 or any(len(r) != len(FIELDS) or not all(map(isfinite, r)) for r in rows):
        raise ValueError("Incomplete target trace")
    with (RESULTS / "wing_response_0p01s.csv").open(encoding="utf-8-sig") as f:
        response = list(csv.reader(f))[1:]
    model = (ROOT / "model/TypeB_TEST.rmd").read_text(encoding="utf-8-sig")
    for expr, token in [(44, "STEP5(ABS(EXPVAL(23)),0.12,0,0.55,1)"),
                        (29, "EXPVAL(51)+(1.48352986419518-EXPVAL(51))*EXPVAL(48)"),
                        (53, "5+EXPVAL(29)*180/PI")]:
        if token not in model.split(f"\nEXPRESSION / {expr}\n")[1].split("!")[0]:
            raise ValueError(f"Check expression {expr}")
    output = []
    for i, r in enumerate(rows, 2900):
        (t, speed, yaw, ay, corner, brake, park, straight, base, braking, q, request,
         target, actual, command, applied) = r
        ref = list(map(float, response[i]))
        if max(abs(a-b) for a, b in zip((t, target, actual, applied), ref)) > 1e-6:
            raise ValueError(f"Published time series differs at {t}")
        if speed <= 25.298222 or abs(yaw) >= 5 or brake or park or straight:
            raise ValueError("Only valid for the high-speed, non-braking window")
        # Use the recorded fractions. No steering angle is inferred from a rack displacement.
        rebuilt = 5 + 35*corner
        errors = (t-i/100, corner-step5(ay), rebuilt-(5+degrees(base)),
                  base-braking, braking-request, target-(5+degrees(q)),
                  command-1.8*radians(max(-40, min(80, 12*(target-actual)))))
        if max(map(abs, errors)) > 1e-7:
            raise ValueError(f"Channel cross-check failed at {t}")
        output.append((t, target, rebuilt, actual, ay, command, applied))
    return output, rows


def counts(trace, threshold):
    changes = [(b[1]-a[1], b[2]-a[2]) for a, b in zip(trace, trace[1:])]
    first = [i for i, (x, y) in enumerate(changes) if abs(x) > threshold]
    second = [i for i, (x, y) in enumerate(changes) if abs(y) > threshold]
    common = set(first) & set(second)
    return len(first), len(second), len(common), sum(changes[i][0]*changes[i][1] > 0 for i in common)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--plot", action="store_true", help="compare all 16 columns with Plot_66s.zip")
    mode.add_argument("--write", action="store_true", help="extract the CSV from Plot_66s.zip")
    args = parser.parse_args()
    if args.write:
        source = extract()
        with CSV.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(FIELDS)
            writer.writerows([[f"{v:.12f}" for v in row] for row in source])
    trace, raw = load()
    if args.plot:
        source = extract()
        if any(abs(x-y) > 1e-10 for a, b in zip(source, raw) for x, y in zip(a, b)):
            raise ValueError("Plot and CSV differ")
        print("Verified 301 rows and 16 columns from Plot")
    print("Threshold (deg) | stored | rebuilt | both | same direction")
    for limit in (10, 20, 30):
        print(limit, *counts(trace, limit))
    if counts(trace, 20) != (73, 8, 5, 2):
        raise ValueError("Unexpected change counts")
    print("Command / applied samples above 2 N m:",
          sum(abs(r[5]) > 2 for r in trace), sum(abs(r[6]) > 2 for r in trace))
    print("Maximum same-time difference (deg):", max(abs(r[1]-r[2]) for r in trace))
    print("Speed range (km/h), max abs yaw rate (deg/s):",
          min(r[1] for r in raw), max(r[1] for r in raw), max(abs(r[2]) for r in raw))
    for shift in (-1, 0, 1):
        mae = sum(abs(trace[i][1]-trace[i+shift][2]) for i in range(1, len(trace)-1))
        print(f"Shift {shift:+d}: MAE {mae/(len(trace)-2):.4f} deg")
    for i in (47, 48, 49):
        print("Time, stored, rebuilt, actual, ay, command, applied:", trace[i])


if __name__ == "__main__":
    main()
