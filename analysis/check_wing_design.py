"""Cross-check the archived RC wing geometry, equal-speed loads and torque limit."""
import csv
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def plate_dimensions():
    """Read the 12 straight edges of the rectangular panel in this STEP export."""
    step = (ROOT / "cad/Stage15_assembly.step").read_text(encoding="ascii", errors="replace")
    first = step.index("PRODUCT('AERO_REAR_WING_001'")
    part = step[first:step.index("PRODUCT('AERO_REAR_WING_002'", first)]
    xyz = {k: tuple(map(float, coords.split(","))) for k, coords in
           re.findall(r"#(\d+) = CARTESIAN_POINT\('',\(([^)]+)\)\)", part)}
    pts = {k: xyz[v] for k, v in re.findall(r"#(\d+) = VERTEX_POINT\('',#(\d+)\)", part)}
    edges = re.findall(r"EDGE_CURVE\('',#(\d+),#(\d+),", part)
    sizes = [round(math.dist(pts[a], pts[b]), 5) for a, b in edges]
    if len(pts) != 8 or len(set(sizes)) != 3 or any(sizes.count(x) != 4 for x in sizes):
        raise ValueError("Expected a rectangular STEP solid with three sets of four edges")
    return sorted(set(sizes), reverse=True)


def mount_widths():
    """Axial projections only. Check that the three STEP placements preserve Y."""
    step = (ROOT / "cad/Stage15_assembly.step").read_text(encoding="ascii", errors="replace")
    parts = {}
    for label in ("SUPPORT_003", "004", "SUPPORT_004"):
        part = step.split(f"PRODUCT('AERO_REAR_WING_{label}'", 1)[1].split("PRODUCT('", 1)[0]
        placement = re.search(r"ITEM_DEFINED_TRANSFORMATION\('','',#11,#(\d+)\)", part)[1]
        axis = step.split(f"#{placement} = AXIS2_PLACEMENT_3D", 1)[1].split(";", 1)[0]
        vectors = []
        for key in re.findall(r"#(\d+)", axis):
            coords = step.split(f"#{key} = ", 1)[1].split(";", 1)[0].split("',(")[1]
            vectors.append(tuple(map(float, coords.split(")")[0].split(","))))
        if vectors[0][1] != 0 or vectors[1:] != [(0, 0, 1), (1, 0, 0)]:
            raise ValueError(f"Unexpected STEP placement for {label}")
        ys = [float(v) for v in re.findall(r"CARTESIAN_POINT\('',\([^,]+,([^,]+),", part)]
        parts[label] = min(ys), max(ys)
    left, center, right = parts.values()
    return (right[0] - left[1], center[1] - center[0],
            center[0] - left[1], right[0] - center[1])


def aero(angle_deg, speed_kmh):
    """Force magnitudes in N, using expressions 36–40 and 55–56 in TypeB_TEST.rmd."""
    angle = math.radians(min(90, max(0, angle_deg)))
    cl = max(0, 0.65 * math.sin(2 * angle))
    cd = 0.12 + math.sin(angle)**2 + cl**2 / (math.pi * 0.8 * 2.75)
    q_s = 0.5 * 1.225 * (speed_kmh / 3.6)**2 * 0.05244
    return cd * q_s, cl * q_s


def check_model():
    """Reject changed assumptions before using the archived analytical formulas."""
    model = (ROOT / "model/TypeB_TEST.rmd").read_text(encoding="utf-8", errors="replace")
    functions = dict(re.findall(
        r"^EXPRESSION / (\d+)\s*\n, NAME = [^\n]*\n, FUNCTION = ([^\\\n]+)", model, re.M))
    expected = {
        "32": "MAX(-0.6981317007977318,MIN(EXPVAL(52),12*(EXPVAL(29)-EXPVAL(30))))",
        "33": "MAX(-3000,MIN(3000,1800*EXPVAL(32)))",
        "36": "0.12+SIN(EXPVAL(55))*SIN(EXPVAL(55))+EXPVAL(37)*EXPVAL(37)/(PI*0.8*2.75)",
        "37": "MAX(0,0.65*SIN(2*EXPVAL(55)))",
        "38": "-0.5*1.225*0.05244*EXPVAL(36)*(EXPVAL(13)/3.6)*ABS(EXPVAL(13)/3.6)",
        "40": "-EXPVAL(56)*0.05244*EXPVAL(37)",
        "52": "1.396263401595464+0.2617993877991494*EXPVAL(28)",
        "55": "MAX(0,MIN(PI/2,EXPVAL(54)*PI/180))",
        "56": "0.5*1.225*(EXPVAL(13)/3.6)*(EXPVAL(13)/3.6)",
    }
    for number, formula in expected.items():
        if functions.get(number) != formula:
            raise ValueError(f"Recheck archived expression {number} before using these formulas")


def main():
    check_model()
    span, chord, thickness = plate_dimensions()
    print(f"Panel (mm): {span:g} x {chord:g} x {thickness:g}")
    area = span * chord / 1e6
    print(f"S = {area:.5f} m^2, AR = {span/chord:.4f}")
    if not math.isclose(area, 0.05244) or round(span / chord, 2) != 2.75:
        raise ValueError("Check panel dimensions against expressions 36 and 38")

    # Sensitivity only. Same isotropic material, planform and thin-plate model.
    for delta in (-0.2, 0.0, 0.2):
        t = thickness + delta
        ratio = t / thickness
        print(f"Plate {t:.1f} mm: {area*1000*t:.3f} cm^3, "
              f"mass {ratio-1:+.2%}, flexural rigidity {ratio**3-1:+.2%}")

    opening, width, left, right = mount_widths()
    print(f"Axial projection (mm): opening {opening:g}, insert {width:g}, gaps {left:g}, {right:g}")
    speed = 26.805  # Model peak longitudinal speed, held fixed for this comparison
    for angle in (5, 40, 45, 85):
        drag, down = aero(angle, speed)
        print(f"{angle:2} deg at {speed} km/h: drag {drag:.4f} N, downforce {down:.4f} N")
        if angle in (40, 85):
            print(f"  Hinge moment per 10 mm of lever arm: {math.hypot(drag, down)*.01:.4f} N m")
    for label, v40, v45 in zip(("Drag", "Downforce"), aero(40, speed), aero(45, speed)):
        print(f"{label} reduction from 45 to 40 deg: {100*(1-v40/v45):.2f}%")
    print(f"Drag reduction 40 to 5 deg: {100*(1-aero(5,speed)[0]/aero(40,speed)[0]):.2f}%")

    with (ROOT / "results/wing_response_0p01s.csv").open(encoding="utf-8-sig") as file:
        records = list(csv.DictReader(file))
    if len(records) != 6601:
        raise ValueError("Expected 66 s at 0.01 s intervals including both endpoints")
    peak = max(records, key=lambda r: abs(float(r["servo_tz_Nm"])))
    # Full braking fraction, positive deployment (expressions 32, 33, 52).
    rate_cap = math.radians(80 + 15)
    torque_cap = min(3.0, 1.8 * rate_cap)
    applied = abs(float(peak["servo_tz_Nm"]))
    print(f"First peak at {peak['time_s']} s: {applied:.6f} N m, cap {torque_cap:.6f} N m")
    if not math.isclose(applied, torque_cap, abs_tol=1e-6):
        raise ValueError("Review deployment limit and applied torque")


if __name__ == "__main__":
    main()
