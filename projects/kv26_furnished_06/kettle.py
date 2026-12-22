"""Bosch DesignLine kettle study, 216 x 150 x 275 mm incl. base."""


def fit(new, add, room):
    # Spout towards the open counter, in front of the wall unit.
    s = new("kettle", "Электрочайник Bosch TWK3P420 • 1,7 л", room)
    for diameter, z, h, mat in [
        (150, 900, 15, "graphite"),
        (141, 915, 7, "dark"),
        (146, 922, 12, "graphite"),
        (146, 934, 204, "metal"),
        (146, 1138, 7, "graphite"),
        (136, 1145, 15, "dark"),
        (113, 1160, 11, "graphite"),
        (37, 1171, 4, "metal"),
    ]:
        add(s, 10680 - diameter / 2, 904 - diameter / 2, z, diameter, diameter, h, mat, "round")
    add(s, 10659, 967, 1065, 42, 32, 79, "metal", "pour")
    add(s, 10662, 989, 1138, 36, 10, 3, "dark", "rounded")
    add(s, 10664, 783, 947, 32, 64, 198, "graphite", "grip")
    add(s, 10668, 792, 1145, 24, 29, 6, "metal", "rounded")
    add(s, 10670, 796, 927, 20, 45, 9, "dark", "rounded")
    add(s, 10671, 796, 936, 18, 6, 2, "blue", "rounded")
    add(s, 10606, 895, 957, 2, 18, 152, "iron", "rounded")
    for z in range(968, 1108, 22):
        add(s, 10605, 899, z, 1, 10, 2, "white")
