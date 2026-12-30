"""Draws the plan of each camp in svgs/campamentos/ and writes data/camps-layouts.json."""
import json
import sys
from html import escape
from math import cos, degrees, sin
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from camps_check import discs, problems
from camps_layouts import LAYOUTS, NEW

ROOT = Path(__file__).parent.parent
K, CX, CY = 72, 860, 880
NAMES = {
    "wedge-tent": "Carpa a dos aguas (2 duermen)", "lean-to": "Refugio de una falda", "bedroll": "Jergón de paja y lino",
    "courtyard-cross": "Gran cruz del fuerte, 4,9 m", "iron-brazier": "Brasero encendido", "chained-firewood": "Leña",
    "quay-woodpile": "Pila de leña", "overturned-bench": "Banco", "table-bench": "Mesa con banco", "crate": "Cajón",
    "crate-open": "Cajón de armas abierto", "cask": "Tonel de agua", "burlap-sacks": "Bolsas de grano", "standing-torch": "Antorcha de pie",
    "hanging-lantern-post": "Poste con farol", "sharpened-stakes": "Estacas afiladas", "wattle-fence": "Cerco de zarzo",
    "wooden-fence": "Cerco de madera", "palisade": "Empalizada, 4,1 m", "broken-cart": "Carro volcado", "cut-logs": "Troncos cortados",
    "plank-stack": "Pila de tablas", "broken-brick-wall": "Muro de ladrillo roto", "adobe-wall": "Tapia de adobe", "loose-rocks-b": "Peñas",
    "signpost": "Señal del camino", "broken-cartwheel": "Rueda rota", "carpenter-tools": "Banco de carpintero", "tombstones": "Lápidas",
    "forest-tree": "Árbol", "forest-tree-b": "Árbol", "forest-tree-c": "Árbol", "forest-tree-d": "Árbol", "dead-tree": "Árbol seco",
    "fallen-branches": "Ramas caídas", "stretcher": "Camilla", "quay-bucket": "Balde", "quay-folded-linen": "Vendas de lino",
    "salt-tub": "Tina de sal", "bombard": "Bombarda", "cannon": "Cañón, lo dispara un soldado", "cannonball": "Bala de cañón", "powder-keg": "Barril de pólvora",
}
WOOD, STONE, CLOTH, IRON = "#7a5c38", "#8f8068", "#b9ab8c", "#59606a"
BOX = {
    "sharpened-stakes": (2.1, .9, WOOD), "wattle-fence": (3.0, .45, "#6d5a3a"), "wooden-fence": (2.05, .3, WOOD), "palisade": (2.0, .46, "#5d432a"),
    "cut-logs": (2.5, 1.0, WOOD), "plank-stack": (2.45, 1.2, "#8a6a42"), "broken-brick-wall": (3.8, 1.0, "#8d5a45"), "adobe-wall": (2.05, .7, "#9a7d56"),
    "crate": (.97, .74, "#8a6a42"), "crate-open": (1.29, .74, "#8a6a42"), "table-bench": (1.9, 1.2, "#8a6a42"), "overturned-bench": (2.1, .5, "#8a6a42"),
    "chained-firewood": (1.25, 1.0, WOOD), "quay-woodpile": (.92, 1.9, WOOD), "stretcher": (2.4, .8, CLOTH), "carpenter-tools": (1.8, .9, "#8a6a42"),
    "signpost": (1.0, .25, WOOD), "tombstones": (1.5, .7, STONE), "quay-folded-linen": (.45, .45, "#d9cdb6"), "burlap-sacks": (1.3, 1.0, "#a08a5e"),
}
ROUND = {
    "cask": (.37, WOOD), "salt-tub": (.46, WOOD), "powder-keg": (.24, "#b34237"), "quay-bucket": (.14, WOOD), "loose-rocks-b": (.85, STONE),
    "broken-cartwheel": (.8, WOOD), "cannonball": (.28, IRON), "standing-torch": (.2, WOOD), "hanging-lantern-post": (.22, WOOD),
}
DEFS = """<defs>
<pattern id="mud" width="34" height="34" patternUnits="userSpaceOnUse" patternTransform="rotate(24)"><rect width="34" height="34" fill="#352d25"/><path d="M3 9q5-4 10 0M19 25q5-4 10 0" fill="none" stroke="#4b4035" stroke-width="1.4"/></pattern>
<pattern id="ridge" width="12" height="12" patternUnits="userSpaceOnUse"><path d="M0 6H12" stroke="#8f8264" stroke-width="1"/></pattern>
<pattern id="straw" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><rect width="9" height="9" fill="#a38c52"/><path d="M0 4H9" stroke="#6f5e34"/></pattern>
<radialGradient id="glow"><stop offset="0" stop-color="#ffd089" stop-opacity=".75"/><stop offset=".45" stop-color="#e09a3c" stop-opacity=".25"/><stop offset="1" stop-color="#e09a3c" stop-opacity="0"/></radialGradient>
<radialGradient id="holy"><stop offset="0" stop-color="#e9f1f8" stop-opacity=".62"/><stop offset=".5" stop-color="#cfe0ee" stop-opacity=".2"/><stop offset="1" stop-color="#cfe0ee" stop-opacity="0"/></radialGradient>
<marker id="tip" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="#7fb3d5"/></marker>
</defs>"""


