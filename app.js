import { createWiki, esc, hashOf } from "./wiki.js";

const state = {
  data: null,
  camps: null,
  wiki: null,
  page: "inicio",
  quest: null,
  anchor: null,
  search: "",
  assetViewFilter: "all", // "all" | "missing" | "existing"
};

const PLACE_NAMES = {
  "first-fort": "Fuerte inicial",
  "gathering-forest": "Bosque de recolección",
  "cursed-tower": "Torre maldita y cementerio",
  "logging-forest": "Bosque de tala",
  "mill-bank": "Ribera del molino",
  "timber-valley": "Valle de Maderópolis",
  valdelodo: "Valdelodo",
  ossuary: "Osario de San Lorenzo",
  north: "El norte",
  "east-bank": "Orilla este",
  "far-bank": "La otra orilla",
  "foot-of-the-slope": "Pie de la cuesta",
  slope: "La cuesta",
  summit: "La cumbre",
  "old-bridge": "Viejo puente de piedra",
  "fort-drawbridge": "Puente levadizo",
  "first-river-crossing": "Primer cruce del río",
  "fort-west-gate": "Puerta oeste del fuerte",
  "tower-ravine": "Barranco de la torre",
  "logging-gap": "Paso del bosque de tala",
  ford: "Vado seco del río",
  "valley-north-gap": "Paso norte del valle",
  "fort-shortcut": "Atajo al fuerte",
  "mud-road": "Camino de barro",
  "ossuary-gap": "Paso del osario",
  "fort-east-gate": "Puerta este del fuerte",
  "north-shortcut": "Atajo norte",
  "slope-gorge": "Garganta de la cuesta",
  viaduct: "Viaducto de piedra",
};

const placeNames = (ids) => (ids || []).map((id) => PLACE_NAMES[id] || id).join(", ");

const els = {
  sidebar: document.getElementById("sidebar"),
  menuToggle: document.getElementById("menuToggle"),
  hydrationStamp: document.getElementById("hydrationStamp"),
  searchInput: document.getElementById("searchInput"),
  englishToggle: document.getElementById("englishToggle"),
  globalNav: document.getElementById("globalNav"),
  missionList: document.getElementById("missionList"),
  mainContent: document.getElementById("mainContent"),
};

const RESULTS_SHOWN = 60;

function renderResults() {
  const found = state.wiki.search(state.search);
  els.missionList.innerHTML = found.length
    ? `<div class="chapter-group-title" role="status">${found.length} resultado${found.length === 1 ? "" : "s"}${found.length > RESULTS_SHOWN ? `, los primeros ${RESULTS_SHOWN}` : ""}</div>${found
        .slice(0, RESULTS_SHOWN)
        .map(({ type, title, text, href }) => `<a class="result" href="${href}"><span class="result-type">${esc(type)}</span><strong>${esc(title)}</strong><span class="result-text">${esc(text)}</span></a>`)
        .join("")}`
    : '<div class="empty-state">Nada con esas palabras. Probá con menos.</div>';
}

function renderSidebar() {
  els.globalNav.querySelectorAll("a").forEach((a) => {
    const isHere = !state.quest && a.getAttribute("href") === `#${state.page}`;
    a.classList.toggle("active", isHere);
    if (isHere) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  });
  if (state.search.trim()) return renderResults();

  const link = (quest) => `<a class="mission-item ${quest === state.quest ? "active" : ""}" href="${hashOf(quest)}"><span class="mission-num">${esc(quest.number)}</span><span class="mission-item-title">${esc(quest.title)}</span></a>`;
  const chapters = new Map();
  for (const quest of state.wiki.quests) {
    const group = quest.kind === "detour" ? "Desvíos opcionales" : `Capítulo ${designOf(quest).chapter}`;
    chapters.set(group, [...(chapters.get(group) || []), quest]);
  }
  els.missionList.innerHTML = [...chapters].map(([name, quests]) => `<div class="chapter-group-title">${esc(name)}</div>${quests.map(link).join("")}`).join("");
}

const designOf = (quest) => (quest.kind === "mission" ? state.data.missions.find((m) => m.number === quest.number) : null);

