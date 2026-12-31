# Demons Must Die: wiki de la campaña

Sitio estático con todo lo que se hace y se dice en las 12 misiones y los 3 desvíos de **Demons Must Die** (año 1213): guía paso a paso, recorridos, decisiones, diálogos en español e inglés, acciones, personajes, enemigos, lugares, planos, campamentos y assets. Manda el juego: si la wiki y el juego no coinciden, está mal la wiki.

## Cómo se actualiza la wiki cuando cambia una quest

1. Poné `demons-must-die` en el commit que querés contar.
2. `node scripts/wiki.mjs ../demons-must-die` lee las quests, los diálogos y el mapa del juego y escribe `data/wiki.json`, que no se edita a mano.
3. Si falta un texto en `data/guides.json`, o sobra uno, el script lo dice y no escribe nada. Si cambió una etapa, la nombra para que revises su guía.
4. Las guías, los consejos y los nombres en español se escriben a mano en `data/guides.json`. Revisalos contra el juego: el script sabe si están, no si son ciertos.

`wiki.js` arma las páginas y el buscador; `app.js` lleva la navegación, los planos, los campamentos y los assets.

## Diseño original

Cada misión guarda, plegado al final, el borrador con el que se diseñó: descripciones, mecánicas, notas de *Historia base*, planos SVG interactivos (25 de locaciones + 8 del mapa del mundo), inventario de assets existentes en `manifest.json` vs. faltantes, fichas de NPCs, objetos interactuables y eventos del patrón Observer.

## Cómo se hidrata el diseño original

1. Actualizá las fuentes (borradores de misiones, SVGs, `bot-specs.json`, `manifest.json` o `journey.json`).
2. Ejecutá el script de hidratación:
   ```bash
   python3 scripts/hydrate.py --source /ruta/a/fuentes --out .
   ```
   Esto regenera `data/missions.json` (con nuevo `updatedAt`) y sincroniza `svgs/`.
3. Hacé `git add . && git commit -m "hydrate: ..." && git push`.
   La página en GitHub Pages lee `./data/missions.json?t=...` en tiempo de ejecución y refleja los cambios automáticamente.

## Nombres de lugares

Los nombres se muestran en español y son los del juego (`src/content/scenarios` de `demons-must-die`). Los datos guardan el id en inglés; `PLACE_NAMES` en `app.js` dice cómo se llama cada región y cada barrera.

## Misión 01: el fuerte y el salón

Canónico: el fuerte y el salón de alistamiento que están en el juego. Los planos y la lista de props de la misión 01 siguen al juego, no al revés. `hydrate.py` no los conoce: si lo corrés, volvé a poner los `svgs` de la misión 01.

- `python3 scripts/fort_plan.py` dibuja el fuerte en su isla.
- `python3 scripts/mission_01_plans.py <carpeta de demons-must-die>` dibuja el salón por dentro y el camino de salida desde los datos del juego.

## Campamentos

La vista `#campamentos` lee `data/camps.json` (brief, referencias, refugios, auditoría de assets) y `data/camps-layouts.json` (los diez planos, en metros, con la cruz en `(0, 0)`). No pasa por `hydrate.py`.

1. Editá los planos en `scripts/camps_layouts.py`.
2. `python3 scripts/camps_check.py` prueba distancias, llegada a cada puesto, perímetro cerrado y camas.
3. `python3 scripts/camps_draw.py` vuelve a escribir `svgs/campamentos/` y `data/camps-layouts.json`. No escribe nada si un plano no pasa.

`scripts/camps_footprints.json` copia lo que ocupa cada prop en `tools/scenarios/footprints.json` de `demons-must-die`.
