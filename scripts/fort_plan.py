"""Plano del primer fuerte, rehecho: isla en el meandro, muros romanicos, puente levadizo.

    python3 scripts/fort_plan.py

Las medidas son las del juego (demons-must-die, region first-fort): metros, x al este, y al sur.
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "svgs/mision-01/fuerte-inicial-isla-planta.svg"
S = 14.0
X0, Y0, X1, Y1 = -262, 119, -132, 212
LEFT, TOP = 60, 180
W, H = (X1 - X0) * S, (Y1 - Y0) * S

out = []


def px(x):
    return LEFT + (x - X0) * S


def py(y):
    return TOP + (y - Y0) * S


def add(text):
    out.append(text)


def rect(x0, y0, x1, y1, fill, stroke="#1d1a16", w=1.5, extra=""):
    add(f'<rect x="{px(x0):.1f}" y="{py(y0):.1f}" width="{(x1-x0)*S:.1f}" height="{(y1-y0)*S:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {extra}/>')


def disc(x, y, r, fill, stroke="#1d1a16", w=1.5, extra=""):
    add(f'<circle cx="{px(x):.1f}" cy="{py(y):.1f}" r="{r*S:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {extra}/>')


def line(points, stroke, w, extra=""):
    d = "M" + " L".join(f"{px(x):.1f} {py(y):.1f}" for x, y in points)
    add(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round" {extra}/>')


def curve(points):
    p = [points[0], *points, points[-1]]
    done = []
    for i in range(1, len(p) - 2):
        for k in range(8):
            t = k / 8
            done.append(tuple(0.5 * (2 * p[i][c] + (p[i + 1][c] - p[i - 1][c]) * t + (2 * p[i - 1][c] - 5 * p[i][c] + 4 * p[i + 1][c] - p[i + 2][c]) * t * t + (3 * p[i][c] - p[i - 1][c] - 3 * p[i + 1][c] + p[i + 2][c]) * t ** 3) for c in (0, 1)))
    return done + [points[-1]]


def label(x, y, text, size=17, fill="#1d1a16", bold=False, anchor="middle", halo="#e9e1d2", italic=False):
    add(f'<text x="{px(x):.1f}" y="{py(y):.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" stroke="{halo}" stroke-width="4" paint-order="stroke" {"font-weight=\"bold\"" if bold else ""} {"font-style=\"italic\"" if italic else ""}>{text}</text>')


def words(x, y, text, size=19, bold=False, fill="#1d1a16", anchor="start"):
    add(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" {"font-weight=\"bold\"" if bold else ""}>{text}</text>')


def number(x, y, n, colour="#1d1a16"):
    disc(x, y, 1.0, "#f4efe4", colour, 2.5)
    add(f'<text x="{px(x):.1f}" y="{py(y)+6:.1f}" font-size="17" text-anchor="middle" font-weight="bold" fill="{colour}">{n}</text>')


RIVER = [(-272, 262), (-264, 246), (-257, 230), (-249, 212), (-241, 196), (-237, 180), (-236, 160), (-235.5, 148), (-233, 140), (-227, 133.5), (-217, 131), (-200, 130.5), (-183, 131), (-173.5, 134), (-167.5, 141), (-165.5, 150), (-165.5, 172), (-165.5, 190), (-167, 208), (-170, 228), (-173, 246), (-174, 262)]

add('''<svg xmlns="http://www.w3.org/2000/svg" width="2500" height="1960" viewBox="0 0 2500 1960" font-family="Liberation Sans, DejaVu Sans, Arial, sans-serif">
<title>Misión 01 - El fuerte inicial en su isla - planta y cortes</title>
<defs>
<pattern id="stone" width="28" height="20" patternUnits="userSpaceOnUse"><rect width="28" height="20" fill="#77736c"/><path d="M0 0H28M0 10H28M9 0V10M22 10V20M0 20H28" stroke="#55514b" stroke-width="1.3"/></pattern>
<pattern id="mud" width="18" height="18" patternUnits="userSpaceOnUse"><rect width="18" height="18" fill="#63533f"/><circle cx="5" cy="6" r="1.6" fill="#735f49"/><circle cx="13" cy="13" r="1.3" fill="#524432"/></pattern>
<pattern id="ground" width="40" height="40" patternUnits="userSpaceOnUse"><rect width="40" height="40" fill="#d9d0bf"/><circle cx="9" cy="12" r="1.2" fill="#c9bfac"/><circle cx="28" cy="30" r="1.2" fill="#c9bfac"/></pattern>
<pattern id="wood" width="10" height="40" patternUnits="userSpaceOnUse"><rect width="10" height="40" fill="#7b5a38"/><path d="M0 0V40" stroke="#4a3420" stroke-width="2"/></pattern>
<radialGradient id="fire"><stop offset="0" stop-color="#ffb347" stop-opacity="0.75"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>
<radialGradient id="holy"><stop offset="0" stop-color="#fff3c4" stop-opacity="0.75"/><stop offset="1" stop-color="#fff3c4" stop-opacity="0"/></radialGradient>
<marker id="go" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="#b8321e"/></marker>
<marker id="walk" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10z" fill="#2f5f9e"/></marker>''')
add(f'<clipPath id="frame"><rect x="{LEFT}" y="{TOP}" width="{W}" height="{H}"/></clipPath></defs>')
add('<rect width="2500" height="1960" fill="#f4efe4"/>')
words(60, 76, "EL FUERTE INICIAL, EN SU ISLA", 40, True)
words(60, 116, "Un brazo del río rodea el fuerte. Muros de 3 m de espesor, tres torres y casa de puerta. Se sale por el puente levadizo.", 25, fill="#4a4036")
words(60, 150, "Medidas del juego, en metros. Canónico: es el fuerte que está hoy en el mapa abierto (región first-fort).", 20, fill="#6a5e50")

add('<g clip-path="url(#frame)">')
rect(X0, Y0, X1, Y1, "url(#ground)")
river = curve(RIVER)
line(river, "#8a7a62", 13.4 * S)
line(river, "#2c3a45", 12 * S)
for shift in (-3.2, 0, 3.2):
    line([(x + shift * 0.7, y + shift * 0.7) for x, y in river], "#4d6474", 1.6, 'stroke-dasharray="26 34"')
ROAD = "#c3b28f"
for road in ([(-157, 172), (-148, 169), (-128, 166)], [(-154, 172), (-153.5, 186), (-149, 199), (-138, 209), (-128, 220)], [(-153, 171), (-154, 150), (-158, 132), (-170, 116)], [(-242, 167.5), (-252, 166.5), (-270, 161)], [(-205, 187), (-208, 197), (-216, 214)]):
    line(curve(road), "#a8976f", 4.4 * S)
    line(curve(road), ROAD, 3.6 * S)
rect(-222, 144.5, -176, 184.5, "url(#mud)", "none", 0)

for x, y, r in ((-213, 148, 5), (-202, 146, 5), (-221, 158, 5), (-220, 174, 4), (-182, 163, 5), (-190, 183, 4), (-181, 180, 4)):
    add(f'<circle cx="{px(x)}" cy="{py(y)}" r="{r*S}" fill="url(#fire)"/>')
add(f'<circle cx="{px(-201.7)}" cy="{py(166.5)}" r="{7.5*S}" fill="url(#holy)"/>')

STONE = "url(#stone)"
rect(-223.5, 141.5, -190, 144.5, STONE)
rect(-225, 143, -222, 164.5, STONE)
rect(-225, 170.5, -222, 186, STONE)
rect(-223.5, 184.5, -208, 187.5, STONE)
rect(-202, 184.5, -174.5, 187.5, STONE)
rect(-176, 161, -173, 167, STONE)
rect(-176, 177, -173, 186, STONE)
for x in range(-219, -190, 3):
    rect(x, 141.5, x + 1.4, 142.1, "#eef2f4", "none", 0)
rect(-225.6, 164.5, -221.4, 166, STONE)
rect(-225.6, 169, -221.4, 170.5, STONE)
rect(-225, 166, -222, 169, "url(#wood)")
rect(-208.6, 184, -206.2, 188, STONE)
rect(-203.8, 184, -201.4, 188, STONE)
rect(-206.2, 185, -203.8, 187, "url(#wood)")
for x, y, r, roof in ((-223.5, 143, 4.2, True), (-223.5, 186, 4.0, False), (-174.5, 186, 4.0, False)):
    disc(x, y, r, STONE)
    disc(x, y, r - 1.2, "#4a4036" if not roof else "#5d4630")
    if roof:
        for a in range(0, 360, 30):
            line([(x, y), (x + 3 * math.cos(math.radians(a)), y + 3 * math.sin(math.radians(a)))], "#33261a", 1.5)

rect(-190, 141.5, -172, 161, STONE)
rect(-188.6, 142.9, -173.4, 159.6, "#6d5c48")
for y in range(145, 160, 3):
    line([(-188.6, y), (-181 + (y % 2) * 3, y)], "#33261a", 5)
rect(-173.6, 149, -171.8, 153.5, "#6d5c48", "none", 0)
rect(-194, 148, -190, 162, STONE)
rect(-193.2, 149, -190.6, 162, "#6d5c48", "none", 0)
rect(-172, 149.6, -168.5, 153, "url(#wood)")

rect(-179.5, 167, -172.5, 177, STONE)
rect(-179.6, 169.9, -172.4, 174.1, "#6d5c48", "none", 0)
rect(-172.4, 170, -165.4, 174, "url(#wood)", "#b8321e", 3)
rect(-165.6, 169.4, -157, 174.6, STONE)
rect(-165.6, 170.1, -157, 173.9, "#a59d8d", "none", 0)
line([(-172.4, 170), (-165.4, 170)], "#1d1a16", 2, 'stroke-dasharray="5 4"')
line([(-172.4, 174), (-165.4, 174)], "#1d1a16", 2, 'stroke-dasharray="5 4"')
rect(-241.5, 166.6, -229.8, 168.4, "url(#wood)")
for y in (168.4, 175.6):
    rect(-183.2, y - 0.7, -181.6, y + 0.7, "#7b5a38")

add(f'<path d="M{px(-201.7)} {py(163.8)}V{py(169)}M{px(-203.2)} {py(165.4)}H{px(-200.2)}" stroke="#2b2118" stroke-width="11"/>')
for y in (170.4, 172, 173.6):
    for x in (-205.4, -200.8):
        rect(x, y, x + 2.8, y + 0.6, "#7b5a38", "#33261a", 1)
rect(-213.6, 146.6, -211.4, 147.5, "#d9d0bf")
for x, y in ((-205.4, 145.6), (-198.9, 145.6), (-195.5, 146.2), (-193.9, 146.3), (-219.4, 181.4)):
    rect(x - 0.45, y - 0.95, x + 0.45, y + 0.95, "#d8ccae")
rect(-196.6, 145, -192.6, 147.6, "#8c7f66", extra='opacity="0.6"')
for x, y in ((-196.6, 159.2), (-196.9, 160.6), (-198.6, 159.2)):
    rect(x - 0.5, y - 0.5, x + 0.5, y + 0.5, "#7b5a38")
for x, y in ((-213.4, 181.6), (-214.5, 181.7)):
    rect(x - 0.4, y - 1, x + 0.4, y + 1, "#5d4630")
disc(-211, 176, 1.1, "#8d877c", "#33261a", 3)
for x, y in ((-220.4, 151), (-219.2, 150.4), (-220.8, 152.4)):
    disc(x, y, 0.55, "#7b5a38")
for x, y in ((-211.5, 182.4), (-197, 182.2), (-192.6, 182)):
    rect(x, y - 1.2, x + 3.2, y + 1, "#8c7f66")
rect(-189, 177.4, -185.4, 179.4, "#8a5a34", "#1d1a16", 2)
for x, y in ((-186, 197), (-183, 198.5), (-180, 196.6), (-184.5, 201), (-181, 202)):
    line([(x, y - 0.9), (x, y + 0.9)], "#33261a", 3)
    line([(x - 0.6, y - 0.3), (x + 0.6, y - 0.3)], "#33261a", 3)
for y in (193, 194.6, 196.2):
    line([(-226, y), (-217, y)], "#6d5c48", 5, 'stroke-dasharray="7 6"')
rect(-149.5, 177, -133.5, 193, "none", "#8f4a34", 7, 'stroke-dasharray="46 10"')
line([(-141.5, 183), (-141.5, 187)], "#2b2118", 6)
line([(-142.7, 184.3), (-140.3, 184.3)], "#2b2118", 6)

line(curve([(-192, 163.5), (-194, 169), (-189, 172.5), (-180, 172), (-166, 172), (-155.5, 172.6), (-153.6, 186), (-149, 199), (-138, 209), (-134, 211)]), "#b8321e", 5, 'marker-end="url(#go)" stroke-dasharray="16 9"')
line(curve([(-203, 147.5), (-206, 158), (-207, 168), (-204, 175), (-197, 176), (-196, 160), (-200, 149)]), "#2f5f9e", 3, 'marker-end="url(#walk)" stroke-dasharray="6 7"')

for x, y, n in ((-212.5, 149.4, 1), (-202, 146.1, 2), (-218, 153, 3), (-219.6, 178.6, 4), (-196.4, 179, 5), (-201.7, 162.4, 6), (-182.4, 166.2, 7), (-184.8, 170, 8), (-192, 164.2, 9), (-187.2, 176, 10), (-211, 178.6, 11), (-199.4, 161.4, 12), (-215.9, 180.4, 13)):
    number(x, y, n, "#b8321e" if n in (7, 9) else "#1d1a16")
label(-181, 151, "SALÓN DE", 19, bold=True)
label(-181, 153, "ALISTAMIENTO", 19, bold=True)
label(-181, 155, "(ver el plano del interior)", 14)
label(-168.8, 148.4, "muelle", 15, "#e9edf0", halo="#2c3a45")
label(-165, 167.6, "PUENTE LEVADIZO", 19, "#ffd9cf", True, halo="#2c3a45")
label(-162, 176.8, "calzada de piedra", 15, "#e9edf0", halo="#2c3a45")
label(-223.5, 137.8, "torre NO, techada, 9,5 m", 16, "#e9edf0", halo="#2c3a45")
label(-223.5, 192, "torre SO, 8 m", 15)
label(-172.5, 192, "torre SE, en ruinas", 15)
label(-204, 140.6, "muro norte: 6 m + almenas", 16)
label(-190, 190, "muro sur, bajo: 3,2 m + almenas", 16)
label(-236, 164.8, "poterna oeste", 16, "#e9edf0", halo="#2c3a45")
label(-236, 172, "abre en el capítulo 3", 14, "#e9edf0", halo="#2c3a45")
label(-205, 190, "poterna sur", 15)
label(-183, 205, "cementerio", 16)
label(-221.5, 199, "huerta helada", 16)
label(-203, 208, "LENGUA SEGURA, sin enemigos, hacia el muelle viejo", 16, "#4a4036", italic=True)
label(-141.5, 180.6, "campamento", 15, bold=True)
label(-141.5, 191, "con los muros viejos", 14)
label(-200, 131, "BRAZO DEL RÍO", 24, "#9fb6c4", True, halo="#2c3a45")
label(-146.5, 208, "quest 01", 17, "#b8321e", True)
label(-141, 164, "camino este", 15)
label(-152, 124, "camino norte, por fuera", 15, anchor="middle")
add('</g>')
add(f'<rect x="{LEFT}" y="{TOP}" width="{W}" height="{H}" fill="none" stroke="#3a342c" stroke-width="2"/>')
add(f'<g transform="translate({LEFT+70},{TOP+70})"><circle r="42" fill="#f4efe4" stroke="#1d1a16" stroke-width="2"/><path d="M0 -32L11 12L0 4L-11 12z" fill="#1d1a16"/><text y="34" font-size="20" font-weight="bold" text-anchor="middle">N</text></g>')
bx, by = LEFT + 30, TOP + H - 30
add(f'<path d="M{bx} {by}h{10*S}M{bx} {by-7}v14M{bx+10*S} {by-7}v14" stroke="#1d1a16" stroke-width="3"/>')
words(bx + 5 * S, by - 12, "10 m", 18, True, anchor="middle")

x = LEFT + W + 40
add(f'<rect x="{x}" y="{TOP}" width="{2440-x}" height="{H}" fill="#fbf7ee" stroke="#3a342c" stroke-width="2"/>')
x += 24
y = TOP + 42
PEOPLE = [
    ("1", ["Camilla. Bastián, mordido, se retuerce", "y la hermana Casilda lo atiende."]),
    ("2", ["Blasa, Ginés y Tobías, sentados contra", "el muro norte. Fermín cuida el fuego."]),
    ("3", ["Zacarías, borracho y chapita, habla solo", "junto a los toneles."]),
    ("4", ["Don Evaristo se aísla del resto."]),
    ("5", ["Nuño, ocho años, juega con su perro."]),
    ("6", ["La cruz y los bancos. Toribia casi no se", "levanta. Es el único lugar con luz."]),
    ("7", ["Manivelas del puente, una a cada", "lado del portón."]),
    ("8", ["Gaspar e Iñigo, los guardias. Bajan el", "puente cuando alguien va a salir."]),
    ("9", ["Puerta del salón, donde uno", "aparece al salir."]),
    ("10", ["Ezequiel y su carro (todavía no está)."]),
    ("11", ["Aljibe. Aldonza cuenta los chismes."]),
    ("12", ["Ruy y Cosme cargan cajones."]),
    ("13", ["Los ataúdes. Urraca le habla al suyo."]),
]
words(x, y, "Qué hay adentro", 27, True)
y += 44
for n, text in PEOPLE:
    add(f'<circle cx="{x+15}" cy="{y-6}" r="16" fill="#f4efe4" stroke="{"#b8321e" if n in ("7","9") else "#1d1a16"}" stroke-width="2.5"/>')
    words(x + 15, y, n, 17, True, anchor="middle")
    for k, row in enumerate(text):
        words(x + 44, y + k * 25, row, 20)
    y += 25 * len(text) + 16
y += 20
words(x, y, "Cómo se mueven", 27, True)
y += 36
for colour, text in (("#b8321e", ["Salida de la quest 01: salón, puente,", "corredor de los tres encuentros."]), ("#2f5f9e", ["Ronda de la gente: sentarse, rezar,", "pasear y volver a sentarse."])):
    add(f'<path d="M{x} {y-6}h32" stroke="{colour}" stroke-width="5" stroke-dasharray="10 6"/>')
    for k, row in enumerate(text):
        words(x + 44, y + k * 25, row, 20)
    y += 25 * len(text) + 14
y += 22
words(x, y, "Por qué así", 27, True)
y += 36
for row in ["El río defiende el este, el oeste y el", "norte. Al sur queda una lengua de", "tierra que solo da al agua.", "", "Los muros altos van al norte y al", "oeste, que la cámara ve de frente.", "Los del sur y el este son bajos para", "no tapar el patio.", "", "Nada se tira: los muros viejos pasan", "al campamento del otro lado del río."]:
    words(x, y, row, 20)
    y += 26 if row else 12

base = TOP + H + 350
K = 34
cx = 330
words(60, TOP + H + 50, "Corte de la muralla", 27, True)
def cut(points, fill, w=2):
    add(f'<path d="M{" L".join(f"{cx+a*K:.1f} {base-b*K:.1f}" for a, b in points)}Z" fill="{fill}" stroke="#1d1a16" stroke-width="{w}"/>')
add(f'<rect x="60" y="{base}" width="560" height="60" fill="#63533f"/><rect x="60" y="{base+14}" width="130" height="46" fill="#2c3a45"/>')
cut([(-2.1, 0), (-1.5, 1.8), (-1.5, 7.4), (-0.9, 7.4), (-0.9, 6), (1.75, 6), (1.75, 5.5), (1.5, 5), (1.5, 0.5), (1.7, 0.5), (1.7, 0)], STONE)
cut([(-1.55, 7.4), (-1.2, 7.62), (-0.85, 7.4)], "#ffffff", 1)
cut([(-0.9, 6), (-0.6, 6.25), (1.4, 6.12), (1.8, 6)], "#ffffff", 1)
add(f'<ellipse cx="{cx+1.75*K}" cy="{base-3.6*K}" rx="16" ry="62" fill="#17120e" opacity="0.75"/><circle cx="{cx+2.0*K}" cy="{base-2.3*K}" r="9" fill="#ff9d2e"/>')
for a, b, text, anchor in ((-2.4, 4.5, "3 m de piedra", "end"), (2.3, 6.1, "adarve con nieve", "start"), (2.6, 3.9, "hollín de la antorcha", "start"), (-2.4, 1.2, "talud", "end"), (2.3, 5.2, "arquillos románicos", "start"), (-2.4, 7.4, "almenas", "end")):
    words(cx + a * K, base - b * K, text, 18, anchor=anchor)
add(f'<path d="M{cx+3.1*K} {base}v{-1.75*K}" stroke="#b8321e" stroke-width="10"/><circle cx="{cx+3.1*K}" cy="{base-1.9*K}" r="8" fill="#b8321e"/>')
words(cx + 3.5 * K, base - 0.7 * K, "una persona", 17, fill="#b8321e")

cx = 1050
words(740, TOP + H + 50, "El puente levadizo, visto desde el sur", 27, True)
add(f'<rect x="740" y="{base}" width="{cx-740+0.4*K}" height="60" fill="#63533f"/><rect x="{cx+0.4*K}" y="{base+22}" width="{7*K}" height="38" fill="#2c3a45"/>')
cut([(-7, 0), (-7, 7), (0, 7), (0, 0)], STONE)
for k in range(5):
    cut([(-7 + k * 1.45, 7), (-7 + k * 1.45, 7.9), (-6 + k * 1.45, 7.9), (-6 + k * 1.45, 7)], STONE)
    cut([(-7 + k * 1.45, 7.9), (-6.5 + k * 1.45, 8.1), (-6 + k * 1.45, 7.9)], "#ffffff", 1)
cut([(7, -0.6), (7, 0), (15, 0), (15, -0.6)], STONE)
add(f'<path d="M{cx+0.1*K} {base}L{cx+7*K} {base}" stroke="#7b5a38" stroke-width="12"/>')
add(f'<path d="M{cx} {base}L{cx+0.9*K} {base-6.9*K}" stroke="#7b5a38" stroke-width="12" opacity="0.5"/>')
add(f'<path d="M{cx+7*K} {base-6}A{7*K} {7*K} 0 0 0 {cx+1.1*K} {base-6.8*K}" fill="none" stroke="#b8321e" stroke-width="3" stroke-dasharray="9 7"/>')
add(f'<path d="M{cx} {base-6*K}L{cx+6.7*K} {base-4}" stroke="#1d1a16" stroke-width="3" stroke-dasharray="7 4"/>')
words(cx + 5.7 * K, base - 5 * K, "cae por su peso, frenado por las cadenas,", 18, fill="#b8321e")
words(cx + 5.7 * K, base - 5 * K + 24, "golpea la calzada y rebota", 18, fill="#b8321e")
words(cx + 8.2 * K, base - 0.6 * K, "calzada de piedra", 18)
words(cx - 3.5 * K, base - 3.4 * K, "casa de la puerta", 18, True, anchor="middle")
words(cx + 3.5 * K, base + 48, "7 m sobre el río", 17, fill="#e9edf0", anchor="middle")

cx = 1880
words(1760, TOP + H + 50, "La gente está así", 27, True)
for k, row in enumerate(["Semanas sin sol, con hambre, amontonados", "y con demonios del otro lado del agua.", "Pasan casi todo el día sentados contra la", "piedra, cerca del fuego. Se levantan a rezar,", "dan una vuelta y vuelven. Al fuerte lo salva", "el río, y también los encierra."]):
    words(1760, TOP + H + 92 + k * 30, row, 20)
add('</svg>')
OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
print(OUT)
