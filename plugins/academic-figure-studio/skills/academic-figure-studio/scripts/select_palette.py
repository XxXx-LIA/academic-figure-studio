"""Plan Origin colors before drawing. Python 3.9+, standard library only."""
import argparse
from functools import lru_cache
import hashlib
from itertools import combinations
import json
from math import dist
import os
from pathlib import Path
from tempfile import NamedTemporaryFile

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "assets/origin-palettes.json").read_text(encoding="utf8"))
FAMILIES = (2, 3, 4, 5, 6, 7, 11, 12, 16, 9, 10, 15)
POOLS = dict.fromkeys(("series", "line", "scatter", "bar", "fill", "diagram",
                       "illustration", "trajectory3d", "scatter3d"), FAMILIES)
POOLS.update(sequential=(6, 9, 10, 15, 8), diverging=(11, 12, 3, 7),
             ordered=(16, 4, 6, 3, 7, 9, 10, 15))
FIELDS = ("sequential", "diverging", "ordered")
# Machado, Oliveira & Fernandes (2009), severity 100, linear sRGB.
# https://raw.githubusercontent.com/njsmith/colorspacious/master/colorspacious/cvd.py
MATRICES = (
    ((.152286, 1.052583, -.204868), (.114503, .786281, .099216), (-.003882, -.048116, 1.051998)),
    ((.367322, .860646, -.227968), (.280085, .672501, .047413), (-.011820, .042940, .968881)),
)


def rgb(c):
    return list(bytes.fromhex(c[1:]))


def encode(v):
    v = max(0, min(1, v))
    return 255 * (12.92*v if v <= .0031308 else 1.055*v**(1/2.4)-.055)


def hexcode(vals):
    return "#" + "".join(f"{round(x):02X}" for x in vals)


def tint(c, white):
    return hexcode(x*(1-white)+255*white for x in rgb(c))


@lru_cache(None)
def metrics(c):
    v = [x/255 for x in rgb(c)]
    lin = [x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in v]
    y = sum(x*w for x, w in zip(lin, (.2126, .7152, .0722)))
    views = [[encode(sum(a*b for a, b in zip(row, lin))) for row in matrix]
             for matrix in MATRICES]
    return 1.05/(.05+y), encode(y), *views


@lru_cache(None)
def gaps(a, b):
    x, y = metrics(a), metrics(b)
    return (abs(x[1]-y[1]), dist(x[2], y[2]), dist(x[3], y[3]), dist(rgb(a), rgb(b)))


def audit(colors):
    data = [metrics(c) for c in colors]
    pairs = [gaps(a, b) for a, b in combinations(colors, 2)]
    names = ("gray_gap", "protan_distance", "deutan_distance", "rgb_distance")
    return dict(white_min=round(min(m[0] for m in data), 3),
                gray=[round(m[1]) for m in data],
                protan=[hexcode(m[2]) for m in data], deutan=[hexcode(m[3]) for m in data],
                **{k: round(min(row[i] for row in pairs), 2) if pairs else None
                   for i, k in enumerate(names)})


@lru_cache(None)
def separation(a, b):
    g, p, d, n = gaps(a, b)
    return min(g/10, p/30, d/30, n/40)


@lru_cache(4096)
def best(pid, count, frozen=()):
    """Maximize the weakest pair, keeping existing identities fixed."""
    pool = [c for c in CATALOG[pid-1]["hex"] if metrics(c)[0] >= 3 and c not in frozen]
    if count > len(pool):
        return None
    if not count:
        return (), 1
    def score(combo):
        pairs = list(combinations(combo, 2)) + [(a, b) for a in combo for b in frozen]
        return (min((separation(*ab) for ab in pairs), default=1),
                sum(gaps(*ab)[3] for ab in pairs), sum(metrics(c)[0] for c in combo))
    choice = max(combinations(pool, count), key=score)
    return tuple(sorted(choice, key=lambda c: -metrics(c)[0])), score(choice)[0]


def number(palette):
    for rec in CATALOG:
        if str(palette).casefold() in (str(rec["id"]), rec["name"].casefold()):
            return rec["id"]
    raise ValueError("Use an exact Origin name or an ID from 1 to 16.")


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def read(path, default):
    return json.loads(Path(path).read_text(encoding="utf-8-sig")) if path and Path(path).exists() else default


