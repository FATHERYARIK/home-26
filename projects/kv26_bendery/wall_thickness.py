"""Схема толщин текущей модели; значения не заменяют обмер стен."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import geometry as g
import matplotlib.pyplot as plt
from build import quad, thickness

HERE = Path(__file__).parent


def main():
    fig, ax = plt.subplots(figsize=(13, 12))
    for wall in g.WALLS:
        points = quad(wall)
        ax.fill(*zip(*points), facecolor="#cbd0d5", edgecolor="#374151", linewidth=0.7)
        x = sum(p[0] for p in points) / 4
        y = sum(p[1] for p in points) / 4
        value = round(sum(thickness(wall)) / 2)
        label = str(value)
        if wall.key == "dining_kitchen":
            label += "*"
        elif wall.key in ("wc_bath", "bath_e"):
            label += "**"
        elif wall.key == "bear_dining":
            label += "***"
        rotation = 90 if abs(wall.p2[1] - wall.p1[1]) > abs(wall.p2[0] - wall.p1[0]) else 0
        ax.text(
            x,
            y,
            label,
            ha="center",
            va="center",
            rotation=rotation,
            fontsize=10,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5},
        )
    for num, room in g.ROOMS.items():
        x, y = g.TAGS[num]
        ax.text(x, y, room["name"], ha="center", va="center", fontsize=10)
    ax.plot(*zip(*(g.BALCONY + [g.BALCONY[0]])), color="#6b7280", linewidth=1)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Толщины стен текущей модели, мм\nПроёмы условно не показаны", fontsize=15, pad=20)
    fig.text(
        0.5,
        0.04,
        "* 170 мм — как кухня/прихожая по уточнению владельца; абсолютная толщина не обмерена.\n"
        "** 105 + 105 мм — принято поровну из общей суммы 210 мм.\n"
        "*** 390 мм — расчётная привязка столовой по размерам БТИ, уступ требует обмера.\n"
        "Остальные толщины оценены по фото; точность не подтверждена обмером.\n"
        "Материалы и несущая функция стен этим чертежом не подтверждены.",
        ha="center",
        va="bottom",
        fontsize=10,
    )
    fig.subplots_adjust(bottom=0.16)
    fig.savefig(HERE / "wall_thickness.png", dpi=150, bbox_inches="tight")


if __name__ == "__main__":
    main()
