# Demons Must Die — Atlas de Campaña (12 Misiones)

Sitio estático e hidratable con el diseño vivo de las 12 misiones de campaña de **Demons Must Die** (año 1213): descripciones, mecánicas, notas de *Historia base*, planos SVG interactivos (25 de locaciones + 8 del mapa del mundo), inventario de assets existentes en `manifest.json` vs. faltantes, fichas de NPCs, objetos interactuables y eventos del patrón Observer.

## Cómo se hidrata ante cambios

1. Actualizá las fuentes (borradores de misiones, SVGs, `bot-specs.json`, `manifest.json` o `journey.json`).
2. Ejecutá el script de hidratación:
   ```bash
   python3 scripts/hydrate.py --source /ruta/a/fuentes --out .
   ```
   Esto regenera `data/missions.json` (con nuevo `updatedAt`) y sincroniza `svgs/`.
3. Hacé `git add . && git commit -m "hydrate: ..." && git push`.
   La página en GitHub Pages lee `./data/missions.json?t=...` en tiempo de ejecución y refleja los cambios automáticamente.

## Campamentos

La vista `#campamentos` lee `data/camps.json` (brief, referencias, refugios, auditoría de assets) y `data/camps-layouts.json` (los diez planos, en metros, con la cruz en `(0, 0)`). No pasa por `hydrate.py`.

1. Editá los planos en `scripts/camps_layouts.py`.
2. `python3 scripts/camps_check.py` prueba distancias, llegada a cada puesto, perímetro cerrado y camas.
3. `python3 scripts/camps_draw.py` vuelve a escribir `svgs/campamentos/` y `data/camps-layouts.json`. No escribe nada si un plano no pasa.

`scripts/camps_footprints.json` copia lo que ocupa cada prop en `tools/scenarios/footprints.json` de `demons-must-die`.
