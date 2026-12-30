"""The ten camp layouts. Metres, the cross at (0, 0), +x east, +y south, rotation as in the game."""
import json
from math import atan2, cos, hypot, pi, radians, sin

CROSS = "props.courtyard-cross"
NEW = {"props.wedge-tent", "props.lean-to", "props.bedroll"}
PITCH = {
    "props.sharpened-stakes": 1.9, "props.wattle-fence": 2.95, "props.wooden-fence": 1.95,
    "props.palisade": 1.95, "props.broken-cart": 3.1, "props.cut-logs": 2.2, "props.plank-stack": 2.3,
    "props.broken-brick-wall": 3.5, "props.adobe-wall": 1.9, "props.loose-rocks-b": 1.5,
}


def spot(angle, distance):
    a = radians(angle)
    return distance * sin(a), -distance * cos(a)


def facing_cross(x, y):
    return atan2(x, -y)


class Layout:
    def __init__(self, number, id, name, idea, terrain, ground, dims):
        self.row = {"id": id, "number": number, "name": name, "idea": idea, "terrain": terrain, "metres": dims}
        self.ground, self.props, self.posts, self.gates, self.count = ground, [], [], [], {}
        self.add(CROSS, 0, 0, 0, lit=True)

    def add(self, model, x, y, rotation=None, **more):
        name = model.removeprefix("props.")
        self.count[name] = self.count.get(name, 0) + 1
        turn = facing_cross(x, y) if rotation is None else rotation
        prop = {"id": f"{name}-{self.count[name]}", "model": f"props.{name}", "x": round(x, 2), "y": round(y, 2)}
        turn = round((turn + pi) % (2 * pi) - pi, 3)
        if turn:
            prop["rotation"] = turn
        prop.update(more)
        self.props.append(prop)
        return prop

    def polar(self, model, angle, distance, turn=0.0, **more):
        x, y = spot(angle, distance)
        return self.add(model, x, y, facing_cross(x, y) + turn, **more)

    def post(self, does, x, y, facing=None):
        facing = facing_cross(x, y) if facing is None else facing
        self.posts.append({"id": f"{does}-{sum(p['does'] == does for p in self.posts) + 1}", "does": does,
                           "x": round(x, 2), "y": round(y, 2), "facing": round((facing + pi) % (2 * pi) - pi, 3)})

    def inside(self, prop, right, front):
        r = prop.get("rotation", 0)
        return prop["x"] + right * cos(r) - front * sin(r), prop["y"] + right * sin(r) + front * cos(r)

    def tent(self, angle, distance, turn=0.0):
        self.polar("wedge-tent", angle, distance, turn)

    def lean_to(self, angle, distance, turn=0.0, beds=3):
        roof = self.polar("lean-to", angle, distance, turn)
        for right in {1: (0,), 2: (-0.6, 0.6), 3: (-1, 0, 1)}[beds]:
            x, y = self.inside(roof, right, 0.2)
            self.bed(x, y, roof.get("rotation", 0))

    def bed(self, x, y, rotation):
        self.add("bedroll", x, y, rotation)
        self.post("rests", x, y, rotation)

    def wall(self, vertices, models, gates=()):
        """Closes a clockwise polygon. `gates` are (edge, fraction, width)."""
        n = len(vertices)
        for i, a in enumerate(vertices):
            b = vertices[(i + 1) % n]
            model = models[i % len(models)] if isinstance(models, (list, tuple)) else models
            length = hypot(b[0] - a[0], b[1] - a[1])
            ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
            cuts = [(0, length)]
            for edge, fraction, width in gates:
                if edge == i:
                    middle = length * fraction
                    self.gates.append({"x": round(a[0] + ux * middle, 2), "y": round(a[1] + uy * middle, 2),
                                       "facing": round(atan2(uy, ux) + pi, 3), "width": width})
                    cuts = [(0, middle - width / 2), (middle + width / 2, length)]
            if model is None:
                continue
            for start, end in cuts:
                if end - start < 0.6:
                    continue
                kinds = model if isinstance(model, tuple) else (model,)
                row = []
                while not row or sum(PITCH["props." + m] for m in row) < end - start - 0.9:
                    row.append(kinds[len(row) % len(kinds)])
                stretch, at = (end - start) / sum(PITCH["props." + m] for m in row), start
                for piece in row:
                    half = PITCH["props." + piece] * stretch / 2
                    self.add(piece, a[0] + ux * (at + half), a[1] + uy * (at + half), atan2(uy, ux) + pi)
                    at += 2 * half

    def prayer(self, middle=180, spread=200, distance=2.6):
        for k in range(7):
            self.post("prays", *spot(middle - spread / 2 + spread * k / 6, distance))

    def guard(self, x, y, away=True):
        self.post("guards", x, y, facing_cross(x, y) + (pi if away else 0))

    def done(self):
        return {**self.row, "ground": [[round(x, 2), round(y, 2)] for x, y in self.ground],
                "gates": self.gates, "props": self.props, "posts": self.posts}