function initSvgViewer(svgs, containerEl) {
  if (!svgs || !svgs.length) return;
  let activeIdx = 0;
  let scale = 1;
  let tx = 0;
  let ty = 0;
  let dragging = false;
  let startX = 0;
  let startY = 0;

  const stage = containerEl.querySelector(".svg-stage");
  const canvas = containerEl.querySelector(".svg-canvas");
  const img = containerEl.querySelector(".svg-canvas img");
  const zoomLabel = containerEl.querySelector(".zoom-readout");
  const openRaw = containerEl.querySelector(".open-raw-svg");
  const captionLabel = containerEl.querySelector(".svg-caption-text");
  const tabs = containerEl.querySelectorAll(".svg-tab");

  function applyTransform() {
    canvas.style.transform = `translate(calc(-50% + ${tx}px), calc(-50% + ${ty}px)) scale(${scale})`;
    zoomLabel.textContent = `${Math.round(scale * 100)}%`;
  }

  function selectTab(idx) {
    activeIdx = idx;
    scale = 1;
    tx = 0;
    ty = 0;
    const item = svgs[idx];
    img.src = item.path;
    img.alt = item.label;
    openRaw.href = item.path;
    captionLabel.textContent = item.description
      ? `${item.label} — ${item.description} (${item.sizeKb} KB)`
      : `${item.label} · ${item.kind || "plano"} (${item.sizeKb} KB)`;
    tabs.forEach((t, i) => t.classList.toggle("active", i === idx));
    applyTransform();
  }

  tabs.forEach((t, i) => t.addEventListener("click", () => selectTab(i)));

  containerEl.querySelector('[data-action="zoom-in"]').addEventListener("click", () => {
    scale = Math.min(6, +(scale * 1.25).toFixed(2));
    applyTransform();
  });
  containerEl.querySelector('[data-action="zoom-out"]').addEventListener("click", () => {
    scale = Math.max(0.4, +(scale / 1.25).toFixed(2));
    applyTransform();
  });
  containerEl.querySelector('[data-action="reset"]').addEventListener("click", () => {
    scale = 1;
    tx = 0;
    ty = 0;
    applyTransform();
  });

  stage.addEventListener(
    "wheel",
    (e) => {
      e.preventDefault();
      const factor = e.deltaY < 0 ? 1.12 : 1 / 1.12;
      scale = Math.min(6, Math.max(0.4, +(scale * factor).toFixed(3)));
      applyTransform();
    },
    { passive: false }
  );

  stage.addEventListener("pointerdown", (e) => {
    dragging = true;
    startX = e.clientX - tx;
    startY = e.clientY - ty;
    stage.classList.add("dragging");
    stage.setPointerCapture(e.pointerId);
  });

  stage.addEventListener("pointermove", (e) => {
    if (!dragging) return;
    tx = e.clientX - startX;
    ty = e.clientY - startY;
    applyTransform();
  });

  const endDrag = () => {
    dragging = false;
    stage.classList.remove("dragging");
  };
  stage.addEventListener("pointerup", endDrag);
  stage.addEventListener("pointercancel", endDrag);

  selectTab(activeIdx);
}

function buildSvgViewerHtml(svgs, title) {
  if (!svgs || !svgs.length) {
    return '<div class="card"><p style="color:var(--text-muted)">No hay SVGs cargados para esta vista.</p></div>';
  }
  return `
    <section class="svg-viewer-card" id="svgViewerBox">
      <div class="svg-viewer-header">
        <div class="svg-tabs">
          ${svgs
            .map(
              (s, i) => `
            <button class="svg-tab ${i === 0 ? "active" : ""}" type="button">
              ${esc(s.label)}
            </button>
          `
            )
            .join("")}
        </div>
        <div class="svg-toolbar">
          <button class="tool-btn" data-action="zoom-out" type="button" title="Alejar">−</button>
          <span class="zoom-readout">100%</span>
          <button class="tool-btn" data-action="zoom-in" type="button" title="Acercar">+</button>
          <button class="tool-btn" data-action="reset" type="button" title="Restablecer vista">Reset</button>
          <a class="tool-btn open-raw-svg" href="${esc(svgs[0].path)}" target="_blank" rel="noopener">↗ Abrir SVG</a>
        </div>
      </div>
      <div class="svg-stage" title="Arrastrá para mover, rueda del mouse para zoom">
        <div class="svg-canvas">
          <img src="${esc(svgs[0].path)}" alt="${esc(title)}" />
        </div>
      </div>
      <div class="svg-caption">
        <span class="svg-caption-text"></span>
        <span>Arrastrar: pan · Rueda: zoom</span>
      </div>
    </section>
  `;
}

