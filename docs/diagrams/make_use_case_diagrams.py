import os, subprocess
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, Circle, FancyArrowPatch, Rectangle

OUT = "./"


def actor(ax, x, y, label):
    ax.add_patch(Circle((x, y + 0.55), 0.18, fill=False, lw=1.6))
    ax.plot([x, x], [y + 0.37, y - 0.15], "k", lw=1.6)
    ax.plot([x - 0.3, x + 0.3], [y + 0.22, y + 0.22], "k", lw=1.6)
    ax.plot([x, x - 0.25], [y - 0.15, y - 0.6], "k", lw=1.6)
    ax.plot([x, x + 0.25], [y - 0.15, y - 0.6], "k", lw=1.6)
    ax.text(x, y - 0.95, label, ha="center", va="center", fontsize=11, fontweight="bold")


def usecase(ax, x, y, label, w=3.3, h=0.8):
    ax.add_patch(Ellipse((x, y), w, h, fill=True, fc="#eef3fb", ec="#1d3557", lw=1.4))
    ax.text(x, y, label, ha="center", va="center", fontsize=9.5)
    return (x, y, w, h)


def line(ax, p, q, style="-", label=None, arrow=False):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="->" if arrow else "-", mutation_scale=12,
                                 lw=1.2, linestyle=style, color="#333333", shrinkA=0, shrinkB=0))
    if label:
        ax.text((p[0] + q[0]) / 2 + 0.05, (p[1] + q[1]) / 2 + 0.12, label, fontsize=8.5, style="italic", ha="center")


def make(path, title, xlim, ylim, boundary, actors, cases, links, includes=(), size=(10, 6)):
    fig, ax = plt.subplots(figsize=size)
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.axis("off")
    bx, by, bw, bh, btitle = boundary
    ax.add_patch(Rectangle((bx, by), bw, bh, fill=False, ec="#555555", lw=1.5))
    ax.text(bx + bw / 2, by + bh - 0.3, btitle, ha="center", fontsize=11, fontweight="bold")
    pos = {}
    for name, (x, y, label) in actors.items():
        actor(ax, x, y, label)
        pos[name] = (x, y + 0.2)
    for name, (x, y, label) in cases.items():
        usecase(ax, x, y, label)
        pos[name] = (x, y)
    for a, c in links:
        ax_, ay = pos[a]
        cx, cy = pos[c]
        dx = -1.65 if ax_ > cx else 1.65
        line(ax, (ax_ + (-0.3 if ax_ > cx else 0.3), ay), (cx - dx, cy))
    for a, b, lab in includes:
        ax_, ay = pos[a]; bx_, by_ = pos[b]
        line(ax, (ax_ + 1.65, ay), (bx_ - 1.65, by_), style="--", label=lab, arrow=True)
    fig.savefig(path, dpi=140, bbox_inches="tight", facecolor="white")
    plt.close(fig)


make(OUT + "uc1.png", "", (0, 10), (0, 6.2), (3.2, 0.3, 4.6, 5.6, "Касица – налог"),
     {"gost": (1.2, 3.8, "Гост"), "kor": (8.9, 2.4, "Корисник")},
     {"reg": (5.5, 4.4, "Регистрација"), "prijava": (5.5, 3.0, "Пријава"), "odjava": (5.5, 1.6, "Одјава")},
     [("gost", "reg"), ("kor", "prijava"), ("kor", "odjava")], size=(9, 5.4))

make(OUT + "uc2.png", "", (0, 13.4), (0, 11), (3.0, 0.2, 10.2, 10.6, "Касица – циљеви штедње"),
     {"kor": (1.2, 5.3, "Корисник")},
     {"c1": (5.6, 9.8, "Креирање циља штедње"),
      "c2": (5.6, 8.3, "Евиденција уплате"),
      "c3": (5.6, 6.8, "Евиденција повлачења"),
      "c4": (5.6, 5.3, "Преглед напретка и статуса"),
      "c5": (5.6, 3.8, "Преглед укупне штедње"),
      "c6": (5.6, 2.3, "Калкулатор штедње"),
      "c7": (5.6, 0.9, "Брисање циља"),
      "i1": (11.2, 6.8, "Провера расположивих\nсредстава"),
      "i2": (11.2, 5.3, "Израчунавање препоручене\nмесечне штедње")},
     [("kor", "c1"), ("kor", "c2"), ("kor", "c3"), ("kor", "c4"), ("kor", "c5"), ("kor", "c6"), ("kor", "c7")],
     includes=[("c3", "i1", "«include»"), ("c4", "i2", "«include»")], size=(12, 10.5))