def ring(count, rx, ry=None, start=0):
    return [(rx * sin(2 * pi * (k + start) / count), -(ry or rx) * cos(2 * pi * (k + start) / count)) for k in range(count)]


def grown(points, by=1.6):
    return [(x + by * x / hypot(x, y), y + by * y / hypot(x, y)) for x, y in points]


def corro():
    v = ring(12, 7.6, start=0.5)
    c = Layout(1, "ring", "El corro", "Estacas en círculo y todo mira a la cruz: el campamento más simple de levantar en una noche.",
               "Llano abierto", grown(v), "15,2 × 15,2 m")
    c.wall(v, "sharpened-stakes", [(5, .5, 2.8)])
    c.tent(-62, 5.0, .1); c.tent(-18, 5.1, -.12)
    c.lean_to(48, 5.0, .06)
    c.polar("iron-brazier", 118, 4.6, lit=True); c.polar("chained-firewood", 132, 5.8, .4)
    c.polar("overturned-bench", 96, 4.8, .2)
    c.polar("crate", -100, 5.7, .3); c.polar("burlap-sacks", -118, 5.7); c.polar("cask", -134, 5.6)
    c.polar("standing-torch", 158, 6.0, lit=True)
    c.prayer(); c.guard(-1.7, 5.4); c.guard(*spot(-90, 4.0))
    return c.done()


def herradura():
    v = [(-6.6, -4.2), (-3.4, -7.0), (3.4, -7.0), (6.6, -4.2), (6.6, 3.8), (4.4, 6.6), (-4.4, 6.6), (-6.6, 3.8)]
    c = Layout(2, "horseshoe", "La herradura", "El zarzo corta el viento del norte; los refugios dan la espalda al frío y la boca queda a sotavento.",
               "Llano con viento", grown(v), "13,2 × 13,6 m")
    c.wall(v, "wattle-fence", [(5, .5, 3.2)])
    c.lean_to(0, 5.3, 0.04)
    c.tent(-50, 5.35, .15); c.tent(50, 5.4, -.1)
    c.add("iron-brazier", 4.6, .6, lit=True); c.add("quay-woodpile", 5.5, 2.5, 0.05)
    c.add("table-bench", -4.7, 1.2, pi / 2 + .15); c.add("cask", -5.6, 3.1); c.add("crate-open", -4.3, 4.7, -2.5)
    c.add("standing-torch", 2.4, 5.6, 0, lit=True); c.add("burlap-sacks", 4.6, 4.5, .4)
    c.prayer(); c.guard(-1.9, 5.3); c.guard(4.3, -1.0, False)
    return c.done()


def encrucijada():
    v = [(-6.8, -6.6), (6.8, -6.6), (6.8, 6.6), (-6.8, 6.6)]
    c = Layout(3, "crossroads", "La encrucijada", "El camino entra por el oeste y sale por el este: se cruza el campamento pasando junto a la cruz.",
               "Sobre un camino", grown(v, 1.8), "13,6 × 13,2 m")
    c.wall(v, "wooden-fence", [(1, .5, 3), (3, .5, 3)])
    c.tent(-38, 6.1, -.35); c.tent(4, 5.0, .1)
    c.lean_to(43, 6.2, .3, beds=2)
    c.add("lean-to", -4.4, 4.9, pi - .06)
    c.bed(-5.0, 4.7, pi - .06); c.bed(-3.8, 4.7, pi - .06)
    c.add("iron-brazier", -1.0, 5.2, lit=True); c.add("chained-firewood", .6, 5.7, .3)
    c.add("overturned-bench", 2.6, 4.9, pi)
    c.add("crate", 5.6, 5.4, -.9); c.add("cask", 4.5, 5.7); c.add("burlap-sacks", 5.6, 3.9, .5)
    c.add("signpost", 6.0, -2.3, .4); c.add("standing-torch", -6.0, -2.2, 0, lit=True)
    c.prayer(180, 180); c.guard(5.7, 1.4); c.guard(-5.7, 1.3)
    return c.done()