def text(x, y, words, size=18, fill="#e6dcc8", anchor="start", more=""):
    return f'<text x="{x:.0f}" y="{y:.0f}" fill="{fill}" font-size="{size}" text-anchor="{anchor}" {more}>{escape(str(words))}</text>'


def rect(w, h, fill, more='stroke="#17120d" stroke-width="2"'):
    return f'<rect x="{-w * K / 2:.1f}" y="{-h * K / 2:.1f}" width="{w * K:.1f}" height="{h * K:.1f}" fill="{fill}" {more}/>'


def circle(r, fill, more='stroke="#17120d" stroke-width="2"', x=0, y=0):
    return f'<circle cx="{x * K:.1f}" cy="{y * K:.1f}" r="{r * K:.1f}" fill="{fill}" {more}/>'


def line(x1, y1, x2, y2, stroke, width=2, more=""):
    return f'<path d="M{x1 * K:.1f} {y1 * K:.1f}L{x2 * K:.1f} {y2 * K:.1f}" stroke="{stroke}" stroke-width="{width}" fill="none" {more}/>'


def glyph(kind):
    if kind == "wedge-tent":
        ropes = "".join(line(x, y, x * 1.45, y * 1.12, "#c9b99a", 1.5) for x in (-1.05, 1.05) for y in (-1.2, 0, 1.2))
        return (ropes + rect(2.1, 2.7, CLOTH, 'stroke="#7fc79a" stroke-width="4"') + rect(2.1, 2.7, "url(#ridge)", "")
                + line(0, -1.35, 0, 1.35, "#4a3a28", 5) + f'<path d="M{-.42 * K} {1.35 * K}L0 {.75 * K}L{.42 * K} {1.35 * K}z" fill="#1c1712"/>')
    if kind == "lean-to":
        roof = f'<rect x="{-1.75 * K}" y="{-1.25 * K}" width="{3.5 * K}" height="{2.4 * K}" fill="{CLOTH}" fill-opacity=".34" stroke="#7fc79a" stroke-width="4"/>'
        return (line(-1.65, -1.2, -1.95, -1.6, "#c9b99a", 1.5) + line(1.65, -1.2, 1.95, -1.6, "#c9b99a", 1.5) + roof
                + line(-1.75, -1.1, 1.75, -1.1, "#4a3a28", 9) + circle(.1, "#4a3a28", "", -1.65, 1.1) + circle(.1, "#4a3a28", "", 1.65, 1.1))
    if kind == "bedroll":
        return rect(.75, 1.9, "url(#straw)", 'stroke="#7fc79a" stroke-width="3" rx="7"') + f'<rect x="{-.3 * K}" y="{-.88 * K}" width="{.6 * K}" height="{.32 * K}" fill="#d9cdb6" rx="5"/>'
    if kind == "iron-brazier":
        return circle(3, "url(#glow)", "") + circle(.42, IRON) + circle(.26, "#ffb347", "")
    if kind == "courtyard-cross":
        return (circle(1.25, STONE, 'stroke="#f2ead8" stroke-width="3"') + circle(.85, "#a5967c")
                + rect(.34, .34, "#f2ead8") + rect(2.0, .26, "#f2ead8") + circle(.09, "#ffb347", "", -.6, .8) + circle(.09, "#ffb347", "", .7, .75))
    if kind == "broken-cart":
        return (rect(2.6, 1.4, "#6b5234") + line(-1.3, -.25, 1.3, -.25, "#3a2a18") + line(-1.3, .25, 1.3, .25, "#3a2a18")
                + line(1.3, 0, 1.9, .3, "#6b5234", 9) + circle(.55, "none", 'stroke="#3a2a18" stroke-width="7"', -.5, .75))
    if kind == "bombard":
        return rect(1.1, 1.9, WOOD) + f'<rect x="{-.27 * K}" y="{-1.0 * K}" width="{.54 * K}" height="{2.1 * K}" fill="{IRON}" stroke="#17120d" stroke-width="2" rx="9"/>'
    if kind == "cannon":
        return f'<rect x="{-1.6 * K}" y="{-.4 * K}" width="{1.6 * K}" height="{.8 * K}" fill="{WOOD}" stroke="#17120d" stroke-width="2"/>' + f'<rect x="{-1.2 * K}" y="{-.2 * K}" width="{2.4 * K}" height="{.4 * K}" fill="{IRON}" stroke="#17120d" stroke-width="2" rx="9"/>'
    if kind.startswith("forest-tree"):
        return circle(1.9, "#2f4a35", 'fill-opacity=".55" stroke="#4c7355" stroke-dasharray="9 6"') + circle(.33, WOOD)
    if kind == "dead-tree":
        return "".join(line(0, 0, 1.5 * cos(a), 1.5 * sin(a), "#6a5a48", 7) for a in (.3, 1.7, 2.9, 4.2, 5.3)) + circle(.45, "#6a5a48")
    if kind == "fallen-branches":
        return line(-1.1, .2, 1.1, -.2, "#6a5a48", 6) + line(-.4, -.6, .5, .6, "#6a5a48", 4)
    if kind in ROUND:
        radius, fill = ROUND[kind]
        halo = circle(2.0, "url(#glow)", "") if kind in ("standing-torch", "hanging-lantern-post") else ""
        return halo + circle(radius, fill) + (circle(.09, "#ffb347", "") if halo else "")
    width, depth, fill = BOX[kind]
    body = rect(width, depth, fill)
    if kind == "sharpened-stakes":
        body = line(-1.05, 0, 1.05, 0, "#5d432a", 9) + "".join(line(x / 10, -.35, x / 10, .55, WOOD, 7) for x in range(-9, 10, 3))
    if kind in ("cut-logs", "plank-stack", "chained-firewood", "quay-woodpile"):
        body += "".join(line(-width / 2, depth * f, width / 2, depth * f, "#3a2a18") for f in (-.25, 0, .25))
    return body


