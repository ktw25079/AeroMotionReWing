"""Pair same-interval target changes with angle and force changes in the solver."""
import argparse
import csv
import json
from math import isfinite
from statistics import median
from zipfile import ZipFile

from check_target import RESULTS, load, samples
from check_wing_design import aero, check_model

CSV = RESULTS / "jump_loads.csv"
HEADER = ("time_s", "drag_N", "downforce_N")


def extract():
    audit = json.loads((RESULTS / "stage43_r2_solver_applied_aero_validation.json")
                       .read_text(encoding="utf-8-sig"))
    forces = audit["channel_names"]["solver_aero"]
    with ZipFile(RESULTS / "Plot_66s.zip") as archive:
        data = archive.read("TypeB_TEST.rplt")
    series = samples(data, ["TIME", forces["fx"], forces["fz"]], rows=6601, columns=3501)
    # Forward motion. Both documented force components are negative in this window.
    return [(t, -fx, -fz) for i, (t, fx, fz) in enumerate(series) if 2900 <= i <= 3200]


def series():
    check_model()
    trace, inputs = load()
    with CSV.open(encoding="utf-8") as src:
        data = csv.reader(src)
        if tuple(next(data)) != HEADER:
            raise ValueError("Unexpected units")
        forces = [tuple(map(float, r)) for r in data]
    rows = []
    for (t, target, _, actual, *_), raw, (stamp, drag, down) in zip(
            trace, inputs, forces, strict=True):
        if not all(isfinite(x) for x in (stamp, drag, down)) or abs(stamp-t) > 1e-8:
            raise ValueError("Invalid force or misaligned sample")
        predicted = aero(actual, raw[1])
        if drag <= 0 or down <= 0 or abs(drag-predicted[0]) > .00024 or abs(down-predicted[1]) > .00356:
            raise ValueError(f"Force sign, units or model inconsistent at {t}")
        rows.append((t, target, actual, drag, down))
    return rows


def changes(rows):
    return [(b[0], *(abs(y-x) for x, y in zip(a[1:], b[1:])))
            for a, b in zip(rows, rows[1:])]


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="extract the 301-row force series")
    mode.add_argument("--plot", action="store_true", help="cross-check the CSV against Plot")
    args = parser.parse_args()
    if args.write:
        source = extract()
        with CSV.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(HEADER)
            writer.writerows([[f"{v:.12f}" for v in r] for r in source])
    rows = series()
    if args.plot:
        for r, (t, drag, down) in zip(rows, extract(), strict=True):
            if max(abs(a-b) for a, b in zip((r[0], r[3], r[4]), (t, drag, down))) > 1e-9:
                raise ValueError("Forces differ from archived Plot")
    delta = changes(rows)
    for jump, size in ((True, 73), (False, 227)):
        group = [r for r in delta if (r[1] > 20) == jump]
        if len(group) != size:
            raise ValueError("Unexpected interval count")
        print(f"Jump={jump}, n={size}, absolute changes per 0.01 s, median / maximum")
        for j, label in enumerate(("target deg", "wing deg", "drag mN", "downforce mN"), 1):
            values = [r[j]*(1000 if j >= 3 else 1) for r in group]
            print(label, f"{median(values):.6f} / {max(values):.6f} at {group[values.index(max(values))][0]:.2f} s")
    print("Ranges:", [(min(col), max(col)) for col in zip(*rows)])
    print("Example:", rows[47:50])


if __name__ == "__main__":
    main()