def save(path, value):
    path = Path(path)
    with NamedTemporaryFile("w", dir=path.parent, delete=False, encoding="utf8") as f:
        json.dump(value, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(f.name, path)


def choose(pool, n, seed, avoid, recent):
    options = {i: best(i, n)[1] for i in pool if i not in avoid and best(i, n)}
    if not options:
        raise ValueError("Not enough contrasting inks. Split panels or reduce the series count.")
    safe = [i for i, score in options.items() if score >= 1] or list(options)
    rank = lambda i: recent.index(i) if i in recent else len(recent)
    candidates = [i for i in safe if rank(i) == max(map(rank, safe))]
    return candidates[int(digest(seed)[:16], 16) % len(candidates)]


def ramp(pid, kind, anchors, n):
    # Paper fields use a single hue or two distinct arms with a white reference.
    if kind == "diverging":
        a, b = best(pid, 2)[0] if best(pid, 2) else (anchors[0], "#464646")
        if pid == 12:
            a, b = "#08306B", "#CB181D"
        elif pid in (4, 6, 8, 16):
            a, b = "#585858", anchors[0]
        if n < 3 or n % 2 == 0:
            raise ValueError("Use an odd number of stops >= 3 to include the neutral reference.")
        h = n//2
        return [tint(a, j/h) for j in range(h)] + ["#FFFFFF"] + [tint(b, j/h) for j in reversed(range(h))]
    if n < 2:
        raise ValueError("Use at least two stops.")
    return [tint(anchors[0], .92*(1-j/(n-1))) for j in range(n)]


def select(kind="series", count=None, key=None, palette=None, avoid=(), reverse=False,
           paper=None, labels=None, history=None, group=None):
    if kind not in POOLS or (count is not None and count < 1):
        raise ValueError("Invalid kind or count.")
    field = kind in FIELDS
    if labels:
        labels = [s.strip() for s in labels]
        if field or not all(labels) or len(set(labels)) != len(labels) or count not in (None, len(labels)):
            raise ValueError("Use unique categorical labels matching count.")
        count = len(labels)
    if paper and not field and not labels:
        raise ValueError("Name the paper roles with --labels before assigning colors.")
    if (history or group) and not paper:
        raise ValueError("--history and --group require --paper.")
    if history and Path(paper).resolve() == Path(history).resolve():
        raise ValueError("Keep history separate from paper.")
    state = read(paper, None)
    log = read(history, [])
    if not isinstance(log, list) or any(type(i) is not int or not 1 <= i <= 16 for i in log):
        raise ValueError("Invalid recent palette file.")
    requested = number(palette) if palette is not None else None
    n = count or (3 if not field else None)
    if history and Path(history).suffix.lower() != ".json":
        raise ValueError("Use a dedicated JSON file for history.")
    if paper and Path(paper).exists() and state is None:
        raise ValueError("Invalid paper file.")
    if state is not None:
        if not isinstance(state, dict) or state.get("schema") != "afs-2.2":
            raise ValueError("Unknown paper file. Preserve it and choose a different path.")
        pid = number(state["id"])
        if (key and digest(key) != state["project"]) or requested not in (None, pid) or pid in avoid:
            raise ValueError("Request conflicts with the saved paper. Keep the original plan or start a new file.")
    else:
        if not key and (paper or not requested):
            raise ValueError("Provide a stable --key for a new paper or automatic selection.")
        if requested and requested in avoid:
            raise ValueError("Requested palette is excluded.")
        # Reserve at least three usable identities even when starting with a heatmap.
        required = 0 if field else n
        if paper:
            required = max(3, required)
        pid = requested or choose(FAMILIES if paper else POOLS[kind], required, key, avoid, log)
        if paper:
            state = dict(schema="afs-2.2", project=digest(key), id=pid, roles={}, groups={}, scales={})
    record = CATALOG[pid-1]
    source = record["hex"]
    warnings = []
    result = dict(id=pid, name=record["name"], kind=kind)
    if field:
        if paper:
            scale = state["scales"].get(kind)
            if scale and scale["reverse"] != reverse:
                raise ValueError("Direction differs from the saved scale.")
            anchors = (best(pid, 3) or best(pid, 2) or best(pid, 1))[0]
            colors = ramp(pid, kind, anchors, n or (9 if kind == "diverging" else 10))
            result["derived"] = "paper ink to white, neutral gray arm where needed"
            if kind == "diverging":
                warnings.append("Mark the reference and label both signs. Verify opposite arms in grayscale.")
        else:
            if n and n > len(source):
                raise ValueError("Too many stops.")
            colors = (source[:] if not n else [source[round(j*(len(source)-1)/max(1,n-1))] for j in range(n)])
        if reverse:
            colors.reverse()
        if paper:
            state["scales"][kind] = dict(reverse=reverse, endpoints=[colors[0], colors[-1]])
        gray = [metrics(c)[1] for c in colors]
        if kind != "diverging" and min(gray) != max(gray) and gray not in (sorted(gray), sorted(gray, reverse=True)):
            warnings.append("Nonmonotonic luminance. Check order or use a single-hue ramp.")
        if kind == "diverging" and "#FFFFFF" not in colors:
            warnings.append("Insert a neutral stop at the physical reference before plotting.")
    else:
        roles = state["roles"] if paper else {}
        names = labels or [str(i+1) for i in range(n)]
        if len(set(roles.values())) != len(roles) or any(c not in source or metrics(c)[0] < 3 for c in roles.values()):
            raise ValueError("Review saved role inks. No automatic remapping.")
        new = [name for name in names if name not in roles]
        if reverse and any(name in roles for name in names):
            raise ValueError("Reversal would alter a saved mapping.")
        result_set = best(pid, len(new), tuple(roles.values()))
        if not result_set:
            raise ValueError("Insufficient dark inks on this card. Keep existing roles and use facets or a shared neutral encoding.")
        picked = result_set[0]
        roles.update(zip(new, picked[::-1] if reverse else picked))
        colors = [roles[name] for name in names]
        result["roles"] = {name: roles[name] for name in names}
        softness = {"diagram": .84, "illustration": .76, "fill": .55, "bar": .48}.get(kind, 0)
        result["fill"] = [tint(c, softness) for c in colors]
        result["fill_check"] = audit(result["fill"])
        # Array preserves arbitrary names (spaces, hyphens, Unicode) across MATLAB jsondecode.
        result["series"] = [{"name": name, "index": list(roles).index(name)} for name in names]
        result["styles"] = {name: {"line": ("solid","dashed","dashdot","dotted")[j%4],
                                   "marker":"os^DvP*X"[j%8]}
                            for j,name in enumerate(roles) if name in names}
        if softness:
            warnings.append("Use the original ink for outlines and black direct labels on pale fills.")
        if len(roles) > 1 and min(separation(a,b) for a,b in combinations(roles.values(),2)) < 1:
            warnings.append("Close ink pair. Add distinct markers, dashes, direct labels or facets.")
        if group:
            groups = state["groups"]
            if group not in groups:
                pool = best(pid, min(3, sum(metrics(c)[0] >= 3 for c in source)))[0]
                groups[group] = pool[len(groups) % len(pool)]
            result["group_accent"] = groups[group]
    values = list(map(rgb, colors))
    result.update(hex=colors, rgb=values, matlab="["+"; ".join(" ".join(map(str,x)) for x in values)+"]/255",
                  check=audit(colors), warnings=warnings)
    if paper:
        if history and not Path(history).parent.is_dir():
            raise ValueError("Create the shared history directory first.")
        save(paper, state)
        if history and (not log or log[0] != pid):
            save(history, [pid] + [i for i in log if i != pid][:15])
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--kind", choices=POOLS, default="series")
    p.add_argument("--count", type=int)
    for arg in ("key", "palette", "paper", "history", "group"):
        p.add_argument("--"+arg)
    p.add_argument("--labels", nargs="+")
    p.add_argument("--avoid", type=int, nargs="+", default=[])
    p.add_argument("--reverse", action="store_true")
    try:
        print(json.dumps(select(**vars(p.parse_args())), ensure_ascii=False, indent=2))
    except (ValueError, OSError, KeyError, TypeError) as e:
        p.error(str(e))