function designHtml(m) {
  const linearHref = `https://linear.app/${encodeURIComponent(state.data.campaign.linearWorkspace)}/projects/all`;
  return `
    <div class="badge-row">
      <span class="badge">${esc(m.classification)}</span>
      <span class="badge">Región: ${esc(placeNames(m.regions) || "—")}</span>
      <a class="badge brass" href="${linearHref}" target="_blank" rel="noopener">Linear ${esc(m.linearProjectId)} ↗</a>
    </div>
    <div class="grid-2">
      <section class="card">
        <h3>Premisa y Estructura Jugable</h3>
        <p>${esc(m.description || "Sin premisa cargada.")}</p>
        ${
          m.playableStructure?.length
            ? `<ul class="clean-list">${m.playableStructure.map((s) => `<li>${esc(s)}</li>`).join("")}</ul>`
            : ""
        }
        ${m.dialogueSnippet ? `<div class="quote-box">${esc(m.dialogueSnippet)}</div>` : ""}
      </section>

      <section class="card">
        <h3>Mecánica, Knowledge Checks y Trampa Rambo</h3>
        ${m.coreMechanic ? `<p><strong>Mecánica central:</strong> ${esc(m.coreMechanic)}</p>` : ""}
        ${m.challengeType ? `<p><strong>Tipo de reto:</strong> ${esc(m.challengeType)}</p>` : ""}
        ${
          m.knowledgeChecks?.length
            ? `<p style="margin-top:0.6rem;"><strong>Knowledge checks:</strong></p><ol class="clean-list">${m.knowledgeChecks
                .map((k) => `<li>${esc(k)}</li>`)
                .join("")}</ol>`
            : ""
        }
        ${
          m.ramboTrap
            ? `<div class="callout rambo"><span class="callout-label">Trampa «Rambo»</span>${esc(m.ramboTrap)}</div>`
            : ""
        }
      </section>
    </div>

    <section class="card">
      <h3>Canon vigente (Historia base) y Clasificación de Escenario</h3>
      <p>${esc(m.historiaBaseNotes || "Sin notas de contraste registradas.")}</p>
      <div class="callout canon">
        <span class="callout-label">Nota de campo (${esc(m.classification)})</span>
        ${esc(m.classificationNote)}
      </div>
    </section>

    <div class="grid-2">
      <section class="card">
        <h3>Assets existentes en manifest.json <span class="badge sage">${m.assetsExisting.length}</span></h3>
        ${
          m.assetsExisting.length
            ? `<div class="chip-grid">${m.assetsExisting.map((a) => `<span class="asset-chip">${esc(a.id)}</span>`).join("")}</div>`
            : '<p style="color:var(--text-muted)">Sin assets verificados todavía.</p>'
        }
      </section>

      <section class="card">
        <h3>Assets faltantes / prioritarios <span class="badge crimson">${m.assetsMissing.length}</span></h3>
        ${
          m.assetsMissing.length
            ? `<div class="missing-list">${m.assetsMissing
                .map(
                  (a) => `
              <div class="missing-item">
                <div class="missing-item-head">
                  <span>${esc(a.name)}</span>
                  <span class="badge ${a.priority === "alta" ? "crimson" : "brass"}">Prioridad ${esc(a.priority || "media")}</span>
                </div>
                <p>${esc(a.note)}</p>
              </div>
            `
                )
                .join("")}</div>`
            : '<p style="color:var(--text-muted)">Sin faltantes críticos registrados.</p>'
        }
      </section>
    </div>

    <details class="spec-accordion">
      <summary>Fichas de Personajes y NPCs (${m.npcs.length})</summary>
      <div class="accordion-body">
        ${
          m.npcs.length
            ? `<div class="spec-cards">${m.npcs
                .map(
                  (n) => `
              <div class="spec-mini">
                <div class="spec-mini-title">${esc(n.name)}</div>
                <p class="spec-mini-desc">${esc(n.summary)}</p>
              </div>
            `
                )
                .join("")}</div>`
            : '<p style="color:var(--text-muted);margin:0;">Fichas de NPCs todavía pendientes de redacción para esta misión.</p>'
        }
      </div>
    </details>

    <details class="spec-accordion">
      <summary>Objetos Interactuables / Smart Objects (${m.interactables.length})</summary>
      <div class="accordion-body">
        ${
          m.interactables.length
            ? `<div class="spec-cards">${m.interactables
                .map(
                  (it) => `
              <div class="spec-mini">
                <div class="spec-mini-title">${esc(it.name)}</div>
                ${it.assetId ? `<div style="margin:0.2rem 0 0.35rem;"><span class="asset-chip">${esc(it.assetId)}</span></div>` : ""}
                <p class="spec-mini-desc">${esc(it.summary)}</p>
              </div>
            `
                )
                .join("")}</div>`
            : '<p style="color:var(--text-muted);margin:0;">Fichas de interactuables todavía pendientes de extracción para esta misión.</p>'
        }
      </div>
    </details>

    <details class="spec-accordion">
      <summary>Lógica Observer, Tramos y Eventos (${m.observerNotes.events.length} hechos)</summary>
      <div class="accordion-body">
        ${
          m.observerNotes.stages.length
            ? `<p style="margin-top:0;"><strong>Tramos / Etapas detectadas:</strong></p><ul class="clean-list" style="margin-bottom:0.9rem;">${m.observerNotes.stages
                .map((s) => `<li>${esc(s)}</li>`)
                .join("")}</ul>`
            : ""
        }
        ${
          m.observerNotes.events.length
            ? `<p style="margin-top:0;"><strong>Hechos / Eventos Observer referenciados:</strong></p><div class="chip-grid">${m.observerNotes.events
                .map((e) => `<span class="event-chip">${esc(e)}</span>`)
                .join("")}</div>`
            : '<p style="color:var(--text-muted);margin:0;">Eventos Observer todavía pendientes de documentación para esta misión.</p>'
        }
      </div>
    </details>
  `;
}