def carros():
    v = [(-3.2, -7.4), (3.2, -7.4), (8.0, 4.6), (5.2, 6.8), (-5.2, 6.8), (-8.0, 4.6)]
    c = Layout(4, "overturned-carts", "Los carros volcados", "Una caravana que no llegó: los carros son la muralla y las tablas tapan los huecos.",
               "Borde de camino", grown(v), "16 × 14,2 m")
    c.wall(v, ["plank-stack", ("broken-cart", "plank-stack"), "cut-logs", "cut-logs", "cut-logs", ("plank-stack", "broken-cart")], [(3, .5, 2.6)])
    c.tent(0, 5.3, .08)
    c.lean_to(-100, 4.9, .55, beds=2); c.lean_to(100, 4.9, -.55, beds=2)
    c.add("iron-brazier", -3.0, -3.6, lit=True); c.add("broken-cartwheel", 3.0, -4.2, .7)
    c.add("crate", 5.6, 4.5, .8); c.add("burlap-sacks", 4.1, 5.0, 2); c.add("cask", -4.3, 5.0)
    c.add("carpenter-tools", -5.4, 4.0, 2.3)
    c.add("hanging-lantern-post", 2.2, 5.8, 0, lit=True)
    c.prayer(); c.guard(-1.9, 5.5); c.guard(2.9, -2.6, False)
    return c.done()


def empalizada():
    v = [(-6.4, -6.4), (6.6, -6.4), (6.6, 2.4), (2.4, 6.6), (-6.4, 6.6)]
    c = Layout(5, "palisade-corner", "El rincón de la empalizada", "Dos muros altos que quedaron de otra guerra tapan el norte y el oeste; el resto se cerró con estacas.",
               "Ruina de fuerte", grown(v), "13 × 13 m")
    c.wall(v, ["palisade", "sharpened-stakes", "sharpened-stakes", "sharpened-stakes", "palisade"], [(2, .5, 2.6)])
    c.lean_to(-2, 5.0, -.03); c.tent(-46, 6.3, 0)
    c.add("lean-to", -5.0, .4, -pi / 2); c.bed(-4.8, -.2, -pi / 2); c.bed(-4.8, 1.0, -pi / 2)
    c.add("iron-brazier", 4.6, -3.0, lit=True); c.add("chained-firewood", 5.5, -4.6, .3)
    c.add("table-bench", 4.9, -.4, -pi / 2)
    c.add("crate", -5.2, 4.2, 1.5); c.add("crate", -5.2, 5.5, 1.7); c.add("cask", -4.0, 5.6)
    c.add("burlap-sacks", -2.4, 5.4, .3); c.add("standing-torch", 1.0, 5.6, 0, lit=True)
    c.prayer(200, 190); c.guard(3.0, 3.4); c.guard(4.2, -4.9, False)
    return c.done()


def tapia():
    v = [(-7.4, -5.8), (7.4, -5.8), (7.4, 5.8), (-7.4, 5.8)]
    c = Layout(6, "ruined-walls", "La tapia en ruinas", "Una casa sin techo: el ladrillo guarda el calor del brasero y las lonas cuelgan de lo que quedó en pie.",
               "Casa derruida", grown(v), "14,8 × 11,6 m")
    c.wall(v, ["broken-brick-wall", "adobe-wall", "adobe-wall", "adobe-wall"], [(2, .3, 2.2), (3, .4, 1.8)])
    for x in (-5.55, -1.85, 1.85, 5.55):
        c.add("loose-rocks-b", x, -6.0, x)
    c.lean_to(-44, 5.6, .77); c.lean_to(44, 5.6, -.77)
    c.add("iron-brazier", 0, -4.1, lit=True)
    c.add("tombstones", 6.0, 4.4, -.4)
    c.add("overturned-bench", 5.4, .4, pi / 2); c.add("burlap-sacks", 4.2, 4.4, .2)
    c.add("cask", -6.4, 4.6); c.add("crate", -5.2, 4.8, .2); c.add("chained-firewood", -5.7, .1 + 2.8, 1.2)
    c.add("standing-torch", 1.1, 4.9, 0, lit=True)
    c.prayer(180, 190); c.guard(3.0, 3.9); c.guard(-5.4, .6)
    return c.done()


def bosque():
    v = [(-6.6, -5.2), (-1.5, -7.6), (5.0, -6.8), (7.6, -1.0), (6.2, 5.0), (.8, 7.2), (-5.4, 5.8), (-7.8, .4)]
    c = Layout(7, "forest-clearing", "El claro del bosque", "Troncos talados cierran los huecos entre los árboles; las lonas se atan a los que siguen en pie.",
               "Bosque", grown(v), "15,4 × 14,8 m")
    c.wall(v, "cut-logs", [(5, .5, 2.4)])
    for model, x, y in (("forest-tree", -7.6, -6.4), ("forest-tree-b", -.8, -8.7), ("forest-tree-d", 6.6, -7.6), ("dead-tree", 8.9, -.6), ("forest-tree-c", -9.1, .3)):
        c.add(model, x, y, x)
    c.lean_to(-32, 5.2, .1); c.tent(18, 5.4, -.15); c.tent(66, 5.3, .1)
    c.add("iron-brazier", -5.2, .2, lit=True); c.add("chained-firewood", -5.9, 2.0, .2)
    c.add("cut-logs", 5.1, 1.3, pi / 2 + .1); c.add("burlap-sacks", 4.3, 4.6, .9); c.add("crate", -4.6, 4.4, .6)
    c.add("cask", -5.6, 3.6); c.add("fallen-branches", 3.0, 5.6, .5)
    c.add("hanging-lantern-post", -.6, 5.8, 0, lit=True)
    c.prayer(); c.guard(-2.9, 4.7); c.guard(*spot(100, 3.9), away=False)
    return c.done()


