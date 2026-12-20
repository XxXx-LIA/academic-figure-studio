"""Select exact colors from the user's Origin lists. Standard library only."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "assets" / "origin-palettes.json").read_text(encoding="utf8"))
# One-based positions, ordered to separate adjacent series on white.
POOLS = {
    "series": {2:[8,2,6,10,3,4], 3:[10,1,8,3,6], 5:[10,1,7,3,9,6],
               11:[1,7,3,8,6], 16:[10,1,7,3,8], 6:[1,6,4,8],
               7:[10,1,7,3], 4:[1,10,6,8], 12:[2,15,5,12,1,14]},
    "diagram": {3:[10,1,8,3,6], 2:[8,2,6,10,3,4], 6:[1,6,4,8],
                16:[10,1,7,3,8], 11:[1,7,3,8,6], 7:[10,1,7,3], 4:[1,10,6,8]},
    "sequential": dict.fromkeys([6,9,10,15,8]),
    "diverging": dict.fromkeys([11,12,3,7]),
    "ordered": dict.fromkeys([16,4,6,3,7,9,10,15])
}

def select(kind, count, key, palette, avoid, reverse):
    pool = POOLS[kind]
    if palette:
        matches = [p for p in CATALOG if palette.casefold() in (str(p["id"]), p["name"].casefold())]
        if not matches:
            raise ValueError("Unknown palette. Use its exact name or number 1–16.")
        record = matches[0]
    else:
        if not key:
            raise ValueError("Provide --key for a stable project or figure-family mapping.")
        eligible = [i for i, slots in pool.items() if i not in avoid and
                    (not count or count <= len(slots or CATALOG[i-1]["hex"]))]
        if not eligible:
            raise ValueError("No suitable list. Use line styles, markers, or additional panels.")
        seed = hashlib.sha256((kind + "|" + key).encode()).digest()
        record = CATALOG[eligible[int.from_bytes(seed[:8], "big") % len(eligible)] - 1]
    colors = record["hex"]
    slots = pool.get(record["id"]) if kind in ("series", "diagram") else None
    if count and not 1 <= count <= len(colors):
        raise ValueError("Count outside palette range. Do not cycle colors.")
    if count and slots and count <= len(slots):
        colors = [colors[j-1] for j in slots[:count]]
    elif count == 1:
        colors = [colors[0]]
    elif count:
        colors = [colors[round(j*(len(colors)-1)/(count-1))] for j in range(count)]
    if reverse:
        colors = colors[::-1]
    rgb = [list(bytes.fromhex(c[1:])) for c in colors]
    return {"id":record["id"], "name":record["name"], "hex":colors, "rgb":rgb,
            "matlab":"["+"; ".join(" ".join(map(str,c)) for c in rgb)+"]/255"}

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kind", choices=POOLS, default="series")
    p.add_argument("--count", type=int)
    p.add_argument("--key")
    p.add_argument("--palette")
    p.add_argument("--avoid", type=int, nargs="+", default=[])
    p.add_argument("--reverse", action="store_true")
    args = p.parse_args()
    try:
        print(json.dumps(select(**vars(args)),ensure_ascii=False))
    except ValueError as e:
        p.error(str(e))
