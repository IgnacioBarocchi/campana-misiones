"""Proves the camp layouts: clearances, reach, closed perimeter and places for seven."""
import json
import sys
from collections import deque
from math import cos, hypot, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from camps_layouts import CROSS, LAYOUTS

FOOTPRINTS = json.loads((Path(__file__).parent / "camps_footprints.json").read_text())
BODY, STEP, REACH = 0.5, 0.1, 11.0
PERIMETER = {"sharpened-stakes", "wattle-fence", "wooden-fence", "palisade", "broken-cart", "cut-logs", "plank-stack",
             "broken-brick-wall", "adobe-wall", "loose-rocks-b", "dead-tree", "forest-tree"}


def discs(prop):
    r = prop.get("rotation", 0)
    return [(prop["x"] + x * cos(r) - y * sin(r), prop["y"] + x * sin(r) + y * cos(r), radius)
            for x, y, radius in FOOTPRINTS[prop["model"]]]


def flood(solids, start):
    n = int(2 * REACH / STEP) + 1
    free = [[True] * n for _ in range(n)]
    for x, y, radius in solids:
        near = radius + BODY
        for i in range(max(0, int((x - near + REACH) / STEP)), min(n, int((x + near + REACH) / STEP) + 2)):
            for j in range(max(0, int((y - near + REACH) / STEP)), min(n, int((y + near + REACH) / STEP) + 2)):
                if hypot(i * STEP - REACH - x, j * STEP - REACH - y) < near:
                    free[i][j] = False
    cell = lambda p: (round((p[0] + REACH) / STEP), round((p[1] + REACH) / STEP))
    seen, queue = {cell(start)}, deque([cell(start)])
    if not free[cell(start)[0]][cell(start)[1]]:
        return free, set(), cell
    while queue:
        i, j = queue.popleft()
        for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if 0 <= a < n and 0 <= b < n and free[a][b] and (a, b) not in seen:
                seen.add((a, b))
                queue.append((a, b))
    return free, seen, cell


def problems(layout):
    found = []
    cross = [p for p in layout["props"] if p["model"] == CROSS]
    if [(p["x"], p["y"]) for p in cross] != [(0, 0)]:
        found.append("the cross is not at the centre")
    solid = {p["id"]: discs(p) for p in layout["props"]}
    names = list(solid)
    wall = lambda name: name.rsplit("-", 1)[0] in PERIMETER or name.startswith("forest-tree")
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            if wall(a) and wall(b):
                continue
            over = max((r + s - hypot(x - u, y - v) for x, y, r in solid[a] for u, v, s in solid[b]), default=0)
            if over > (0.45 if wall(a) or wall(b) else 0.05):
                found.append(f"{a} and {b} overlap {over:.2f} m")
    for name in names:
        if name != "courtyard-cross-1" and any(hypot(x, y) - r < 3.1 for x, y, r in solid[name]):
            found.append(f"{name} stands in the ring of the cross")
    everything = [d for name in names for d in solid[name]]
    _, outside, cell = flood(everything, (0, 10.8))
    for post in layout["posts"]:
        if cell((post["x"], post["y"])) not in outside:
            found.append(f"nobody reaches {post['id']}")
    for gate in layout["gates"]:
        if cell((gate["x"], gate["y"])) not in outside:
            found.append("a gate is blocked")
    corks = [(g["x"] + d * cos(g["facing"]), g["y"] + d * sin(g["facing"]), 0.5) for g in layout["gates"] for d in (-1, -.5, 0, .5, 1)]
    _, inside, _ = flood(everything + corks, (layout["posts"][-1]["x"], layout["posts"][-1]["y"]))
    if cell((0, 10.8)) in inside:
        found.append("the perimeter has a hole")
    count = lambda does: sum(p["does"] == does for p in layout["posts"])
    beds = count("rests") + 2 * sum(p["model"] == "props.wedge-tent" for p in layout["props"])
    if beds < 6:
        found.append(f"only {beds} places to sleep")
    if count("prays") != 7 or count("guards") < 2:
        found.append("posts missing")
    standing = [p for p in layout["posts"] if p["does"] != "rests"]
    for i, a in enumerate(standing):
        for b in standing[i + 1:]:
            if hypot(a["x"] - b["x"], a["y"] - b["y"]) < 0.9:
                found.append(f"{a['id']} and {b['id']} share a place")
    for fire in (p for p in layout["props"] if p["model"] == "props.iron-brazier"):
        for p in layout["props"]:
            reach = min((hypot(fire["x"] - x, fire["y"] - y) - r for x, y, r in solid[p["id"]]), default=9)
            if p["model"] in ("props.wedge-tent", "props.lean-to") and reach < 1:
                found.append(f"{p['id']} is {reach:.2f} m from the fire")
            if p["model"] == "props.powder-keg" and reach < 6:
                found.append(f"{p['id']} is {reach:.2f} m from the fire")
    return found


if __name__ == "__main__":
    bad = {layout["id"]: problems(layout) for layout in LAYOUTS}
    for name, found in bad.items():
        print(name, "ok" if not found else "\n  " + "\n  ".join(found))
    sys.exit(any(bad.values()))
