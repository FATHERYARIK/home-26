"""Export the model's detailed profiles for offline kitchen views."""

from furnish import items, special, HERE, json
from layout import add
from wetzone import board

out = {k: v["parts"] for k, v in items.items() if v["room"] == "26-33"}
out["board-flat"] = board(add)
for kk, parts in out.items():
    for p in parts:
        if p["form"] not in ("loft", "box", "rounded", "round", "dial", "light"):
            p["body"] = special(p)
(HERE / "counter_profiles.json").write_text(json.dumps(out, ensure_ascii=False))
