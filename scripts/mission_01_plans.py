"""Planos de la mision 01 sacados de los datos del juego: el salon de alistamiento y el camino al salir del fuerte.

    python3 scripts/mission_01_plans.py <carpeta de demons-must-die>
"""
import json
import math
import sys
from pathlib import Path

GAME = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent.parent / "svgs/mision-01"
SCENARIOS = GAME / "src/content/scenarios"
PRINTS = json.loads((GAME / "tools/scenarios/footprints.json").read_text())
INK, PAPER, RED = "#1d1a16", "#f4efe4", "#b8321e"
FONT = 'font-family="Liberation Sans, DejaVu Sans, Arial, sans-serif"'


class Sheet:
    def __init__(self, x0, y0, x1, y1, scale, left=60, top=170):
        self.x0, self.y0, self.s, self.left, self.top = x0, y0, scale, left, top
        self.w, self.h = (x1 - x0) * scale, (y1 - y0) * scale
        self.out = []

    def at(self, x, y):
        return self.left + (x - self.x0) * self.s, self.top + (y - self.y0) * self.s

    def add(self, text):
        self.out.append(text)

    def words(self, x, y, text, size=19, bold=False, fill=INK, anchor="start"):
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}"{" font-weight=\"bold\"" if bold else ""}>{text}</text>')

    def label(self, x, y, text, size=16, fill=INK, bold=False, halo="#e9e1d2", anchor="middle"):
        a, b = self.at(x, y)
        self.add(f'<text x="{a:.1f}" y="{b:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" stroke="{halo}" stroke-width="4" paint-order="stroke"{" font-weight=\"bold\"" if bold else ""}>{text}</text>')

    def disc(self, x, y, r, fill, stroke=INK, w=1.2, extra=""):
        a, b = self.at(x, y)
        self.add(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{r*self.s:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {extra}/>')

    def box(self, x, y, width, depth, rotation, fill, stroke=INK, w=1.2, extra=""):
        a, b = self.at(x, y)
        width, depth = width * self.s, depth * self.s
        self.add(f'<rect x="{-width/2:.1f}" y="{-depth/2:.1f}" width="{width:.1f}" height="{depth:.1f}" transform="translate({a:.1f},{b:.1f}) rotate({math.degrees(rotation):.1f})" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {extra}/>')

    def path(self, points, stroke, w, extra=""):
        d = "M" + " L".join("%.1f %.1f" % self.at(*p) for p in points)
        self.add(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}/>')

    def number(self, x, y, n, colour=INK):
        a, b = self.at(x, y)
        self.add(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="14" fill="{PAPER}" stroke="{colour}" stroke-width="2.5"/><text x="{a:.1f}" y="{b+6:.1f}" font-size="16" font-weight="bold" text-anchor="middle" fill="{colour}">{n}</text>')

    def legend(self, x, title, rows):
        y = self.top + 34
        self.words(x, y, title, 26, True)
        y += 40
        for n, colour, lines in rows:
            self.add(f'<circle cx="{x+15}" cy="{y-6}" r="15" fill="{PAPER}" stroke="{colour}" stroke-width="2.5"/>')
            self.words(x + 15, y, n, 16, True, colour, "middle")
            for k, line in enumerate(lines):
                self.words(x + 44, y + k * 23, line, 18)
            y += 23 * len(lines) + 14
        return y

    def save(self, name, width, title, subtitle, note, metres):
        height = self.top + self.h + 60
        bx, by = self.left + 24, self.top + self.h - 24
        self.add(f'<path d="M{bx} {by}h{metres*self.s}M{bx} {by-7}v14M{bx+metres*self.s} {by-7}v14" stroke="{INK}" stroke-width="3"/>')
        self.words(bx + metres * self.s / 2, by - 11, f"{metres} m", 17, True, anchor="middle")
        head = f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height:.0f}" viewBox="0 0 {width} {height:.0f}" {FONT}>\n<title>{title}</title>\n{DEFS}<clipPath id="frame"><rect x="{self.left}" y="{self.top}" width="{self.w}" height="{self.h}"/></clipPath></defs>\n<rect width="{width}" height="{height:.0f}" fill="{PAPER}"/>'
        top = [f'<text x="60" y="72" font-size="38" font-weight="bold" fill="{INK}">{title}</text>', f'<text x="60" y="108" font-size="22" fill="#4a4036">{subtitle}</text>', f'<text x="60" y="140" font-size="18" fill="#6a5e50">{note}</text>']
        frame = f'<rect x="{self.left}" y="{self.top}" width="{self.w}" height="{self.h}" fill="none" stroke="#3a342c" stroke-width="2"/>'
        (OUT / name).write_text("\n".join([head, *top, *self.out, frame, "</svg>"]) + "\n")


DEFS = '''<defs>
<pattern id="stone" width="28" height="20" patternUnits="userSpaceOnUse"><rect width="28" height="20" fill="#77736c"/><path d="M0 0H28M0 10H28M9 0V10M22 10V20" stroke="#55514b" stroke-width="1.3"/></pattern>
<pattern id="slab" width="54" height="54" patternUnits="userSpaceOnUse"><rect width="54" height="54" fill="#cfc6b5"/><path d="M0 0H54M0 27H54M20 0V27M40 27V54" stroke="#b9ae9a" stroke-width="1.4"/></pattern>
<pattern id="ground" width="40" height="40" patternUnits="userSpaceOnUse"><rect width="40" height="40" fill="#d9d0bf"/><circle cx="9" cy="12" r="1.2" fill="#c9bfac"/><circle cx="28" cy="30" r="1.2" fill="#c9bfac"/></pattern>
<pattern id="wood" width="12" height="40" patternUnits="userSpaceOnUse"><rect width="12" height="40" fill="#8a6640"/><path d="M0 0V40" stroke="#5a4128" stroke-width="2"/></pattern>
<radialGradient id="fire"><stop offset="0" stop-color="#ffb347" stop-opacity="0.7"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>
<marker id="go" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="#b8321e"/></marker>
'''


def colour_of(model):
    if any(word in model for word in ("wall-torch", "candle", "brazier", "lantern")):
        return "#e08a2e"
    if any(word in model for word in ("armor", "helmet", "weapon", "gear", "pike", "shield", "strap")):
        return "#7d8790"
    if any(word in model for word in ("linen", "gambeson", "sack", "stretcher", "straw", "satchel")):
        return "#d8ccae"
    if any(word in model for word in ("rubble", "jug", "jar")):
        return "#9b9286"
    return "#8a6640"


def draw_prop(sheet, prop):
    model = prop["model"]
    if "cobweb" in model or model.endswith("hall-door-open"):
        return
    print_ = PRINTS.get(model)
    turn = prop.get("rotation", 0)
    scale = prop.get("scale", 1)
    discs = print_["discs"] if isinstance(print_, dict) and "discs" in print_ else [[0, 0, 0.16]]
    x0 = min(a - r for a, _, r in discs) * scale
    x1 = max(a + r for a, _, r in discs) * scale
    y0 = min(b - r for _, b, r in discs) * scale
    y1 = max(b + r for _, b, r in discs) * scale
    a, b = (x0 + x1) / 2, (y0 + y1) / 2
    x = prop["x"] + a * math.cos(turn) - b * math.sin(turn)
    y = prop["y"] + a * math.sin(turn) + b * math.cos(turn)
    if len(discs) == 1:
        sheet.disc(x, y, (x1 - x0) / 2 * 0.85, colour_of(model))
    else:
        sheet.box(x, y, (x1 - x0) * 0.92, (y1 - y0) * 0.85, turn, colour_of(model))


def hall():
    scenario = json.loads((SCENARIOS / "enlistment-hall/scenario.json").read_text())
    stage = json.loads((SCENARIOS / "enlistment-hall/stage.json").read_text())
    sheet = Sheet(-14, -12.5, 18, 12.5, 40)
    sheet.add('<g clip-path="url(#frame)">')
    sheet.box(2, 0, 34, 26, 0, "#8f897e", "none")
    sheet.box(14.6, 0, 8, 26, 0, "#22303a", "none")
    for y in range(-12, 13, 2):
        sheet.path([(11 + (y % 3), y), (17, y)], "#3f5564", 1.5, 'stroke-dasharray="22 30"')
    sheet.box(0, 0, 20.6, 20.6, 0, "url(#slab)", "none")
    for x, y, r in [(p["x"], p["y"], 3.4) for p in stage["props"] if p["model"] in ("props.wall-torch", "props.dungeon-brazier", "props.quay-lantern")]:
        a, b = sheet.at(x, y)
        sheet.add(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{r*sheet.s}" fill="url(#fire)"/>')
    sheet.box(-0.2, -10.6, 21.8, 1.1, 0, "url(#stone)")
    sheet.box(-10.6, -6, 1.1, 9.6, 0, "url(#stone)")
    sheet.box(-10.6, 4.2, 1.1, 6, 0, "url(#stone)")
    sheet.box(0.8, 10.4, 18.6, 0.7, 0, "url(#stone)")
    sheet.box(10.4, -6, 0.8, 8.2, 0, "url(#stone)")
    sheet.box(10.4, 6.2, 0.8, 8.6, 0, "url(#stone)")
    for x, y, r in ((-9.8, 9.6, 0.9), (-8.8, 9.9, 0.7), (-10.1, 8.3, 0.7), (-7.8, 10.2, 0.55), (-9.0, 8.8, 0.5), (-6.9, 10.3, 0.4)):
        sheet.disc(x, y, r, "#8d877c")
    sheet.box(13.15, 0, 8.4, 3.9, 0, "url(#wood)")
    sheet.box(-11.6, 0, 1.2, 2.2, 0, "#17120e")
    a, b = sheet.at(-10.4, -7.8)
    sheet.add(f'<path d="M{a} {b}h{20.8*sheet.s}" stroke="#5a4128" stroke-width="9" opacity="0.55" stroke-dasharray="26 8"/>')
    for prop in stage["props"]:
        if prop["model"] not in ("props.quay-dock", "props.quay-arch"):
            draw_prop(sheet, prop)
    sheet.box(0.5, -8.3, 2.6, 1.0, -0.2, "#6b4a2c", INK, 2)
    way = [(13.1, 0.1), (10, 0), (6, -2.5), (2.8, -7.2)]
    sheet.path(way, RED, 5, 'marker-end="url(#go)" stroke-dasharray="14 9"')
    sheet.path([(2.2, -6.9), (-2, -2.5), (-6, 0), (-10.9, 0)], RED, 5, 'marker-end="url(#go)" stroke-dasharray="14 9"')
    who = {"player": ("1", RED), "scribe": ("2", INK), "witness": ("3", INK), "drunk": ("4", INK), "wounded": ("5", INK), "guard-north": ("6", INK), "guard-south": ("6", INK)}
    for spawn in scenario["spawns"]:
        n, colour = who[spawn["id"]]
        sheet.number(spawn["x"], spawn["y"], n, colour)
    for x, y, n in ((-10.9, -2.0, 7), (6.9, -1.6, 8), (-5.2, -8.3, 9), (4.2, -6.3, 10), (-9.4, -2.4, 11), (15.6, -3.7, 12), (-9.2, 7.6, 13)):
        sheet.number(x, y, str(n), "#2f5f9e")
    sheet.label(12.6, 3.1, "MUELLE Y RÍO", 18, "#c8d6de", True, "#22303a")
    sheet.label(-12.4, 1.9, "al patio", 15, "#f4efe4", True, "#8f897e")
    sheet.label(2, -5.0, "se firma acá", 15, RED, True)
    sheet.label(0.8, -9.55, "muro alto del fondo", 14, "#4a4036")
    sheet.label(3.2, 9.6, "muro bajo, del lado de la cámara", 14, "#4a4036")
    sheet.add("</g>")
    x = sheet.left + sheet.w + 40
    y = sheet.legend(x, "Quiénes están", [
        ("1", RED, ["Donde empieza el jugador, en el muelle."]),
        ("2", INK, ["El escriba, con su mesa y el contrato."]),
        ("3", INK, ["El testigo."]),
        ("4", INK, ["El borracho, en su rincón de toneles."]),
        ("5", INK, ["El herido, con camilla, balde y brasero."]),
        ("6", INK, ["Dos guardias. Tapan la puerta hasta", "que se firma y se corren a los lados."]),
    ])
    sheet.top += y - sheet.top - 10
    y = sheet.legend(x, "Qué hay", [
        ("7", "#2f5f9e", ["Puerta doble y pasaje oscuro. Da al", "patio del fuerte."]),
        ("8", "#2f5f9e", ["Cartelera de reclutamiento."]),
        ("9", "#2f5f9e", ["Armería: percha de armaduras, cascos,", "maniquí, gambesones y archivo."]),
        ("10", "#2f5f9e", ["Cajón abierto con la armadura que", "entregan al firmar."]),
        ("11", "#2f5f9e", ["Armero de la guarnición. Los escudos", "están del otro lado de la puerta."]),
        ("12", "#2f5f9e", ["Bote amarrado y muelle de madera."]),
        ("13", "#2f5f9e", ["Esquina derrumbada."]),
    ])
    sheet.top = 170
    sheet.save("interior-salon-alistamiento-planta.svg", 1900, "EL SALÓN DE ALISTAMIENTO, POR DENTRO", "Una sala de piedra de 20 por 20 m, medio en ruinas, abierta al río por el este. Acá empieza el juego.", "Canónico: dibujado desde los datos del juego (enlistment-hall). En rojo, el camino: muelle, firma y salida al patio.", 5)


def road():
    region = json.loads((SCENARIOS / "open-world/regions/first-fort.json").read_text())
    terrain = json.loads((SCENARIOS / "open-world/terrain.json").read_text())
    sheet = Sheet(-190, 156, -92, 268, 11)
    sheet.add('<g clip-path="url(#frame)">')
    sheet.box(-141, 212, 100, 114, 0, "url(#ground)", "none")
    for cut in terrain["cuts"]:
        line = cut.get("line")
        if line and any(-200 < x < -80 and 140 < y < 280 for x, y in line):
            wet = "river" in cut.get("id", "") or cut.get("water") is not None or cut.get("kind") == "river"
            sheet.path(line, "#2c3a45" if wet else "#a39a88", cut.get("width", 10) * sheet.s)
    for way in terrain["roads"]:
        sheet.path(way["line"], "#c3b28f", way["width"] * sheet.s)
    sheet.box(-174.5, 186, 3, 3, 0, "url(#stone)")
    sheet.box(-181, 186, 14, 3, 0, "url(#stone)")
    sheet.disc(-174.5, 186, 4, "url(#stone)")
    sheet.box(-174.5, 164, 3, 6, 0, "url(#stone)")
    sheet.box(-174.5, 181.5, 3, 9, 0, "url(#stone)")
    sheet.box(-176, 172, 7, 10, 0, "url(#stone)")
    sheet.box(-168.9, 172, 7, 4, 0, "url(#wood)", RED, 3)
    sheet.box(-161.4, 172, 8.6, 5, 0, "url(#stone)")
    sheet.box(-125, 251, 5, 14, 0, "url(#wood)", RED, 3)
    camp = next(p for p in region["props"] if p["model"] == "props.courtyard-cross" and p["x"] > -170)
    sheet.disc(camp["x"], camp["y"], 9, "none", "#8f4a34", 6, 'stroke-dasharray="26 8"')
    sheet.label(camp["x"], camp["y"] - 2, "campamento", 16, bold=True)
    sheet.label(camp["x"], camp["y"] + 3, "con los muros viejos", 13)
    packs = {}
    for spawn in region["spawns"]:
        if spawn["archetype"] == "possessed":
            packs.setdefault(spawn.get("pack", spawn["id"]), []).append(spawn)
    for members in packs.values():
        x = sum(m["x"] for m in members) / len(members)
        y = sum(m["y"] for m in members) / len(members)
        sheet.disc(x, y, 3.2 if len(members) > 1 else 1.4, "#6d2a22", "#3b120d", 2, 'opacity="0.55"')
        if len(members) > 1:
            sheet.label(x, y + 0.5, f"{len(members)}", 16, "#fff", True, "#6d2a22")
    way = next(r for r in terrain["roads"] if r["from"] == "fort-drawbridge" and r["to"] == "gathering-clearing")["line"]
    sheet.path([(-184, 172), (-157, 172)] + [p for p in way if p[1] < 264][1:], RED, 5, 'marker-end="url(#go)" stroke-dasharray="14 9"')
    for x, y, n in ((-150.5, 194, 1), (-137, 209, 2), (-126.6, 225, 3)):
        sheet.number(x, y, str(n), RED)
    sheet.label(-181, 178.5, "FUERTE", 20, bold=True)
    sheet.label(-163, 167.5, "PUENTE LEVADIZO", 16, RED, True)
    sheet.label(-116, 251, "primer puente del río", 16, RED, True)
    sheet.label(-102, 165, "camino este", 15)
    sheet.label(-112, 265, "al bosque de la misión 02", 15)
    sheet.add("</g>")
    x = sheet.left + sheet.w + 40
    y = sheet.legend(x, "Los tres encuentros", [
        ("1", RED, ["Un poseído solo. Enseña a esperar", "con el escudo."]),
        ("2", RED, ["Uno agachado, comiendo carroña.", "Se le llega despacio, por la espalda."]),
        ("3", RED, ["Dos juntos, al lado de un carro", "volcado, en el barro."]),
    ])
    for line in ("Son diseño: todavía no están en el juego.", "", "Las manchas rojas con número sí están:", "son los grupos de poseídos que hay hoy", "en el mapa, y cuántos tiene cada uno."):
        sheet.words(x, y + 6, line, 18)
        y += 24 if line else 12
    sheet.save("exterior-camino-del-fuerte-planta.svg", 1600, "AL SALIR DEL FUERTE: EL CAMINO DE LA MISIÓN 01", "Del puente levadizo al primer puente del río, por el sur del campamento.", "La geografía, los caminos y los grupos salen de los datos del juego. Los encuentros son la propuesta de la misión.", 10)


hall()
road()
