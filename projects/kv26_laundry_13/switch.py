"""Manually adjust native GDL intensity in the furnished version of KV26."""

import layout13 as room
room.o.lighting.mapfile = room.R / "lights.json"
from design import NAMES


def main():
    print("КВ 26   /   Свет в Archicad 29")
    print("Откройте kv26_laundry_13.pln. Изменения не сохраняются автоматически.")
    for i, name in enumerate(NAMES, 1):
        print(f"  {i}   {name}")
    while True:
        choice = input("Номер режима или Enter для выхода  ").strip()
        if not choice:
            return
        if choice in map(str, range(1, len(NAMES) + 1)):
            from lighting import preset

            preset(int(choice) - 1)
            print("Свет изменён. Для оценки используйте фоторендер с источниками света.")
            return
        print("Введите число от 1 до 8.")


if __name__ == "__main__":
    main()
