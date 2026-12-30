#!/usr/bin/env python3
"""
Hydrate the Demons Must Die 12-mission campaign static site.

Reads bot-specs.json, manifest.json, journey.json, mission markdown drafts,
and location/world-map SVGs from a source directory (default: /workspace/campaign-hub-src)
and outputs:
  - data/missions.json
  - svgs/mapa/*.svg
  - svgs/mision-XX/*.svg

Re-run whenever missions, specs, assets, or SVGs change, then commit & push.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
from pathlib import Path
from typing import Any

CLOUDINARY_STILLS = {
    "01": "https://res.cloudinary.com/igniukas/image/upload/v1798319972/public-assets/references/campana-quests/mision-01.jpg",
    "02": "https://res.cloudinary.com/igniukas/image/upload/v1798319974/public-assets/references/campana-quests/mision-02.jpg",
    "03": "https://res.cloudinary.com/igniukas/image/upload/v1798319975/public-assets/references/campana-quests/mision-03.jpg",
    "04": "https://res.cloudinary.com/igniukas/image/upload/v1798319976/public-assets/references/campana-quests/mision-04.jpg",
    "05": "https://res.cloudinary.com/igniukas/image/upload/v1798319977/public-assets/references/campana-quests/mision-05.jpg",
    "06": "https://res.cloudinary.com/igniukas/image/upload/v1798319978/public-assets/references/campana-quests/mision-06.jpg",
    "07": "https://res.cloudinary.com/igniukas/image/upload/v1798319979/public-assets/references/campana-quests/mision-07.jpg",
    "08": "https://res.cloudinary.com/igniukas/image/upload/v1798319980/public-assets/references/campana-quests/mision-08.jpg",
    "09": "https://res.cloudinary.com/igniukas/image/upload/v1798319981/public-assets/references/campana-quests/mision-09.jpg",
    "10": "https://res.cloudinary.com/igniukas/image/upload/v1798319982/public-assets/references/campana-quests/mision-10.jpg",
    "11": "https://res.cloudinary.com/igniukas/image/upload/v1798319983/public-assets/references/campana-quests/mision-11.jpg",
    "12": "https://res.cloudinary.com/igniukas/image/upload/v1798319984/public-assets/references/campana-quests/mision-12.jpg",
}

LINEAR_PROJECTS = {f"{i:02d}": f"P-ARP-{76 + i}" for i in range(1, 13)}

CURATED_EXISTING_ASSETS: dict[str, list[str]] = {
    "01": ["props.fort-gate", "props.courtyard-cross", "props.hall-door", "props.crate", "props.paper-sheet", "props.broken-cart"],
    "02": ["props.dead-body-prop", "props.bone-pile", "props.broken-cart", "props.fallen-dead", "props.shrouded-corpses"],
    "03": ["props.cursed-tower", "props.latrine", "props.jaeger-rifle", "props.arquebus", "props.powder-horn", "props.dead-body-prop"],
    "04": ["props.cliff-edge", "props.plank-stack", "props.wooden-fence", "props.wooden-fence-broken", "props.bronze-bell"],
    "05": ["props.water-mill", "props.mill-gate", "props.high-walkway", "props.burlap-sacks", "props.dead-body-prop", "props.old-pike"],
    "06": ["props.cannon-barrel", "props.cannon-carriage", "props.cannon-axle", "props.powder-keg", "props.impaled-dead", "props.impaled-dead-b", "props.carpenter-tools"],
    "07": ["props.plaza-post", "props.dead-body-prop", "props.standing-torch", "props.paper-sheet", "props.wayside-shrine"],
    "08": ["props.saint-lorenzo-ossuary", "props.broken-cart", "props.clay-jug", "props.ossuary-niche", "props.bone-pile", "props.standing-torch"],
    "09": ["props.adobe-wall", "props.broken-brick-wall", "props.fort-gate", "props.broken-bed", "props.salt-tub", "props.jar-shelf", "props.stretcher", "props.wall-torch", "props.iron-key"],
    "10": ["props.broken-cart", "props.broken-cartwheel", "props.loose-rocks", "props.sharpened-stakes", "props.courtyard-cross"],
    "11": ["props.stone-viaduct", "props.stone-viaduct-ruin", "props.powder-keg", "props.plank-stack", "props.cut-logs"],
    "12": ["props.beheaded-church", "props.church-pew", "props.church-pew-broken", "props.bronze-bell", "props.bronze-building", "props.broken-cartwheel", "props.cask"],
}

CURATED_MISSING_ASSETS: dict[str, list[dict[str, str]]] = {
    "01": [
        {"name": "Hoja abatible para portón oeste del fuerte", "note": "Falta asset nuevo de puerta con hoja para cerrar/abrir el portón oeste de first-fort.", "priority": "alta"},
        {"name": "Farol de cadera (pendiente canon)", "note": "Mencionado en el borrador; sin asset propio ni issue asignado todavía.", "priority": "media"},
    ],
    "02": [
        {"name": "Carro entero y empujable de Ezequiel", "note": "Prioritario: hoy solo existe props.broken-cart como provisorio.", "priority": "alta"},
    ],
    "03": [
        {"name": "Variante visual de la cúspide/mirador de la torre", "note": "ARP-766 resuelve la cúspide como otro punto del mapa con fundido.", "priority": "media"},
    ],
    "04": [
        {"name": "Prop de corral con tranca móvil", "note": "El corral está armado con cercas; falta compuerta interactuable para soltar la manada.", "priority": "media"},
    ],
    "05": [
        {"name": "props.mill-gate-open (compuerta abierta)", "note": "Falta estado abierto de la compuerta de la presa / molino (hoy existe props.mill-gate).", "priority": "alta"},
        {"name": "Palanca / mecanismo de compuerta interactuable", "note": "Para accionar la inundación desde la pasarela alta o la presa.", "priority": "media"},
    ],
    "06": [
        {"name": "Cañón ensamblado completo (estado final)", "note": "Existen piezas separadas (barrel, carriage, axle); falta variante ensamblada disparable.", "priority": "media"},
    ],
    "07": [
        {"name": "Cadenas interactuables para el poste de Valdelodo", "note": "Prioritario: props.plaza-post existe pero sin cadenas/grilletes rompibles.", "priority": "alta"},
    ],
    "08": [
        {"name": "Tinajas rompibles con aceite/luz y pasillos de osario", "note": "Definir en ARP-770 si los pasillos internos son sin techo o stage cerrado aparte.", "priority": "media"},
    ],
    "09": [
        {"name": "Exterior del Lazareto con muro ciego (ARP-808)", "note": "Prioritario: el prop lazaretto viejo no cumple el muro ciego de ARP-808.", "priority": "alta"},
        {"name": "Stage interior cerrado del Lazareto (ARP-809)", "note": "Prioritario: único escenario interior de campaña; usa kit dungeon-* + salt-tub + broken-bed.", "priority": "alta"},
    ],
    "10": [
        {"name": "Cruz grande de roble cargable", "note": "Prioritario: props.courtyard-cross es fija; falta versión cargable por relevos en la cuesta.", "priority": "alta"},
    ],
    "11": [
        {"name": "Mecha encendible / reguero de pólvora", "note": "Falta prop/efecto de mecha progresiva para el viaducto y los puntales debilitables.", "priority": "alta"},
        {"name": "Puntales de madera destructibles", "note": "Para apuntalar o colapsar los arcos del viaducto.", "priority": "media"},
    ],
    "12": [
        {"name": "Soga y polea para la campana de bronce", "note": "Prioritario: falta sistema interactuable de soga/polea para soltar la campana en la iglesia decapitada.", "priority": "alta"},
        {"name": "Vidrieras rotas / altar interactuable con reliquias", "note": "Para la secuencia final y el cierre del capítulo.", "priority": "media"},
    ],
}

PRIMARY_MD_SOURCES: dict[str, list[str]] = {
    "01": ["mision-01/fichas-y-logica-linear.md"],
    "02": ["mision-02/linear-fichas-y-mecanicas.md", "mision-02/partes/04-logica.md"],
    "03": ["mision-03/publish/fichas.md", "mision-03/publish/logica.md"],
    "04": ["mision-04/linear-fichas-y-logica-borrador.md"],
    "05": ["mision-05/linear-specs/01-fichas-npcs.md", "mision-05/linear-specs/02-fichas-interactuables.md"],
    "06": ["mision-06/linear-specs/01-fichas-npcs.md", "mision-06/linear-specs/02-fichas-interactuables.md", "mision-06/linear-specs/00-plan-linear.md"],
    "07": ["mision-07/linear-fichas-y-logica.md"],
    "08": ["mision-08/fichas-npcs.md", "mision-08/fichas-interactuables.md"],
    "09": ["mision-09/linear-design-specs.md"],
    "10": ["mision-10/linear-specs/01-fichas-npcs.md", "mision-10/linear-specs/02-fichas-interactuables.md", "mision-10/linear-specs/03-logica-observer-mermaid.md"],
    "11": ["mision-11/fichas-y-logica-mision-11.md"],
    "12": ["mision-12-src/borrador.md"],
}

WORLD_MAP_LABELS = {
    "mapa-del-juego.svg": ("Mapa General del Mundo Abierto", "Plano completo 1400 × 820 m con las 15 regiones y el recorrido de las 12 misiones."),
    "fragmento-01-norte-capitulos-4-5.svg": ("Fragmento 01 · Norte (Capítulos 4–5)", "Sector norte: Lazareto, Osario y accesos superiores."),
    "fragmento-02-zona-maderera.svg": ("Fragmento 02 · Zona Maderera", "Bosque de tala, corral del Despeñadero y Valle de Maderópolis."),
    "fragmento-03-torre-maldita-y-cementerio.svg": ("Fragmento 03 · Torre Maldita y Cementerio", "Camino de cruces, Torre Maldita y cementerio viejo."),
    "fragmento-04-fuerte-inicial-y-entorno.svg": ("Fragmento 04 · Fuerte Inicial y Entorno", "Fuerte de alistamiento, muelle, puente levadizo y cercanías."),
    "fragmento-05-este-hacia-iglesia-decapitada.svg": ("Fragmento 05 · Este hacia la Iglesia Decapitada", "Cuesta del Calvario, Viaducto de Piedra y Cumbre."),
    "fragmento-06-bosque-de-recoleccion.svg": ("Fragmento 06 · Bosque de Recolección", "Claro de cuerpos, empalados y camino hacia el río."),
    "fragmento-07-leyenda.svg": ("Fragmento 07 · Leyenda del Mapa", "Referencias, convenciones topográficas y símbolos del plano."),
}


def clean_md_line(text: str) -> str:
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def nice_svg_label(rel_path: str) -> tuple[str, str, int]:
    name = os.path.basename(rel_path)
    stem = name.replace(".svg", "")
    lower = rel_path.lower()
    if "/audit/" in lower or "/work/" in lower or "draft-check" in lower:
        kind = "referencia"
        prio = 2
    elif "interior" in stem or "bodega" in stem or "estribos" in stem:
        kind = "interior"
        prio = 1
    elif "corte" in stem:
        kind = "corte"
        prio = 1
    else:
        kind = "exterior"
        prio = 0
    label = stem.replace("-", " ").replace("_", " ").strip().capitalize()
    replacements = {
        "mision 02": "Misión 02",
        "el despenadero": "El Despeñadero",
        "osario san lorenzo": "Osario de San Lorenzo",
        "iglesia decapitada": "Iglesia Decapitada",
        "cuesta del calvario": "Cuesta del Calvario",
        "maderopolis": "Maderópolis",
        "valdelodo": "Valdelodo",
        "lazareto": "Lazareto",
        "viaducto": "Viaducto",
        "estribos": "Estribos",
        "molino": "Molino",
        "vado y molino": "Vado y Molino",
        "torre": "Torre Maldita",
        "repo enlistment plan": "Referencia repo (Enlistment)",
        "ow crop": "Recorte open-world",
        "ow plan": "Planta open-world",
        "ow wide": "Vista amplia open-world",
        "draft check": "Borrador de verificación",
    }
    low_label = label.lower()
    for k, v in replacements.items():
        if low_label.startswith(k):
            label = v + label[len(k):]
            break
    return label, kind, prio


def parse_bot_spec(spec: dict[str, str]) -> dict[str, Any]:
    raw_name = spec["name"]
    m_title = re.match(r"Misión\s+(\d+)\s+[—-]\s+(.+)", raw_name)
    num = m_title.group(1).zfill(2) if m_title else "00"
    title = m_title.group(2).strip() if m_title else raw_name

    desc = spec["description"]
    idx_det = desc.find("Detalle de la misión")
    body = desc[idx_det:] if idx_det != -1 else desc

    idx_hist = body.find("Contraste con la historia")
    if idx_hist != -1:
        detail_part = body[:idx_hist].strip()
        historia_part = body[idx_hist:].split("\n", 1)[-1].strip()
    else:
        detail_part = body.strip()
        historia_part = ""

    act = ""
    subtitle = ""
    biblical_ref = ""
    core_mechanic = ""
    challenge_type = ""
    premise = ""
    structure_lines: list[str] = []
    rambo_trap = ""
    knowledge_checks: list[str] = []
    dialogue_lines: list[str] = []

    section = "header"
    for line in detail_part.splitlines():
        s = line.strip()
        if not s or s.startswith("Detalle de la misión"):
            continue
        if s.startswith("Acto "):
            parts = s.split("Subtítulo:")
            act = parts[0].strip().rstrip(".")
            if len(parts) > 1:
                subtitle = parts[1].strip().rstrip(".")
            continue
        if s.startswith("Referencia bíblica:") or s.startswith("Referencia:"):
            biblical_ref = s.split(":", 1)[1].strip()
            continue
        if s.startswith("Mecánica nueva"):
            m_tipo = re.split(r"Tipo de reto:", s)
            core_mechanic = re.sub(r"^Mecánica nueva[^:]*:\s*", "", m_tipo[0]).strip().rstrip(".")
            if len(m_tipo) > 1:
                rest = m_tipo[1].strip()
                if "Referencia:" in rest:
                    c_part, r_part = rest.split("Referencia:", 1)
                    challenge_type = c_part.strip().rstrip(".")
                    if not biblical_ref:
                        biblical_ref = r_part.strip().rstrip(".")
                else:
                    challenge_type = rest.rstrip(".")
            continue
        if s.startswith("- Premisa:"):
            section = "premise"
            premise = s[len("- Premisa:"):].strip()
            continue
        if s.startswith("- Estructura jugable"):
            section = "structure"
            continue
        if s.startswith('- Trampa "Rambo":') or s.startswith("- Trampa Rambo:"):
            section = "rambo"
            rambo_trap = s.split(":", 1)[1].strip()
            continue
        if s.startswith("- Knowledge checks"):
            section = "kc"
            continue
        if s.startswith("- Escena / Diálogo") or s.startswith("- Diálogo"):
            section = "dialogue"
            continue

        if section == "premise":
            premise += " " + s
        elif section == "structure":
            structure_lines.append(re.sub(r"^[-*•]\s*", "", s))
        elif section == "rambo":
            rambo_trap += " " + s
        elif section == "kc":
            knowledge_checks.append(re.sub(r"^\d+\.\s*|^[-*•]\s*", "", s))
        elif section == "dialogue":
            dialogue_lines.append(s)

    return {
        "number": num,
        "title": title,
        "subtitle": subtitle,
        "act": act,
        "biblicalRef": biblical_ref,
        "coreMechanic": core_mechanic,
        "challengeType": challenge_type,
        "premise": premise.strip(),
        "structure": structure_lines,
        "ramboTrap": rambo_trap.strip(),
        "knowledgeChecks": knowledge_checks,
        "dialogueSnippet": "\n".join(dialogue_lines).strip(),
        "historiaBaseNotes": historia_part.strip(),
    }


def extract_markdown_intel(
    md_paths: list[Path], manifest_keys: set[str]
) -> dict[str, Any]:
    existing_assets: set[str] = set()
    npcs: list[dict[str, str]] = []
    interactables: list[dict[str, str]] = []
    observer_events: list[str] = []
    observer_stages: list[str] = []
    seen_npc_names: set[str] = set()
    seen_int_names: set[str] = set()
    seen_events: set[str] = set()

    asset_re = re.compile(r"\b(?:props|models|textures|audio|particles|flipbooks|luts)\.[a-z0-9][a-z0-9_-]*", re.I)
    event_re = re.compile(r"`([a-z]+\.[a-z][a-z0-9_.-]*)`")

    for p in md_paths:
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        fname = p.name.lower()

        for m in asset_re.findall(text):
            low = m.lower()
            if low in manifest_keys:
                existing_assets.add(low)

        for ev in event_re.findall(text):
            if ev in manifest_keys or ev.startswith(("props.", "models.", "textures.", "audio.", "flipbooks.", "luts.")):
                continue
            if any(ev.endswith(ext) for ext in (".md", ".json", ".ts", ".svg", ".glb", ".png", ".jpg")):
                continue
            if len(ev) <= 45 and ev not in seen_events:
                seen_events.add(ev)
                observer_events.append(ev)

        lines = text.splitlines()
        mode = "unknown"
        if "npc" in fname:
            mode = "npcs"
        elif "interactuable" in fname:
            mode = "interactables"
        elif "logica" in fname or "observer" in fname:
            mode = "logic"

        current_item: dict[str, Any] | None = None

        def flush_item() -> None:
            nonlocal current_item
            if not current_item:
                return
            kind = current_item["kind"]
            name = clean_md_line(current_item["name"])
            body_lines = [clean_md_line(x) for x in current_item["lines"] if clean_md_line(x)]
            summary = " · ".join(body_lines[:3])[:320]
            if kind == "npc" and name and name.lower() not in seen_npc_names:
                if not any(skip in name.lower() for skip in ("fuente", "reglas", "índice", "indice", "diferencia", "plan", "hallazgo", "objetivo", "criterio", "convencion", "issue", "metadato")):
                    seen_npc_names.add(name.lower())
                    npcs.append({"name": name, "summary": summary or "Personaje / NPC documentado en borrador."})
            elif kind == "interactable" and name and name.lower() not in seen_int_names:
                if not any(skip in name.lower() for skip in ("fuente", "reglas", "índice", "indice", "diferencia", "plan", "resumen", "tabla", "asset", "issue")):
                    seen_int_names.add(name.lower())
                    block_text = " ".join(current_item["lines"])
                    found_a = next((a.lower() for a in asset_re.findall(block_text) if a.lower() in manifest_keys), "")
                    interactables.append({"name": name, "assetId": found_a, "summary": summary or "Objeto interactuable documentado en borrador."})
            current_item = None

        for line in lines:
            s = line.strip()
            h_match = re.match(r"^(#{2,4})\s+(.+)$", s)
            if h_match:
                level = len(h_match.group(1))
                heading = h_match.group(2).strip()
                low_h = heading.lower()

                if level <= 2:
                    if low_h == "fichas" or ("ficha" in low_h and ("npc" in low_h or "personaje" in low_h)) or low_h.startswith("n1"):
                        flush_item()
                        mode = "npcs"
                        continue
                    if ("ficha" in low_h and "interactuable" in low_h) or ("objeto" in low_h and "interactuable" in low_h) or low_h.startswith("n2"):
                        flush_item()
                        mode = "interactables"
                        continue
                    if "lógica" in low_h or "logica" in low_h or "observer" in low_h or "diagrama" in low_h or low_h.startswith("n3"):
                        flush_item()
                        mode = "logic"
                        continue

                if mode == "npcs" and (level == 3 or (level == 2 and ("ficha" in low_h or re.match(r"^\d+\.", heading)))):
                    flush_item()
                    clean_name = re.sub(r"^(?:Ficha\s+\d+\s*[—:-]\s*|\d+(?:\.\d+)?\.?\s+)", "", heading).strip()
                    current_item = {"kind": "npc", "name": clean_name, "lines": []}
                    continue
                if mode == "interactables" and (level == 3 or (level == 2 and ("ficha" in low_h or re.match(r"^(?:\d+\.|I-?\d+\b)", heading)))):
                    flush_item()
                    clean_name = re.sub(r"^(?:Ficha\s+\d+\s*[—:-]\s*|\d+(?:\.\d+)?\.?\s+|Objeto\s+\d+\s*[—:-]\s*|I-?\d+\s*[—:·-]\s*)", "", heading).strip()
                    current_item = {"kind": "interactable", "name": clean_name, "lines": []}
                    continue
                if mode == "logic" and ("tramo" in low_h or "etapa" in low_h or "fase" in low_h):
                    flush_item()
                    st = clean_md_line(heading)
                    if st not in observer_stages and len(observer_stages) < 12:
                        observer_stages.append(st)
                    continue
                flush_item()
            elif mode == "interactables" and current_item is None and s.startswith("|") and not s.startswith("|---") and not s.startswith("| ---") and not any(hdr in s.lower() for hdr in ("| objeto", "| id ", "| nombre", "| interactuable", "| #")):
                cols = [clean_md_line(c) for c in s.strip("|").split("|")]
                if len(cols) >= 2 and cols[0] and len(cols[0]) < 80:
                    iname = cols[1] if re.match(r"^(?:I-?\d+|#?\d+|O\d+)$", cols[0]) and len(cols) > 1 else cols[0]
                    if iname and iname.lower() not in seen_int_names and not iname.startswith("---"):
                        seen_int_names.add(iname.lower())
                        found_a = next((a.lower() for a in asset_re.findall(s) if a.lower() in manifest_keys), "")
                        rest = " · ".join(c for c in cols[1:] if c and c != iname)[:300]
                        interactables.append({"name": iname, "assetId": found_a, "summary": rest or "Objeto interactuable."})
            elif current_item is not None and s and not s.startswith("```") and not s.startswith("|---"):
                if s.startswith(("- ", "* ", "• ")) or ":" in s[:40]:
                    current_item["lines"].append(s.lstrip("-*• "))
        flush_item()

    return {
        "existingAssets": sorted(existing_assets),
        "npcs": npcs[:18],
        "interactables": interactables[:24],
        "observerEvents": observer_events[:28],
        "observerStages": observer_stages[:10],
    }


def hydrate(source_dir: Path, out_dir: Path) -> dict[str, Any]:
    specs_path = source_dir / "campaign-quest-bots" / "bot-specs.json"
    manifest_path = source_dir / "qb3-map-audit" / "src__content__assets__manifest.json"
    journey_path = source_dir / "qb3-map-audit" / "src__content__scenarios__open-world__journey.json"

    specs = json.loads(specs_path.read_text(encoding="utf-8"))
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    journey = json.loads(journey_path.read_text(encoding="utf-8"))
    manifest_keys = set(manifest.keys())
    journey_by_id = {c["id"]: c for c in journey.get("chapters", [])}

    svgs_out = out_dir / "svgs"
    if svgs_out.exists():
        for folder in svgs_out.iterdir():
            if folder.name != "campamentos":
                shutil.rmtree(folder)
    (svgs_out / "mapa").mkdir(parents=True, exist_ok=True)

    world_map_svgs: list[dict[str, Any]] = []
    main_map_svg: dict[str, Any] = {}
    mapa_src = source_dir / "mapa"
    for svg_file in sorted(mapa_src.rglob("*.svg")):
        dest = svgs_out / "mapa" / svg_file.name
        shutil.copy2(svg_file, dest)
        label, desc = WORLD_MAP_LABELS.get(svg_file.name, (svg_file.stem, ""))
        entry = {
            "id": svg_file.stem,
            "label": label,
            "description": desc,
            "path": f"./svgs/mapa/{svg_file.name}",
            "sizeKb": round(svg_file.stat().st_size / 1024, 1),
        }
        if svg_file.name == "mapa-del-juego.svg":
            main_map_svg = entry
        else:
            world_map_svgs.append(entry)

    missions: list[dict[str, Any]] = []
    for idx, spec in enumerate(specs, start=1):
        parsed = parse_bot_spec(spec)
        num = parsed["number"]
        chapter = 1 if idx <= 4 else (2 if idx <= 8 else 3)

        if num == "09":
            classification = "Mixto (Campo abierto + Campo cerrado)"
            classification_tags = ["Campo abierto", "Campo cerrado", "Mixto"]
            classification_note = "Exterior en mundo abierto (ARP-808) + interior en stage cerrado propio (ARP-809)."
        elif num == "08":
            classification = "Campo abierto"
            classification_tags = ["Campo abierto"]
            classification_note = "En mundo abierto; pendiente ARP-770 para definir si los pasillos internos son sin techo o un stage cerrado aparte."
        elif num == "03":
            classification = "Campo abierto"
            classification_tags = ["Campo abierto"]
            classification_note = "Se juega en mundo abierto; la cúspide de la torre es otro punto del mapa con fundido (ARP-766)."
        else:
            classification = "Campo abierto"
            classification_tags = ["Campo abierto"]
            classification_note = "Se juega íntegramente en el mapa de mundo abierto."

        m_svg_dir = svgs_out / f"mision-{num}"
        m_svg_dir.mkdir(parents=True, exist_ok=True)
        m_src_dir = source_dir / f"mision-{num}"
        m_svgs: list[dict[str, Any]] = []
        if m_src_dir.exists():
            raw_svgs = sorted(m_src_dir.rglob("*.svg"))
            for svg_file in raw_svgs:
                rel_from_src = svg_file.relative_to(source_dir).as_posix()
                sub_rel = svg_file.relative_to(m_src_dir).as_posix()
                safe_name = sub_rel.replace("/", "__")
                dest = m_svg_dir / safe_name
                shutil.copy2(svg_file, dest)
                label, kind, prio = nice_svg_label(rel_from_src)
                m_svgs.append({
                    "id": safe_name.replace(".svg", ""),
                    "label": label,
                    "kind": kind,
                    "priority": prio,
                    "path": f"./svgs/mision-{num}/{safe_name}",
                    "sizeKb": round(svg_file.stat().st_size / 1024, 1),
                })
            m_svgs.sort(key=lambda x: (x["priority"], x["label"]))

        md_files = [source_dir / rel for rel in PRIMARY_MD_SOURCES.get(num, [])]
        intel = extract_markdown_intel(md_files, manifest_keys)

        combined_existing = set(intel["existingAssets"])
        for a in CURATED_EXISTING_ASSETS.get(num, []):
            if a in manifest_keys:
                combined_existing.add(a)

        assets_existing = [
            {"id": aid, "category": aid.split(".")[0]}
            for aid in sorted(combined_existing)
        ]
        assets_missing = CURATED_MISSING_ASSETS.get(num, [])

        j_info = journey_by_id.get(num, {})
        regions = j_info.get("lands", [])
        opens = j_info.get("opens", [])

        missions.append({
            "index": idx,
            "number": num,
            "title": parsed["title"],
            "subtitle": parsed["subtitle"],
            "chapter": chapter,
            "chapterLabel": f"Capítulo {chapter}",
            "act": parsed["act"],
            "biblicalRef": parsed["biblicalRef"],
            "classification": classification,
            "classificationTags": classification_tags,
            "classificationNote": classification_note,
            "region": ", ".join(regions) if regions else "",
            "regions": regions,
            "opens": opens,
            "linearProjectId": LINEAR_PROJECTS[num],
            "linearProjectName": f"Quest {num} · {parsed['title']}",
            "stillUrl": CLOUDINARY_STILLS[num],
            "description": parsed["premise"],
            "playableStructure": parsed["structure"],
            "coreMechanic": parsed["coreMechanic"],
            "challengeType": parsed["challengeType"],
            "knowledgeChecks": parsed["knowledgeChecks"],
            "ramboTrap": parsed["ramboTrap"],
            "dialogueSnippet": parsed["dialogueSnippet"],
            "historiaBaseNotes": parsed["historiaBaseNotes"],
            "svgs": m_svgs,
            "assetsExisting": assets_existing,
            "assetsMissing": assets_missing,
            "npcs": intel["npcs"],
            "interactables": intel["interactables"],
            "observerNotes": {
                "events": intel["observerEvents"],
                "stages": intel["observerStages"],
                "sourceFiles": PRIMARY_MD_SOURCES.get(num, []),
            },
        })

    tz_ar = dt.timezone(dt.timedelta(hours=-3))
    now = dt.datetime.now(tz_ar)

    payload = {
        "version": "1.0.0",
        "updatedAt": now.isoformat(timespec="seconds"),
        "updatedAtLabel": now.strftime("%d/%m/%Y %H:%M (UTC-3)"),
        "campaign": {
            "title": "Demons Must Die — Campaña de 12 Misiones",
            "subtitle": "Atlas vivo de locaciones, assets, fichas de diseño y lógica Observer",
            "year": 1213,
            "linearWorkspace": "arpgboliviano",
            "repo": "IgnacioBarocchi/demons-must-die",
            "totalManifestAssets": len(manifest_keys),
            "totalMissionSvgs": sum(len(m["svgs"]) for m in missions),
            "totalWorldMapSvgs": (1 if main_map_svg else 0) + len(world_map_svgs),
        },
        "worldMap": {
            "mainSvg": main_map_svg,
            "fragments": world_map_svgs,
            "journey": journey,
        },
        "missions": missions,
    }

    data_out = out_dir / "data"
    data_out.mkdir(parents=True, exist_ok=True)
    (data_out / "missions.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Hydrate Demons Must Die campaign hub data & SVGs.")
    parser.add_argument("--source", type=Path, default=Path("/workspace/campaign-hub-src"), help="Unpacked source directory")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent.parent, help="Site root output directory")
    args = parser.parse_args()
    payload = hydrate(args.source, args.out)
    print(f"Hydrated {len(payload['missions'])} missions -> {args.out / 'data' / 'missions.json'}")
    print(f"Mission SVGs: {payload['campaign']['totalMissionSvgs']} | World Map SVGs: {payload['campaign']['totalWorldMapSvgs']}")
    for m in payload["missions"]:
        print(
            f"  M{m['number']} {m['title'][:28]:28s} | SVGs:{len(m['svgs']):2d} | "
            f"Assets:{len(m['assetsExisting']):2d} ok / {len(m['assetsMissing']):2d} miss | "
            f"NPCs:{len(m['npcs']):2d} | Int:{len(m['interactables']):2d} | Ev:{len(m['observerNotes']['events']):2d}"
        )


if __name__ == "__main__":
    main()