function renderQuestView() {
  const m = designOf(state.quest);
  els.mainContent.innerHTML = state.wiki.questPage(state.quest.id, {
    still: m?.stillUrl,
    subtitle: m?.biblicalRef,
    plans: m && buildSvgViewerHtml(m.svgs, m.title),
    design: m && designHtml(m),
  });
  const viewerEl = document.getElementById("svgViewerBox");
  if (viewerEl) initSvgViewer(m.svgs, viewerEl);
}

function renderWorldMapView() {
  const wm = state.data.worldMap;
  const allMapSvgs = [wm.mainSvg, ...(wm.fragments || [])].filter(Boolean);
  const chapters = wm.journey?.chapters || [];

  els.mainContent.innerHTML = `
    <section class="card">
      <h2>Mapa del Mundo Abierto · 1400 × 820 m</h2>
      <p>Es el plano de diseño. Dónde empieza cada misión en el juego está en el <a href="#inicio">inicio</a>. Recorrido completo de las 12 misiones de campaña en <code>open-world</code> con sus 7 fragmentos aprobables y las barreras que abre cada capítulo según <code>journey.json</code>.</p>
    </section>

    ${buildSvgViewerHtml(allMapSvgs, "Mapa del Mundo Abierto")}

    <section class="card">
      <h3>Progresión del Journey (<code>journey.json</code>)</h3>
      <div style="overflow-x:auto;">
        <table class="summary-table">
          <thead>
            <tr>
              <th>Misión</th>
              <th>Regiones (<code>lands</code>)</th>
              <th>Barreras que abre (<code>opens</code>)</th>
              <th>Clasificación</th>
            </tr>
          </thead>
          <tbody>
            ${chapters
              .map((c) => {
                const m = state.data.missions.find((x) => x.number === c.id);
                return `
                  <tr>
                    <td><a href="#mision-${esc(c.id)}"><strong>M${esc(c.id)}</strong> · ${esc(m?.title || "")}</a></td>
                    <td>${esc(placeNames(c.lands))}</td>
                    <td>${esc(placeNames(c.opens))}</td>
                    <td>${esc(m?.classification || "—")}</td>
                  </tr>
                `;
              })
              .join("")}
          </tbody>
        </table>
      </div>
    </section>
  `;

  const viewerEl = document.getElementById("svgViewerBox");
  if (viewerEl) initSvgViewer(allMapSvgs, viewerEl);

}

