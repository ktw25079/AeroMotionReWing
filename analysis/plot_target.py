"""Compare the recorded targets and torque channels around 29.48 s."""
import matplotlib
matplotlib.use("Agg")
from matplotlib import font_manager, pyplot as plt

from check_target import ROOT, load


def draw(trace, dark):
    colors = (("#111B29", "#F0F6FF", "#B5C8DF", "#34485E", "#62B1FF", "#FFAB66", "#54DABF")
              if dark else ("#F7FAFE", "#102C46", "#425D76", "#CBD9E6", "#096BC6", "#BB500C", "#007C71"))
    bg, ink, sub, grid, blue, orange, teal = colors
    time, target, rebuilt, actual, _, command, applied = zip(*trace[40:61])
    fig = plt.figure(figsize=(11.5, 7), facecolor=bg)
    fig.text(.045, .922, "리어윙 목표각과 적용 토크", fontsize=20, weight="bold", color=ink)
    fig.text(.952, .924, "29.40~29.60초   ·   0.01초 간격", fontsize=13, color=sub, ha="right")
    top = fig.add_axes([.094, .555, .85, .245], facecolor=bg)
    bot = fig.add_axes([.094, .142, .85, .245], facecolor=bg, sharex=top)
    top.plot(time, target, "o-", color=orange, ms=5, lw=2, label="기록 목표각")
    top.plot(time, rebuilt, "o--", color=blue, mfc=bg, ms=6, lw=1.9, label="같은 시각의 재계산값")
    top.plot(time, actual, "-", color=teal, lw=2, label="해석 윙각")
    bot.plot(time, command, "o-", color=orange, ms=5, lw=2, label="토크 지령")
    bot.plot(time, applied, "o-", color=teal, ms=4, lw=2, label="솔버 적용값")
    for ax, title in [(top, "윙각 (°)"), (bot, "서보 토크 (N·m)")]:
        ax.spines[:].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=grid, lw=.8)
        ax.set_xlim(29.398, 29.602)
        ax.tick_params(colors=sub, length=0, pad=8, labelsize=12)
        ax.axvspan(29.476, 29.484, color=blue, alpha=.12, lw=0)
        ax.text(0, 1.13, title, transform=ax.transAxes, color=ink, weight="bold", fontsize=14)
        ax.legend(loc="lower right", bbox_to_anchor=(1, 1.045), ncol=3, frameon=False,
                  fontsize=12, labelcolor=ink, borderaxespad=0, handlelength=1.7, columnspacing=1.6)
    top.tick_params(labelbottom=False)
    top.set(ylim=(-2, 46), yticks=(0, 10, 20, 30, 40))
    bot.set(ylim=(-.28, 2.9), yticks=(0, .5, 1, 1.5, 2, 2.5))
    bot.set_xticks([i/100 for i in range(2940, 2961, 2)])
    bot.set_xlabel("해석 시간 (s)", color=sub, labelpad=10, fontsize=12)
    for ax, y, label in [(top, 31, f"{target[8]:.0f}° / {rebuilt[8]:.0f}°"),
                         (bot, 1.86, f"{command[8]:.2f} / {applied[8]:.2f}")]:
        ax.text(29.489, y, label, color=ink, fontsize=12, weight="bold")
    suffix = "-dark" if dark else ""
    fig.savefig(ROOT / "assets" / f"target-trace{suffix}.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    fonts = {f.name for f in font_manager.fontManager.ttflist}
    plt.rcParams["font.family"] = next((f for f in ("Pretendard", "Malgun Gothic",
        "Apple SD Gothic Neo", "Noto Sans CJK KR", "NanumGothic") if f in fonts), "sans-serif")
    data, _ = load()
    for mode in (False, True):
        draw(data, mode)
