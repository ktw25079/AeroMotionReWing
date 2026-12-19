"""Geometric checks specific to the Stage 15 assembly. All dimensions are in mm."""
import csv
import math
import re
from pathlib import Path

from check_wing_design import mount_widths, plate_dimensions

CAD = Path(__file__).resolve().parents[1] / "cad"


def cylinder(step, name):
    """Read a closed, full cylinder with two end faces and a translated local frame."""
    part = step.split(f"PRODUCT('AERO_REAR_WING_{name}'", 1)[1].split("PRODUCT('", 1)[0]

    def entity(key):
        return step.split(f"\n#{key} = ", 1)[1].split(";", 1)[0]

    def frame(key):
        position, axis, xdir = re.findall(r"#(\d+)", entity(key))
        return [tuple(map(float, entity(n).split("',(")[1].split(")")[0].split(",")))
                for n in (position, axis, xdir)]

    if (part.count("ADVANCED_FACE(") != 3 or part.count("FACE_BOUND(") != 3
            or part.count("PLANE(") != 2 or part.count("CYLINDRICAL_SURFACE(") != 1):
        raise ValueError("Review the end faces and check for bores")
    target = re.search(r"ITEM_DEFINED_TRANSFORMATION\('','',#11,#(\d+)\)", part)[1]
    offset, z, x = frame(target)
    if (frame(11)[0] != (0, 0, 0) or frame(11)[1:] != [z, x]
            or z != (0, 0, 1) or x != (1, 0, 0)):
        raise ValueError("Expected a translation in the STEP assembly")
    axis, radius = re.search(r"CYLINDRICAL_SURFACE\('',#(\d+),([\d.]+)\)", part).groups()
    centre, direction, _ = frame(axis)
    if abs(direction[1]) != 1 or direction[0] or direction[2]:
        raise ValueError("Expected parallel Y axes")
    ends = sorted(frame(key)[0][1] + offset[1] for key in re.findall(r"PLANE\('',#(\d+)", part))
    return (centre[0]+offset[0], centre[2]+offset[2]), float(radius), ends


def intersection(c1, c2):
    (p, a, y1), (q, b, y2) = c1, c2
    distance = math.dist(p, q)
    length = min(y1[1], y2[1]) - max(y1[0], y2[0])
    if not (length > 0 and abs(a-b) < distance < a+b):
        raise ValueError("Recheck the plane of intersection")
    # Areas of the two circular segments cut by the common chord.
    x = (distance**2 + a**2 - b**2) / (2*distance)
    area = sum(r*r*math.acos(h/r) - h*math.sqrt(r*r-h*h)
               for r, h in [(a, x), (b, distance-x)])
    return distance, length, area, area * length


def main():
    step = (CAD / "Stage15_assembly.step").read_text(encoding="ascii", errors="replace")
    with (CAD / "parts.csv").open(encoding="utf-8-sig") as f:
        parts = list(csv.DictReader(f))
    if len(parts) != 209 or len({r["part_name"] for r in parts}) != 209:
        raise ValueError("Review Stage 15 part list")
    with (CAD / "assembly_groups.csv").open(encoding="utf-8-sig") as f:
        for group in csv.DictReader(f):
            members = [p for p in parts if p["assembly_group"] == group["assembly_group"]]
            if len(members) != int(group["part_count"]) or not math.isclose(
                    sum(float(r["volume_mm3"]) for r in members), float(group["volume_mm3"]),
                    abs_tol=.01):
                raise ValueError(group["assembly_group"])
    envelope = [max(float(p[f"{a}max_mm"]) for p in parts)
                - min(float(p[f"{a}min_mm"]) for p in parts) for a in "xyz"]
    print("Bounds of exported part boxes (mm):", *(round(d, 3) for d in envelope))
    def wheel_centre(name):
        row = next(p for p in parts if p["part_name"] == "WHEEL_" + name)
        return [(float(row[f"{a}min_mm"]) + float(row[f"{a}max_mm"]))/2 for a in "xy"]

    fl, fr, rl, rr = map(wheel_centre, ("FL_001", "FR_001", "RL_004", "RR_003"))
    if not (math.isclose(fl[0], fr[0]) and math.isclose(rl[0], rr[0])):
        raise ValueError("Check the wheel centre coordinates")
    print(f"Wheelbase {fl[0]-rl[0]:.2f} mm, front track {abs(fl[1]-fr[1]):.2f} mm,"
          f" rear track {abs(rl[1]-rr[1]):.2f} mm")
    span, chord, thickness = plate_dimensions()
    print(f"Panel: {span:g} x {chord:g} x {thickness:g} mm, {span*chord*thickness/1000:g} cm^3")
    print("Opening, insert and axial gaps (mm):", *(round(x, 4) for x in mount_widths()))
    pair = []
    for suffix in ["SUPPORT_006", "004"]:
        centre, r, ends = cylinder(step, suffix)
        row = next(p for p in parts if p["part_name"] == "AERO_REAR_WING_"+suffix)
        volume = math.pi*r*r*(ends[1]-ends[0])
        if not math.isclose(float(row["volume_mm3"]), volume, abs_tol=.001):
            raise ValueError("Cylinder volume differs from parts list")
        for a, v in zip("xz", centre):
            midpoint = (float(row[f"{a}min_mm"]) + float(row[f"{a}max_mm"]))/2
            if abs(v-midpoint) > .001:
                raise ValueError("Check the assembly transform")
        print(f"{suffix}: XZ {centre}, radius {r}, Y {ends}")
        pair.append((centre, r, ends))
    d, length, area, volume = intersection(*pair)
    print(f"Centre distance {d:.4f} mm, common length {length:.2f} mm")
    print(f"Overlap: {area:.3f} mm^2 x {length:.2f} mm = {volume:.3f} mm^3")


if __name__ == "__main__":
    main()