function renderAssetsView() {
  const missions = state.data.missions || [];
  const uniqueExisting = new Set();
  let totalMissing = 0;
  let highMissing = 0;
  for (const m of missions) {
    for (const a of m.assetsExisting) uniqueExisting.add(a.id);
    for (const a of m.assetsMissing) {
      totalMissing++;
      if (a.priority === "alta") highMissing++;
    }
  }

  const filter = state.assetViewFilter;

  els.mainContent.innerHTML = `
    <section class="card">
      <h2>Resumen Global de Assets · Campaña Completa</h2>
      <p>Cruce entre los borradores de las 12 misiones y los <strong>${state.data.campaign.totalManifestAssets}</strong> assets vigentes de <code>manifest.json</code>.</p>
      <div class="badge-row" style="margin-top:0.8rem;">
        <button class="tool-btn ${filter === "all" ? "active" : ""}" data-af="all" type="button">Ver todo</button>
        <button class="tool-btn ${filter === "missing" ? "active" : ""}" data-af="missing" type="button">Solo faltantes (${totalMissing})</button>
        <button class="tool-btn ${filter === "existing" ? "active" : ""}" data-af="existing" type="button">Solo existentes (${uniqueExisting.size} únicos)</button>
      </div>
    </section>

    <div class="kpi-strip">
      <div class="kpi-card"><div class="kpi-val">${uniqueExisting.size}</div><div class="kpi-label">Assets únicos usados del manifest</div></div>
      <div class="kpi-card"><div class="kpi-val">${totalMissing}</div><div class="kpi-label">Assets nuevos / faltantes</div></div>
      <div class="kpi-card"><div class="kpi-val" style="color:#f09e95;">${highMissing}</div><div class="kpi-label">Faltantes de prioridad alta</div></div>
      <div class="kpi-card"><div class="kpi-val">${state.data.campaign.totalMissionSvgs + state.data.campaign.totalWorldMapSvgs}</div><div class="kpi-label">Planos SVG publicados</div></div>
    </div>

    <section class="card" style="overflow-x:auto;">
      <table class="summary-table">
        <thead>
          <tr>
            <th>Misión</th>
            ${filter !== "existing" ? "<th>Assets faltantes / nuevos</th>" : ""}
            ${filter !== "missing" ? "<th>Assets existentes (<code>manifest.json</code>)</th>" : ""}
          </tr>
        </thead>
        <tbody>
          ${missions
            .map(
              (m) => `
            <tr>
              <td style="white-space:nowrap;">
                <a href="#mision-${esc(m.number)}">
                  <strong>M${esc(m.number)}</strong> · ${esc(m.title)}
                </a>
                <div style="font-size:0.74rem;color:var(--text-muted);margin-top:0.2rem;">${esc(placeNames(m.regions))}</div>
              </td>
              ${
                filter !== "existing"
                  ? `<td>
                      ${m.assetsMissing
                        .map(
                          (a) => `
                        <div style="margin-bottom:0.45rem;">
                          <span class="badge ${a.priority === "alta" ? "crimson" : "brass"}" style="margin-right:0.3rem;">${esc(a.priority)}</span>
                          <strong>${esc(a.name)}</strong>
                          <div style="font-size:0.77rem;color:var(--text-muted);">${esc(a.note)}</div>
                        </div>
                      `
                        )
                        .join("")}
                    </td>`
                  : ""
              }
              ${
                filter !== "missing"
                  ? `<td>
                      <div class="chip-grid">${m.assetsExisting.map((a) => `<span class="asset-chip">${esc(a.id)}</span>`).join("")}</div>
                    </td>`
                  : ""
              }
            </tr>
          `
            )
            .join("")}
        </tbody>
      </table>
    </section>
  `;

  els.mainContent.querySelectorAll("[data-af]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.assetViewFilter = btn.dataset.af;
      renderAssetsView();
    });
  });

}

