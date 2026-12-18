"""Dimensioned plan and Y projections of the archived STEP, in millimetres."""
import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager, pyplot as plt
from matplotlib.patches import Rectangle

from check_wing_design import ROOT, mount_widths, plate_dimensions


def draw(dark):
    span, chord, thick = plate_dimensions()
    gap, center, left, right = mount_widths()
    if dark:
        paper, ink, muted, rule = "#111B29", "#F0F6FF", "#B5C8DF", "#34485E"
        blue, blue_fill, teal, teal_fill = "#62B1FF", "#1D3D60", "#54DABF", "#143E41"
    else:
        paper, ink, muted, rule = "#F7FAFE", "#102C46", "#425D76", "#CBD9E6"
        blue, blue_fill, teal, teal_fill = "#096BC6", "#DDEEFF", "#007C71", "#DCF5EF"
    fig = plt.figure(figsize=(12, 4.65), facecolor=paper)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1200), ylim=(465, 0))
    ax.set_axis_off()

    def label(x, y, s, size=14, color=ink, align="center", weight="normal", angle=0):
        ax.text(x, y, s, ha=align, va="center", fontsize=size, color=color,
                weight=weight, rotation=angle)

    def line(x1, y1, x2, y2, color=muted, ls="-"):
        ax.plot([x1, x2], [y1, y2], lw=1.0, color=color, ls=ls)

    def dim(x1, x2, y, edge, value):
        for x in (x1, x2):
            line(x, edge, x, y + (7 if edge < y else -7))
        line(x1, y, x2, y)
        ax.scatter([x1], [y], marker="<", color=muted, s=46)
        ax.scatter([x2], [y], marker=">", color=muted, s=46)
        label((x1+x2)/2, y-20 if edge > y else y+21, value, 15, weight="bold")

    label(42, 43, "리어윙 판과 지지부", 20, align="left", weight="bold")
    label(1156, 43, "초기 STEP 형상     /     단위  mm", 13, muted, "right")
    line(42, 79, 1158, 79, rule)
    line(662, 105, 662, 427, rule)
    label(42, 115, "윙 판의 평면 치수", 15, blue, "left", "bold")
    x, y, width = 107, 205, 505
    height = width * chord / span
    ax.add_patch(Rectangle((x, y), width, height, facecolor=blue_fill, ec=blue, lw=1.7))
    dim(x, x+width, 185, y-4, f"{span:g}")
    for yy in (y, y+height):
        line(66, yy, x-4, yy)
    line(74, y, 74, y+height)
    for yy, symbol in [(y, "^"), (y+height, "v")]:
        ax.scatter([74], [yy], marker=symbol, color=muted, s=46)
    label(51, y+height/2, f"{chord:g}", 15, weight="bold", angle=90)
    label(360, 278, f"기준 면적  {span*chord/1e6:.5f} m²", 17, blue, weight="bold")
    label(360, 318, f"두께 {thick:g} mm     ·     종횡비 {span/chord:.2f}", 14)
    label(360, 426, "판의 실제 모서리 길이를 사용했습니다.", 12, muted)
    label(706, 115, "지지부의 Y축 방향 폭", 15, teal, "left", "bold")
    scale, cx = 16, 931
    lo, hi = cx-gap*scale/2, cx+gap*scale/2
    dim(lo, hi, 185, 209, f"안쪽 폭  {gap:g}")
    for pos in (lo-4.5*scale, hi):
        ax.add_patch(Rectangle((pos, 212), 4.5*scale, 109, fc=blue_fill, ec=blue, lw=1.5))
        label(pos+2.25*scale, 266, "지지부", 12, blue, weight="bold")
    a, b = lo+left*scale, hi-right*scale
    ax.add_patch(Rectangle((a, 212), b-a, 109, fc=teal_fill, ec=teal, lw=1.5))
    label(cx, 266, "윙 연결부", 15, teal, weight="bold")
    dim(a, b, 342, 325, f"연결부 폭  {center:g}")
    label(cx, 426, f"좌우 간격  {left:g} mm  /  {right:g} mm", 14, weight="bold")
    suffix = "-dark" if dark else ""
    fig.savefig(ROOT / "cad" / f"wing-dimensions{suffix}.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    available = {f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams["font.family"] = next(name for name in
        ("Pretendard", "Malgun Gothic", "Noto Sans CJK KR", "Apple SD Gothic Neo")
        if name in available)
    for mode in (False, True):
        draw(mode)
