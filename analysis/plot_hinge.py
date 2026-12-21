"""XZ sections at the middle of the hinge, using the two STEP cylinder profiles."""
from matplotlib import use
use("Agg")
from matplotlib import font_manager, pyplot as plt
from matplotlib.patches import Circle, Rectangle
from check_mount import CAD, cylinder


def draw(pin, boss, dark):
    bg, ink, sub, blue, red, green, web = (
        ("#111B29", "#F0F6FF", "#B5C8DF", "#62B1FF", "#FFAB66", "#54DABF", "#35465A")
        if dark else ("#F7FAFE", "#102C46", "#425D76", "#096BC6", "#B9450B", "#00796B", "#CBD9E6"))
    fig = plt.figure(figsize=(11.5, 5.75), facecolor=bg)
    fig.text(.04, .902, "리어윙 힌지 단면", fontsize=20, weight="bold", color=ink)
    fig.text(.96, .908, "Y = −103 mm   ·   같은 축척   ·   연결 암 생략", ha="right", color=sub)
    for k in range(2):
        x0 = .04 + k*.486
        ax = fig.add_axes([x0, .186, .434, .57], facecolor=bg)
        ax.set(xlim=(-103, -85), ylim=(187, 201), aspect="equal")
        ax.axis("off")
        ax.text(.5, 1.075, ("초기 조립체", "동축 핀과 관통 구멍")[k],
                ha="center", transform=ax.transAxes, color=ink, fontsize=15, weight="bold")
        web_x = (-90.9, -89.9)[k]
        ax.add_patch(Rectangle((web_x, 187), -86.4-web_x, 10.8, color=web))
        ax.text((web_x-86.4)/2, 189.1, "지지대", ha="center", color=ink, fontsize=11)
        p, r = pin[:2] if not k else (boss[0], pin[1])
        b, rb = boss[:2]
        ring = Circle(b, rb, color=blue, alpha=.88)
        ax.add_patch(ring)
        if k:
            ax.add_patch(Circle(b, 3.3, color=bg))
        ax.add_patch(Circle(p, r, color=green))
        if not k:
            overlap = Circle(p, r, color=red)
            ax.add_patch(overlap)
            overlap.set_clip_path(ring)
            ax.plot(*zip(b, p), "o--", color=bg, ms=5, lw=1.5)
        else:
            ax.plot(*p, "+", ms=12, mew=1.8, color=bg)
        ax.text(b[0]-1, 189.5, ("중심 거리 4.243 mm", "핀 Ø6.4 / 구멍 Ø6.6")[k],
                color=ink, weight="bold", ha="center", fontsize=12)
        ax.text(.5, -.128, ("핀과 연결부 겹침 258.31 mm³", "핀 둘레 여유 0.10 mm")[k],
                transform=ax.transAxes, color=(red, green)[k], weight="bold", ha="center", fontsize=14)
    for x, text, color in ((.33, "연결부", blue), (.49, "핀", green), (.61, "겹친 영역", red)):
        fig.text(x, .036, "●", color=color)
        fig.text(x+.025, .036, text, color=sub)
    suffix = "-dark" if dark else ""
    fig.savefig(CAD / f"hinge-trial{suffix}.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    fonts = {f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams.update({"font.family": next((f for f in ("Pretendard", "Malgun Gothic",
        "Apple SD Gothic Neo", "Noto Sans CJK KR", "NanumGothic") if f in fonts), "sans-serif"),
        "font.size": 12})
    step = (CAD / "Stage15_assembly.step").read_text(encoding="ascii", errors="replace")
    for mode in (False, True):
        draw(cylinder(step, "SUPPORT_006"), cylinder(step, "004"), mode)