def penascal():
    v = [(-8.4, -2.8), (-5.0, -5.2), (4.6, -5.2), (8.4, -2.4), (8.4, 2.6), (5.0, 5.0), (-5.2, 5.0), (-8.4, 2.4)]
    c = Layout(8, "boulders", "El peñascal", "Largo y angosto entre peñas: el refugio está en las puntas y la cruz parte el paso en dos.",
               "Roca y ladera", grown(v), "16,8 × 10,2 m")
    c.wall(v, "loose-rocks-b", [(3, .5, 2.6)])
    c.tent(-78, 6.6, .1); c.lean_to(-124, 5.1, -.62, beds=2)
    c.lean_to(56, 5.4, .6 - 1.05, beds=2); c.lean_to(118, 5.3, .35, beds=2)
    c.add("iron-brazier", -4.2, -3.5, lit=True); c.add("chained-firewood", -2.6, -4.0, .2)
    c.add("crate", 1.8, -3.9, .1); c.add("cask", .6, -4.0); c.add("burlap-sacks", -.6 - .3, 4.0, .1)
    c.add("standing-torch", 7.2, -1.9, 0, lit=True)
    c.prayer(180, 200, 2.4); c.guard(6.8, .9); c.guard(-4.2, -1.8, False)
    return c.done()


def hospital():
    v = [(-7.6, -5.0), (-3.4, -7.2), (3.4, -7.2), (7.6, -5.0), (7.6, 4.6), (3.6, 6.8), (-3.6, 6.8), (-7.6, 4.6)]
    c = Layout(9, "infirmary", "El hospital de campaña", "Los heridos duermen al reparo y alcanzan la cruz sin cruzar el paso de los sanos.",
               "Llano, cerca del agua", grown(v), "15,2 × 14 m")
    c.wall(v, "wattle-fence", [(5, .5, 2.8)])
    c.lean_to(-90, 5.4, 0); c.lean_to(-32, 6.0, -.1, beds=2); c.lean_to(32, 6.0, .1, beds=2)
    c.add("stretcher", 5.5, -1.6, pi / 2 + .05)
    c.add("table-bench", 5.6, 1.4, -pi / 2); c.add("quay-bucket", 4.6, 3.0, 0); c.add("quay-folded-linen", 5.4, 3.1, .3)
    c.add("iron-brazier", 0, -5.0, lit=True)
    c.add("cask", 5.9, 4.3); c.add("salt-tub", 4.7, 4.9); c.add("crate", -5.6, 4.0, .9); c.add("chained-firewood", -4.2, 4.9, .2)
    c.add("hanging-lantern-post", 2.0, 5.9, 0, lit=True)
    c.prayer(); c.guard(-1.9, 5.3); c.guard(3.9, .2, False)
    return c.done()


def bateria():
    v = [(-7.6, -3.2), (-5.2, -6.2), (0, -7.4), (5.2, -6.2), (7.6, -3.2), (7.6, 5.8), (-7.6, 5.8)]
    c = Layout(10, "battery", "La batería", "Media luna con dos bombardas hacia el camino. La pólvora, seca y a más de seis metros del fuego.",
               "Alto sobre un paso", grown(v), "15,2 × 13,2 m")
    c.wall(v, ["sharpened-stakes"] * 5 + ["wattle-fence", "sharpened-stakes"], [(5, .5, 2.8)])
    c.add("bombard", -2.6, -5.0, pi + .46); c.add("bombard", 2.6, -5.0, pi - .46)
    c.add("bombard-shot", 0, -5.6, .2)
    c.lean_to(-92, 5.4, 0); c.tent(88, 5.7, 0); c.tent(121, 6.5, .1)
    c.add("powder-keg", 6.1, -3.2); c.add("powder-keg", 5.6, -3.8); c.add("crate", 5.0, -2.7, .7)
    c.add("iron-brazier", -4.6, 4.0, lit=True); c.add("chained-firewood", -6.1, 4.3, .2)
    c.add("cask", 2.6, 4.8); c.add("burlap-sacks", -2.9, 5.0 - .1, .2)
    c.add("standing-torch", -1.8 - .1, -3.9 + 7.7 + 1.0, 0, lit=True)
    c.prayer(180, 200); c.guard(-4.3, -3.5); c.guard(4.0, -3.4)
    return c.done()


LAYOUTS = [corro(), herradura(), encrucijada(), carros(), empalizada(), tapia(), bosque(), penascal(), hospital(), bateria()]
