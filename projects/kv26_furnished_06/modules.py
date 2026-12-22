"""Shared nominal grid. All dimensions in mm, from the entrance to the window."""

WIDTHS = (600, 600, 450, 450, 600, 600, 300)
TITLES = ("Холодильник", "Духовка и СВЧ", "Посудомойка", "Мойка", "Сушка", "Индукция", "Чайник")
EDGES = [4250]
for width in WIDTHS:
    EDGES.append(EDGES[-1] - width)
assert EDGES == [4250, 3650, 3050, 2600, 2150, 1550, 950, 650]
AXIS = (EDGES[5] + EDGES[6]) // 2
UPPERS = ("upper-dishwasher", "upper-sink", "upper-drying", "upper-hob")


def drawer(add, s, y, width, bottom):
    # Full-extension box, 500 nominal. Allow space at the sides for runners.
    add(s, 10530, y + 2, bottom, 20, width - 4, 350, "kitchen-oak")
    z = bottom + 32
    add(s, 10556, y + 34, z, 490, width - 68, 16, "silk")
    for yy in (y + 34, y + width - 50):
        add(s, 10556, yy, z + 16, 490, 16, 191, "silk")
    add(s, 11030, y + 50, z + 16, 16, width - 100, 191, "silk")
    for yy in (y + 18, y + width - 33):
        add(s, 10555, yy, z, 500, 15, 38, "iron")


def base(add, s, y, width, drying=False):
    add(s, 10588, y, 0, 16, width, 100, "plinth")
    for yy in (y, y + width - 18):
        add(s, 10550, yy, 100, 560, 18, 768, "kitchen-oak")
    add(s, 10550, y + 18, 100, 560, width - 36, 18, "kitchen-oak")
    for x in (10620, 11010):
        for yy in (y + 30, y + width - 80):
            add(s, x, yy, 0, 50, 50, 100, "plinth", "round")
    # Front and back stretchers stay clear of the hob cutout.
    for x in (10550, 11068):
        add(s, x, y + 18, 850, 22 if x == 10550 else 42, width - 36, 18, "kitchen-oak")
    add(s, 10550, y + 18, 465, 18, width - 36, 25, "graphite")
    add(s, 10542, y, 465, 8, width, 25, "graphite")
    if not drying:
        add(s, 10542, y, 840, 8, width, 28, "graphite")
    drawer(add, s, y, width, 115)
    if not drying:
        drawer(add, s, y, width, 490)


def build(new, add, room):
    for index in (5, 6):
        key = "prep" if index == 5 else "prep-window"
        s = new(key, f"{index + 1:02} • Два ящика • {WIDTHS[index]}", room)
        base(add, s, EDGES[index + 1], WIDTHS[index])
    for i, key in enumerate(UPPERS, 2):
        y = EDGES[i + 1]
        w = WIDTHS[i]
        s = new(key, f"{i + 1:02} • Верх • {TITLES[i]} • {w}", room)
        start = y
        end = y + w

        for yy in (start, end - 18):
            add(s, 10798, yy, 1593, 330, 18, 859, "silk")
        inner = end - start - 36
        if i == 5:
            # Motor and collar can be removed from below. Middle stays clear to the top.
            for yy in (start + 18, end - 37):
                add(s, 10798, yy, 1593, 330, 19, 162, "silk")
            for yy in (start + 18, AXIS + 98):
                add(s, 10798, yy, 2434, 330, 184, 18, "silk")
            t = new("hood", "Bosch DFM064W54 • по оси панели", room)
            add(t, 10790, AXIS - 299, 1552, 290, 598, 41, "metal")
            add(t, 10804, AXIS - 263, 1593, 266, 526, 162, "iron")
            add(t, 10898, AXIS - 75, 1755, 150, 150, 45, "metal", "round")
        else:
            for z in (1593, 2434):
                add(s, 10798, start + 18, z, 330, inner, 18, "silk")
            for z in (1872, 2152):
                add(s, 10804, start + 19, z, 304, inner - 2, 18, "silk")
            add(s, 11116, start + 18, 1611, 8, inner, 823, "silk")
            add(s, 10798, start, 1552, 330, end - start, 41, "silk")
        # Align all five white front panels and top fillers to the tower transom.
        add(s, 10778, y + 2, 1593, 20, w - 4, 855, "silk")
        add(s, 10778, y, 2452, 20, w, 76, "silk")


def verify(items):
    def qs(key):
        return [p["q"] for p in items[key]["parts"]]

    for i, key in enumerate(UPPERS, 2):
        y = EDGES[i + 1]
        w = WIDTHS[i]
        assert [10778, y + 2, 1593, 20, w - 4, 855] in qs(key)
        lower = ("dish-door", "waste", "dry-base", "prep", "prep-window")[i - 2]
        if i < 4:
            assert [10530, y + 2, 115, 20, w - 4, 725] in qs(lower)
        else:
            assert [10530, y + 2, 115, 20, w - 4, 350] in qs(lower)
            assert [10530, y + 2, 490, 20, w - 4, 350] in qs("dryer-front" if i == 4 else lower)
        assert 4250 - EDGES[i] == sum(WIDTHS[:i])
    for key in ("hob", "hood"):
        for q in qs(key)[:2]:
            assert q[1] + q[4] / 2 == AXIS
    assert (EDGES[3] - EDGES[4] - 36) == 414
    assert (EDGES[4] - EDGES[5] - 36) == 564
    for z in (115, 490):
        assert [10530, 652, z, 20, 296, 350] in qs("prep-window")
    assert sum(WIDTHS) + 40 + 650 == 4290
    return {"from_entry_mm": WIDTHS, "edges_y_mm": EDGES, "axis_y_mm": AXIS, "aligned": True}