function renderCampsView() {
  const c = state.camps;
  if (!c) {
    els.mainContent.innerHTML = '<div class="card"><p>No se pudieron cargar los campamentos.</p></div>';
    return;
  }
  const list = (items) => `<ul class="clean-list">${items.map((i) => `<li>${esc(i)}</li>`).join("")}</ul>`;
  const count = (camp, model) => camp.props.filter((p) => p.model === `props.${model}`).length;
  const svgs = c.layouts.map((camp) => ({
    label: `${String(camp.number).padStart(2, "0")} · ${camp.name}`,
    description: camp.idea,
    kind: "planta",
    path: `./svgs/campamentos/${String(camp.number).padStart(2, "0")}-${camp.id}.svg`,
    sizeKb: camp.sizeKb,
  }));

  els.mainContent.innerHTML = `
    <section class="card">
      <h2>${esc(c.title)}</h2>
      <p>${esc(c.brief)}</p>
      <div class="badge-row" style="margin-top:0.8rem;">
        <span class="badge slate">${svgs.length} planos SVG</span>
        <span class="badge sage">Hasta 7 personas</span>
        <span class="badge mono">Siempre de noche</span>
        <a class="badge brass mono" href="${esc(c.linear)}" target="_blank" rel="noopener">Linear ${esc(c.issue)} ↗</a>
      </div>
    </section>

    ${buildSvgViewerHtml(svgs, c.title)}

    <section class="card" style="overflow-x:auto;">
      <h3>Las diez variantes</h3>
      <table class="summary-table">
        <thead><tr><th>Campamento</th><th>Terreno</th><th>Medidas</th><th>Duermen</th><th>Pasos</th></tr></thead>
        <tbody>${c.layouts
          .map(
            (camp, i) => `
          <tr>
            <td><a href="#campamentos" class="jump-camp" data-i="${i}"><strong>${esc(camp.name)}</strong></a><div style="font-size:0.78rem;color:var(--text-muted);">${esc(camp.idea)}</div></td>
            <td>${esc(camp.terrain)}</td>
            <td style="white-space:nowrap;">${esc(camp.metres)}</td>
            <td>${count(camp, "bedroll") + 2 * count(camp, "wedge-tent")}</td>
            <td style="white-space:nowrap;">${camp.gates.map((g) => `${String(g.width).replace(".", ",")} m`).join(" y ")}</td>
          </tr>`
          )
          .join("")}</tbody>
      </table>
    </section>

    <div class="grid-2">
      <section class="card"><h3>Reglas de espacio</h3>${list(c.rules)}</section>
      <section class="card"><h3>Materiales y clima</h3>${list(c.materials)}<div class="callout canon"><span class="callout-label">Frío, viento y barro</span>${list(c.climate)}</div></section>
    </div>

    <section class="card">
      <h3>Carpas y refugios</h3>
      <div class="spec-cards">${c.shelters
        .map((s) => `<div class="spec-mini"><div class="spec-mini-title">${esc(s.name)}</div><span class="asset-chip">${esc(s.size)}</span><p class="spec-mini-desc">${esc(s.how)}</p></div>`)
        .join("")}</div>
    </section>

    <div class="grid-2">
      <section class="card">
        <h3>Assets existentes que se reutilizan <span class="badge sage">${c.audit.reuse.length}</span></h3>
        <div class="chip-grid">${c.audit.reuse.map((a) => `<span class="asset-chip">${esc(a)}</span>`).join("")}</div>
        <p style="margin-top:0.8rem;"><strong>A modificar:</strong> ${esc(c.audit.modify.join(" "))}</p>
      </section>
      <section class="card">
        <h3>Assets nuevos <span class="badge crimson">${c.audit.missing.length}</span></h3>
        <div class="missing-list">${c.audit.missing
          .map((a) => `<div class="missing-item"><div class="missing-item-head"><span>${esc(a.name)}</span><span class="badge crimson">Prioridad ${esc(a.priority)}</span></div><p>${esc(a.note)}</p></div>`)
          .join("")}</div>
      </section>
    </div>

    <div class="grid-2">
      <section class="card">
        <h3>Referencias</h3>
        <ul class="clean-list">${c.references.map((r) => `<li><a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.title)}</a>. ${esc(r.use)}</li>`).join("")}</ul>
      </section>
      <section class="card">
        <h3>Invención y decisiones abiertas</h3>
        <p><strong>Lo que inventamos:</strong></p>${list(c.invention)}
        <p style="margin-top:0.8rem;"><strong>Por decidir:</strong></p>${list(c.decisions)}
      </section>
    </div>
  `;

  const viewerEl = document.getElementById("svgViewerBox");
  initSvgViewer(svgs, viewerEl);
  els.mainContent.querySelectorAll(".jump-camp").forEach((a) => {
    a.addEventListener("click", (e) => {
      e.preventDefault();
      viewerEl.querySelectorAll(".svg-tab")[Number(a.dataset.i)].click();
      viewerEl.scrollIntoView({ behavior: "smooth" });
    });
  });
}

