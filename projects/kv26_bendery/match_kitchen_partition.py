"""Применить согласованную геометрию: ровная стена, равные кухонные перегородки, площади БТИ.

Изменение толщины сдвигает весь верхний блок, поэтому применяется воспроизводимая
пересборка, а не локальная правка одной стены. Перед ней сохраняется копия в /tmp.
"""

import shutil
import sys
from pathlib import Path

from shapely.geometry import Polygon

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[1] / "tools"))

import geometry as g
from ac import AC
from build import main as rebuild


def main():
    for room in g.ROOMS.values():
        if round(Polygon(room["poly"]).area / 1e6, 1) != room["area"]:
            raise RuntimeError("Площадь не совпадает с БТИ; пересборка отменена")
    if g.X_DINING_LEFT != g.X_B2:
        raise RuntimeError("Уступ между столовой и прихожей недопустим")
    ac = AC()
    path = Path(ac.tapir("GetProjectInfo")["projectPath"])
    if path.resolve() != (HERE / "kv26.pln").resolve():
        raise RuntimeError("Откройте kv26.pln")
    ac.tapir("SaveProject")
    shutil.copy2(path, "/tmp/kv26_before_junction_fix.pln")
    rebuild()


if __name__ == "__main__":
    main()