ORDER = ["bedroll", "fallen-branches"]
DOES = {"prays": ("#e0b050", "Rezo: 7 lugares, uno por integrante"), "guards": ("#7fb3d5", "Guardia"), "rests": ("#b58bd0", "Descanso o herido")}


def person(post):
    color = DOES[post["does"]][0]
    turn = degrees(post["facing"])
    return (f'<g transform="translate({post["x"] * K:.1f} {post["y"] * K:.1f}) rotate({turn:.1f})">' + circle(.25, color, 'fill-opacity=".9" stroke="#14110e" stroke-width="2"')
            + f'<path d="M-7 {.27 * K:.0f}L0 {.42 * K:.0f}L7 {.27 * K:.0f}z" fill="{color}"/></g>')


def number(value):
    return f"{value:.1f}".replace(".", ",")


def draw(layout):
    kinds = {}
    for prop in layout["props"]:
        kinds.setdefault(prop["model"].removeprefix("props."), []).append(prop)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="2400" height="1800" viewBox="0 0 2400 1800" font-family="DejaVu Sans, sans-serif">', DEFS,
           '<rect width="2400" height="1800" fill="#14110e"/>',
           text(60, 72, f'CAMPAMENTO {layout["number"]:02d} — {layout["name"].upper()}', 40, "#f2ead8", more='font-family="DejaVu Serif, serif" letter-spacing="1"'),
           text(60, 112, layout["idea"], 23, "#c9b99a", more='font-family="DejaVu Serif, serif"'),
           text(2340, 70, f'Exterior · {layout["metres"]}', 20, "#c9b99a", "end"), text(2340, 100, f'{layout["terrain"]} · siempre de noche', 18, "#9a8c76", "end")]
    ground = " ".join(f"{x * K:.0f},{y * K:.0f}" for x, y in layout["ground"])
    out.append(f'<clipPath id="field"><rect x="60" y="150" width="1600" height="1470"/></clipPath><rect x="60" y="150" width="1600" height="1470" fill="#1d1914"/>')
    out.append(f'<g clip-path="url(#field)"><g transform="translate({CX} {CY})">')
    out.append(f'<polygon points="{ground}" fill="url(#mud)" stroke="#4b4035" stroke-width="3" stroke-linejoin="round"/>')
    out.append("".join(line(m, -12, m, 12, "#ffffff", 1, 'opacity=".05"') + line(-12, m, 12, m, "#ffffff", 1, 'opacity=".05"') for m in range(-12, 13)))
    out.append(circle(3.6, "url(#holy)", "") + circle(3.1, "none", 'stroke="#e0b050" stroke-width="2.5" stroke-dasharray="12 9" opacity=".8"'))
    for gate in layout["gates"]:
        c, s = cos(gate["facing"]), sin(gate["facing"])
        ox, oy = -s, c
        gx, gy = gate["x"], gate["y"]
        inward = -1 if ox * gx + oy * gy > 0 else 1
        out.append(line(gx - ox * 1.9 * inward, gy - oy * 1.9 * inward, gx + ox * 1.7 * inward, gy + oy * 1.7 * inward, "#7fb3d5", 5, 'marker-end="url(#tip)" stroke-dasharray="14 8"'))
    props = sorted(layout["props"], key=lambda p: p["model"].removeprefix("props.") not in ORDER)
    props.sort(key=lambda p: p["model"] == "props.lean-to" or "forest-tree" in p["model"])
    for prop in props:
        kind = prop["model"].removeprefix("props.")
        out.append(f'<g transform="translate({prop["x"] * K:.1f} {prop["y"] * K:.1f}) rotate({degrees(prop.get("rotation", 0)):.1f})">{glyph(kind)}</g>')
    out += [person(post) for post in layout["posts"]]
    keys = {kind: i + 1 for i, kind in enumerate(kinds)}
    for kind, rows in kinds.items():
        for prop in [rows[0]] if len(rows) > 4 else rows:
            x, y = prop["x"] * K, prop["y"] * K
            if kind == "bedroll":
                continue
            out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="15" fill="#14110e" fill-opacity=".86" stroke="#f2ead8" stroke-width="1.5"/>' + text(x, y + 6, keys[kind], 16, "#f2ead8", "middle"))
    for gate in layout["gates"]:
        side = 1 if gate["y"] >= 0 else -1
        dx = 0 if abs(gate["x"]) < 4 else (-92 if gate["x"] > 0 else 92)
        out.append(text(gate["x"] * K + dx, gate["y"] * K + (62 * side if not dx else -58), f'paso {number(gate["width"])} m', 18, "#7fb3d5", "middle", 'font-weight="bold" stroke="#14110e" stroke-width="5" paint-order="stroke"'))
    out.append("</g></g>")
    out.append(f'<g transform="translate(130 1560)"><path d="M0 0H{5 * K}M0 -9V9M{K} -6V6M{2 * K} -6V6M{3 * K} -6V6M{4 * K} -6V6M{5 * K} -9V9" stroke="#f2ead8" stroke-width="3" fill="none"/>'
               + text(0, 32, "0", 17, "#f2ead8", "middle") + text(5 * K, 32, "5 m", 17, "#f2ead8", "middle") + text(2.5 * K, -18, "escala · 1 m = 72 px", 16, "#c9b99a", "middle") + "</g>")
    out.append('<path d="M1590 250V190M1578 208L1590 186L1602 208" stroke="#f2ead8" stroke-width="3" fill="none"/>' + text(1590, 276, "N", 20, "#f2ead8", "middle", 'font-weight="bold"'))
    y = 190
    title = lambda words: text(1710, y, words, 24, "#e0b050", more='font-weight="bold" letter-spacing="1"')
    out.append(title("PROPS"))
    for kind, rows in kinds.items():
        y += 34
        new = f"props.{kind}" in NEW
        out.append(f'<circle cx="1724" cy="{y - 6}" r="14" fill="none" stroke="{"#7fc79a" if new else "#f2ead8"}" stroke-width="{3 if new else 1.5}"/>' + text(1724, y, keys[kind], 15, "#f2ead8", "middle")
                   + text(1750, y, f"{NAMES[kind]} × {len(rows)}", 18, "#a9e0bd" if new else "#e6dcc8") + text(2340, y, f"props.{kind}", 14, "#9a8c76", "end", 'font-family="DejaVu Sans Mono, monospace"'))
    y += 56
    out.append(title("PERSONAS"))
    for does, (color, words) in DOES.items():
        y += 34
        out.append(f'<circle cx="1724" cy="{y - 6}" r="12" fill="{color}"/>' + text(1750, y, words, 18))
    beds, tents = len(kinds.get("bedroll", [])), len(kinds.get("wedge-tent", []))
    notes = [f"Duermen {beds + 2 * tents}: {beds} en jergón" + (f" y {2 * tents} en carpa" if tents else ""),
             "Anillo libre de la cruz: 1,85 m entre el pie y el círculo punteado",
             "Todo puesto se alcanza con 1 m libre entre sólidos",
             "Ninguna lona a menos de 1 m del brasero", "El perímetro cierra: solo se entra por los pasos"]
    y += 56
    out.append(title("COMPROBADO"))
    for note in notes:
        y += 32
        out.append(text(1712, y, "· " + note, 17))
    y = 1690
    out.append(text(84, y, "Blanco: existe en manifest.json.  Verde: hay que modelarlo.  Azul: entrada.  Círculo dorado: espacio que nadie ocupa.", 18, "#c9b99a"))
    out.append(text(84, y + 34, "Medidas de props tomadas de los .glb del juego. La luz blanca sobre la cruz es la única del cielo; el resto es fuego. Ningún objeto de explotación animal.", 17, "#9a8c76"))
    out.append("</svg>")
    return "\n".join(out)


if __name__ == "__main__":
    broken = {layout["id"]: problems(layout) for layout in LAYOUTS}
    if any(broken.values()):
        sys.exit(json.dumps(broken, indent=1))
    folder = ROOT / "svgs" / "campamentos"
    folder.mkdir(parents=True, exist_ok=True)
    for layout in LAYOUTS:
        drawing = draw(layout)
        (folder / f'{layout["number"]:02d}-{layout["id"]}.svg').write_text(drawing)
        layout["sizeKb"] = round(len(drawing.encode()) / 1024, 1)
    rows = ",\n".join(json.dumps(layout, ensure_ascii=False) for layout in LAYOUTS)
    (ROOT / "data" / "camps-layouts.json").write_text(f"[\n{rows}\n]\n")