const ATLAS_PAGES = { mapa: renderWorldMapView, assets: renderAssetsView, campamentos: renderCampsView };
const ANCHOR_PREFIXES = { personajes: "persona-", enemigos: "enemigo-", lugares: "lugar-" };

function showAnchor() {
  if (!state.anchor) return window.scrollTo(0, 0);
  const id = state.quest ? `etapa-${state.anchor}` : `${ANCHOR_PREFIXES[state.page] || ""}${state.anchor}`;
  const target = document.getElementById(id) || document.getElementById(state.anchor);
  if (!target) return;
  for (let one = target; one; one = one.parentElement) if (one.tagName === "DETAILS") one.open = true;
  target.scrollIntoView();
}

function renderPage() {
  if (state.quest) renderQuestView();
  else if (ATLAS_PAGES[state.page]) ATLAS_PAGES[state.page]();
  else els.mainContent.innerHTML = state.wiki.pages[state.page]();
  const title = els.mainContent.querySelector("h2")?.firstChild?.textContent.trim();
  document.title = title && state.page !== "inicio" ? `${title} · Demons Must Die` : "Demons Must Die · Wiki de la campaña";
}

function go() {
  const [page, anchor = null] = decodeURIComponent(window.location.hash.replace(/^#/, "")).split("/");
  const quest = state.wiki.quests.find((one) => hashOf(one) === `#${page}`) || null;
  const known = state.wiki.pages[page] || ATLAS_PAGES[page] ? page : "inicio";
  const next = quest ? page : known;
  const isAnother = next !== state.shown;
  Object.assign(state, { quest, page: next, anchor, shown: next });
  if (isAnother) renderPage();
  renderSidebar();
  els.sidebar.classList.remove("open");
  showAnchor();
}

async function loadCamps() {
  try {
    const [camps, layouts] = await Promise.all([readData("camps"), readData("camps-layouts")]);
    return { ...camps, layouts };
  } catch {
    return null;
  }
}

async function readData(name) {
  const res = await fetch(`./data/${name}.json?t=${Date.now()}`, { cache: "no-store" });
  if (!res.ok) throw new Error(`${name}.json: HTTP ${res.status}`);
  return res.json();
}

async function boot() {
  try {
    const [data, wiki, camps] = await Promise.all([readData("missions"), readData("wiki"), loadCamps()]);
    Object.assign(state, { data, camps, wiki: createWiki(wiki) });
    els.hydrationStamp.textContent = `Datos del juego del ${wiki.game.date.split("-").reverse().join("/")} (${wiki.game.commit})`;
    go();
    window.addEventListener("hashchange", go);
  } catch (err) {
    els.hydrationStamp.textContent = "No se pudieron cargar los datos";
    els.mainContent.innerHTML = `<div class="card"><h3>No se pudo cargar la wiki</h3><p>${esc(err.message)}</p></div>`;
  }
}

els.searchInput.addEventListener("input", (e) => {
  state.search = e.target.value;
  if (state.wiki) renderSidebar();
});
els.englishToggle.addEventListener("click", () => {
  const isOn = document.body.classList.toggle("with-english");
  els.englishToggle.setAttribute("aria-pressed", String(isOn));
});
els.menuToggle.addEventListener("click", () => els.sidebar.classList.toggle("open"));
els.mainContent.addEventListener("click", (e) => {
  const button = e.target.closest("[data-open-lines]");
  if (!button) return;
  const all = [...els.mainContent.querySelectorAll(".stage details.lines")];
  const open = all.some((one) => !one.open);
  all.forEach((one) => (one.open = open));
  button.textContent = open ? "Cerrar todos los diálogos" : "Abrir todos los diálogos";
});

boot();
