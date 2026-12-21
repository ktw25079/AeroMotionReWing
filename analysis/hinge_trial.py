"""Local hinge concept in Stage 15 coordinates (mm). Requires cadquery-ocp-novtk."""
import argparse
import math

from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Reader, STEPControl_Writer
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.gp import gp_Ax1, gp_Ax2, gp_Dir, gp_Pnt, gp_Trsf

from check_mount import CAD, cylinder, intersection

TRIAL = CAD / "hinge-trial.step"
Y = gp_Dir(0, 1, 0)


def volume(part):
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(part, props)
    return props.Mass()


def solids(path):
    reader = STEPControl_Reader()
    if reader.ReadFile(str(path)) != IFSelect_RetDone:
        raise ValueError(f"Cannot read {path.name}")
    reader.TransferRoots()
    it = TopExp_Explorer(reader.OneShape(), TopAbs_SOLID)
    while it.More():
        yield it.Current()
        it.Next()


def build():
    path = CAD / "Stage15_assembly.step"
    step = path.read_text(encoding="ascii", errors="replace")
    pin, boss = (cylinder(step, name) for name in ("SUPPORT_006", "004"))
    (x, z), r, ends = boss
    if abs(intersection(pin, boss)[3] - 258.31) > .01 or (x, z) != (-95.4, 196.3):
        raise ValueError("Check the original two cylinders")
    # Select the original AERO_REAR_WING_002 by volume, then verify its attachment.
    arms = [s for s in solids(path) if abs(volume(s)-2968.1221) < .001]
    if len(arms) != 1:
        raise ValueError("Check the wing arm")

    def cyl(radius, start, end):
        axis = gp_Ax2(gp_Pnt(x, start, z), Y)
        return BRepPrimAPI_MakeCylinder(axis, radius, end-start).Shape()

    def box(x0, y0, y1, z1):
        return BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, 183.3), gp_Pnt(-86.4, y1, z1)).Shape()

    # Raise cheek tops by 3 mm and recess the web by 1 mm within the 17 mm opening.
    support = box(-89.9, -111.5, -94.5, 197.8)
    for y0 in (-116, -94.5):
        support = BRepAlgoAPI_Fuse(support, box(-100.4, y0, y0+4.5, 202.3)).Shape()
    sleeve = cyl(r, *ends)
    if volume(BRepAlgoAPI_Common(arms[0], sleeve).Shape()) < 1:
        raise ValueError("Arm is not attached to sleeve")
    moving = BRepAlgoAPI_Fuse(arms[0], sleeve).Shape()
    bore = cyl(3.3, -118, -88)
    return (cyl(pin[1], *pin[2]), BRepAlgoAPI_Cut(moving, bore).Shape(),
            BRepAlgoAPI_Cut(support, bore).Shape())


def gap(a, b):
    test = BRepExtrema_DistShapeShape(a, b)
    if not test.IsDone():
        raise ValueError("Distance calculation failed")
    return test.Value()


def verify(parts, expected):
    if len(parts) != 3 or not all(BRepCheck_Analyzer(p).IsValid() for p in parts):
        raise ValueError("Expected three valid solids")
    pin, arm, support = sorted(parts, key=volume)
    for p, q in zip((pin, arm, support), sorted(expected, key=volume)):
        if abs(volume(p)-volume(q)) > .001 or gap(p, q) > 1e-6:
            raise ValueError("Review STEP export")
    axis = gp_Ax1(gp_Pnt(-95.4, -103, 196.3), Y)
    gaps = []
    for angle in range(-40, 41):
        rotation = gp_Trsf()
        rotation.SetRotation(axis, math.radians(angle))
        swung = BRepBuilderAPI_Transform(arm, rotation, True).Shape()
        gaps.append((gap(pin, swung), gap(swung, support)))
    limits = min(g[0] for g in gaps), min(g[1] for g in gaps), gap(pin, support)
    print("Volumes (mm^3):", *(round(volume(p), 5) for p in (pin, arm, support)))
    print("81 positions, min pin/arm, arm/support and pin/support gaps (mm):", limits)
    if not all(math.isclose(x, y, abs_tol=1e-6) for x, y in zip(limits, (.1, .7, .1))):
        raise ValueError("Unexpected clearance in the local joint")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true", help="export only the trial joint")
    args = parser.parse_args()
    shapes = build()
    if args.write:
        writer = STEPControl_Writer()
        for shape in shapes:
            if writer.Transfer(shape, STEPControl_AsIs) != IFSelect_RetDone:
                raise ValueError("STEP transfer failed")
        if writer.Write(str(TRIAL)) != IFSelect_RetDone:
            raise ValueError("STEP export failed")
        lines = TRIAL.read_text(encoding="ascii").splitlines()
        TRIAL.write_text("".join(line.rstrip()+"\n" for line in lines), encoding="ascii", newline="\n")
    verify(list(solids(TRIAL)), shapes)
