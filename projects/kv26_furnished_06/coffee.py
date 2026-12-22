"""Kitchen counter appliances and coffee machine. Front of kitchen faces -X."""


def fit(new, add, room):
    # 200 x 460 x 334 envelope based on the Purista manual. Styling is schematic.
    m = new("coffee", "Кофемашина • эскиз 200 × 460 × 334", room)
    add(m, 10687, 750, 900, 323, 200, 324, "graphite", "rounded")
    add(m, 10550, 750, 900, 172, 200, 26, "dark", "rounded")
    add(m, 10557, 757, 926, 146, 186, 4, "metal", "rounded")
    for i in range(9):
        add(m, 10572 + 12 * i, 772, 930, 4, 156, 1, "iron", "rounded")
    add(m, 10568, 750, 1108, 154, 200, 112, "graphite", "rounded")
    add(m, 10565, 758, 1123, 5, 184, 84, "glass-black")
    add(m, 10554, 828, 1141, 11, 44, 44, "metal", "dial")
    add(m, 10552, 832, 1145, 2, 36, 36, "dark", "dial")
    for y in (780, 803, 884, 907):
        add(m, 10563, y, 1157, 2, 10, 10, "cream", "dial")
    add(m, 10589, 814, 1060, 90, 72, 48, "metal", "rounded")
    for y in (833, 855):
        add(m, 10609, y, 1040, 12, 12, 20, "iron", "round")
    add(m, 10714, 758, 1224, 268, 184, 10, "dark", "rounded")
    add(m, 10735, 769, 1234 - 2, 223, 93, 2, "glass-black", "rounded")
    add(m, 10617, 812, 931, 78, 78, 75, "white", "round")
    add(m, 10621, 816, 1006, 70, 70, 1, "oak", "round")
    add(m, 10648, 883, 946, 14, 28, 44, "white", "rounded")
    add(m, 10647, 888, 953, 16, 16, 30, "dark", "rounded")
