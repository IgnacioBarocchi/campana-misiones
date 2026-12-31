export const esc = (value) => String(value ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')

const number = (value) => String(value).replace('.', ',')
const pesos = (cents) => `${(cents / 100).toFixed(2).replace('.', ',')} pesos`
const plain = (value) => String(value ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
const bullets = (items) => (items.length ? `<ul class="clean-list">${items.map((item) => `<li>${item}</li>`).join('')}</ul>` : '')

export const hashOf = ({ kind, number: n }) => (kind === 'detour' ? `#desvio-${n}` : `#mision-${n}`)
const labelOf = ({ kind, number: n }) => (kind === 'detour' ? `Desvío ${n}` : `Misión ${n}`)

const runs = (names) => names.reduce((all, name) => {
  const last = all.at(-1)
  if (last && Number(name) === Number(last.at(-1)) + 1) last.push(name)
  else all.push([name])
  return all
}, []).map((run) => (run.length > 2 ? `${run[0]} a ${run.at(-1)}` : run.join(' · ')))

export function createWiki(wiki) {
  const questNamed = (id) => wiki.quests.find((quest) => quest.id === id)
  const personNamed = (id) => wiki.people.find((person) => person.id === id)
  const foeNamed = (id) => wiki.foes.find((foe) => foe.id === id)

  const words = (spanish) => `${esc(spanish)}${wiki.english[spanish] ? `<span class="en" lang="en">${esc(wiki.english[spanish])}</span>` : ''}`
  const questLink = (id, how = (quest) => `${labelOf(quest)} · ${quest.title}`) => `<a href="${hashOf(questNamed(id))}">${esc(how(questNamed(id)))}</a>`
  const questChips = (ids) => ids.map((id) => `<a class="chip" href="${hashOf(questNamed(id))}">${esc(labelOf(questNamed(id)))}</a>`).join(' ')
  const section = (title, body, id = '') => (body ? `<section class="card"${id && ` id="${id}"`}><h3>${esc(title)}</h3>${body}</section>` : '')
  const head = (title, lead) => `<header class="page-head"><h2>${esc(title)}</h2><p>${lead}</p></header>`

  function worldMap(points, { whole = false, label }) {
    const at = points.filter(({ x }) => x !== undefined)
    if (!at.length) return ''
    let [left, top, width, height] = [-700, -410, 1400, 820]
    if (!whole) {
      const xs = at.map(({ x }) => x)
      const ys = at.map(({ y }) => y)
      width = Math.max(240, Math.max(...xs) - Math.min(...xs) + 120, (Math.max(...ys) - Math.min(...ys) + 100) * 2)
      height = width / 2
      left = (Math.min(...xs) + Math.max(...xs) - width) / 2
      top = (Math.min(...ys) + Math.max(...ys) - height) / 2
    }
    const size = width / 100
    const places = new Map()
    for (const point of at) {
      const near = [...places.values()].find((one) => Math.hypot(one.x - point.x, one.y - point.y) < size * 3.4)
      if (near) near.points.push(point)
      else places.set(point, { x: point.x, y: point.y, points: [point] })
    }
    const path = (line, close) => `M${line.map(([x, y]) => `${x} ${y}`).join('L')}${close ? 'Z' : ''}`
    const markers = [...places.values()].map(({ x, y, points: some }) => {
      const names = [...new Set(some.map(({ mark }) => mark))]
      const text = runs(names).join(' · ')
      const wide = Math.max(size * 3, text.length * size * 1.15 + size)
      return `<a href="${esc(some[0].href)}"><title>${esc(some.map(({ title }) => title).join('\n'))}</title><rect x="${x - wide / 2}" y="${y - size * 1.5}" width="${wide}" height="${size * 3}" rx="${size * 1.5}"/><text x="${x}" y="${y + size * 0.65}" font-size="${size * 1.8}">${esc(text)}</text></a>`
    })
    return `<svg class="world-map" viewBox="${left} ${top} ${width} ${height}" role="img" aria-label="${esc(label)}">
      ${wiki.map.lands.map((line) => `<path class="land" d="${path(line, true)}"/>`).join('')}
      ${wiki.map.rivers.map(({ width: wide, line }) => `<path class="river" stroke-width="${wide}" d="${path(line)}"/>`).join('')}
      ${wiki.map.lakes.map((line) => `<path class="lake" d="${path(line, true)}"/>`).join('')}
      ${wiki.map.roads.map((line) => `<path class="road" d="${path(line)}"/>`).join('')}
      ${markers.join('')}
    </svg>`
  }

  const speech = (who, spanish, note) => `<div class="speech"><div class="who">${esc(who)}${note ? `<span class="note">${esc(note)}</span>` : ''}</div><p>${words(spanish)}</p></div>`

  function spokenBy(by) {
    const [first, ...rest] = by
    return rest.includes('Cualquiera del grupo') ? `${first}, u otro del grupo` : by.join(' o ')
  }

  function talkHtml(thing) {
    return `<div class="talk">${speech(thing.speaker, thing.says, `«${thing.prompt}»`)}
      <ol class="options">${thing.options.map(({ text, reply }) => `<li><strong>${words(text)}</strong>${reply ? `<div class="reply">${esc(thing.speaker)}: ${words(reply)}</div>` : ''}</li>`).join('')}</ol></div>`
  }

  function linesOf(stage, seen = new Set()) {
    const spoken = stage.spoken.map((one) => speech(spokenBy(one.by), one.says, [one.when, one.inside && `en ${one.inside}`].filter(Boolean).join(' · ')))
    const talks = stage.things.filter(({ id, kind }) => kind === 'talk' && !seen.has(id)).map((thing) => {
      seen.add(thing.id)
      return talkHtml(thing)
    })
    return [...spoken, ...talks]
  }

  function thingText(thing) {
    const facts = [
      thing.inside && `en ${thing.inside}`,
      thing.seconds && `${number(thing.seconds)} s`,
      thing.by && `lo hace ${thing.by}`,
      thing.slowsTo && `caminás al ${Math.round(thing.slowsTo * 100)} %`,
      thing.tires && `aguantás ${thing.tires} s`,
      thing.salts && `alcanza para ${thing.salts}`,
      thing.worth && `vale ${number((thing.worth / 100).toFixed(2))}`,
    ].filter(Boolean)
    return `${words(thing.prompt)}${facts.length ? ` <span class="muted">(${esc(facts.join(', '))})</span>` : ''}`
  }

  const keysOf = (command) => wiki.commands.find(({ id }) => id === command)?.keyboard[0] ?? command

  function stageHtml(quest, stage, i) {
    const lines = linesOf(stage)
    const uses = [...new Set(stage.things.filter(({ kind }) => kind !== 'talk').map(thingText))]
    const nameOf = (id) => {
      const at = quest.stages.findIndex((one) => one.id === id)
      return `<a href="${hashOf(quest)}/${esc(id)}">etapa ${at + 1}</a>`
    }
    const branches = stage.next.length > 1 ? stage.next.map(({ if: goal, to }) => `${esc(goal)}: ${to ? `sigue en la ${nameOf(to)}` : 'termina'}`) : []
    const jump = stage.next.length === 1 && stage.next[0].to !== (quest.stages[i + 1]?.id ?? null) ? (stage.next[0].to ? `Sigue en la ${nameOf(stage.next[0].to)}.` : 'Acá termina.') : ''
    const facts = [
      ['Se cumple con', bullets(stage.goals.map(({ text, optional, at }) => `${esc(text)}${at?.inside ? ` <span class="muted">(en ${esc(at.inside)})</span>` : ''}${optional ? ' <span class="chip">Opcional</span>' : ''}`)) + (stage.any && !branches.length ? '<p class="muted">Alcanza con una.</p>' : '')],
      ['Según lo que hagas', bullets(branches)],
      ['Enemigos', bullets(stage.enemies.map(({ when, who }) => `${esc(when)}: ${esc(who)}`))],
      ['Para usar', bullets(uses)],
      ['Consejos del juego', bullets(stage.hints.map(({ command, says }) => words(says).replaceAll('{key}', `<kbd>${esc(keysOf(command))}</kbd>`)))],
      ['Al empezar', bullets(stage.onEnter.map(esc))],
      ['Al terminar', bullets(stage.onComplete.map(esc))],
      ['Se pierde si', stage.lost ? `<p>${words(stage.lost)}</p>` : ''],
    ].filter(([, body]) => body)
    return `<article class="stage" id="etapa-${esc(stage.id)}">
      <h4><span class="stage-n">${i + 1}</span><span>${words(stage.text)}</span></h4>
      <div class="stage-grid">
        <div>
          <p class="do">${esc(stage.guide.do)}</p>
          ${bullets((stage.guide.tips ?? []).map(esc))}
          ${jump ? `<p class="muted">${jump}</p>` : ''}
          ${lines.length ? `<details class="lines"><summary>Diálogos (${lines.length})</summary>${lines.join('')}</details>` : ''}
        </div>
        <dl>${facts.map(([name, body]) => `<div><dt>${name}</dt><dd>${body}</dd></div>`).join('')}</dl>
      </div>
      ${stage.sameLeg ? '' : `<p class="leg">Si perdés, volvés acá.</p>`}
    </article>`
  }

  const echoes = ({ lines, charged }) => [
    ...lines.map(({ quest, says }) => `En ${questLink(quest, labelOf)} se dice: «${words(says)}»`),
    ...charged.map(({ text, cents }) => `El escribano cobra ${pesos(cents)}: «${words(text)}»`),
  ]
  const decisionHtml = ({ title, quest, options }) => `<section class="card" id="decision-${esc(quest)}"><h3>${esc(title)}</h3><p class="muted">${questLink(quest)}</p>
    <div class="spec-cards">${options.map((option) => `<div class="spec-mini"><div class="spec-mini-title">${esc(option.name)}</div><p>${esc(option.result)}</p>${bullets(echoes(option)) || '<p class="muted">Más adelante nadie lo menciona.</p>'}</div>`).join('')}</div></section>`

  function questPage(id, { still, subtitle, plans, design }) {
    const quest = questNamed(id)
    const points = quest.stages.flatMap(({ goals, text }, i) => goals.filter(({ at }) => at).map(({ at }) => ({ ...at, mark: String(i + 1), title: `${i + 1}. ${text}`, href: `${hashOf(quest)}/${quest.stages[i].id}` })))
    const all = wiki.quests.filter(({ kind }) => kind === quest.kind)
    const at = all.indexOf(quest)
    const facts = [
      ['Empieza en', esc(quest.beginsAt)],
      ['Cuándo', quest.requires.length ? `${quest.kind === 'detour' ? 'Al acercarse, después de' : 'Sola, al terminar'} ${quest.requires.map((one) => questLink(one, labelOf)).join(' y ')}` : 'Sola, al salir del salón de alistamiento'],
      ['Lugares por dentro', quest.insides.map(esc).join(', ')],
      ['Abre', quest.leadsTo.map((one) => questLink(one, labelOf)).join(', ')],
      ['Gente', quest.people.map((one) => `<a href="#personajes/${one}">${esc(personNamed(one).name)}</a>`).join(', ')],
      ['Enemigos', quest.foes.map((one) => `<a href="#enemigos/${one}">${esc(foeNamed(one).name)}</a>`).join(', ')],
    ].filter(([, body]) => body)
    return `
      <header class="hero${still ? '' : ' bare'}">
        ${still ? `<img class="hero-bg" src="${esc(still)}" alt="" /><div class="hero-scrim"></div>` : ''}
        <div class="hero-content">
          <div class="hero-kicker">${esc(labelOf(quest))}${quest.kind === 'detour' ? ' · opcional' : ''}</div>
          <h2 class="hero-title">${words(quest.title)}</h2>
          ${subtitle ? `<p class="hero-subtitle">${esc(subtitle)}</p>` : ''}
        </div>
      </header>
      <nav class="jump" aria-label="En esta página">
        <a href="${hashOf(quest)}/guia">Guía</a>${quest.routes.length ? `<a href="${hashOf(quest)}/recorrido">Recorrido corto</a>` : ''}${wiki.decisions.some((one) => one.quest === id) ? `<a href="${hashOf(quest)}/decisiones">Decisiones</a>` : ''}${plans ? `<a href="${hashOf(quest)}/planos">Planos</a>` : ''}${design ? `<a href="${hashOf(quest)}/diseno">Diseño original</a>` : ''}
      </nav>
      <div class="grid-2">
        <section class="card"><h3>De qué trata</h3><p>${esc(quest.summary)}</p>${quest.fails.length ? `<h3 class="sub">Ojo con esto</h3>${bullets(quest.fails.map(esc))}` : ''}</section>
        <section class="card"><h3>Ficha</h3><dl class="facts">${facts.map(([name, body]) => `<div><dt>${name}</dt><dd>${body}</dd></div>`).join('')}</dl></section>
      </div>
      ${points.length ? `<section class="card"><h3>Dónde pasa cada etapa</h3>${worldMap(points, { label: `Mapa de ${quest.title}` })}<p class="muted">Cada número es una etapa. Lo que pasa adentro de un edificio está marcado en su puerta.</p></section>` : ''}
      <section class="card" id="guia"><h3>Guía paso a paso <button class="tool-btn" type="button" data-open-lines>Abrir todos los diálogos</button></h3>${quest.stages.map((stage, i) => stageHtml(quest, stage, i)).join('')}</section>
      ${quest.routes.length ? `<section class="card" id="recorrido"><h3>Recorrido corto</h3><p class="muted">Las acciones justas para terminarla, sin los combates. Son las que juegan solas las pruebas del juego.</p><div class="routes">${quest.routes.map(({ name, steps }) => `<div><h4>${esc(name)}</h4><ol>${steps.map((step) => `<li>${esc(step)}</li>`).join('')}</ol></div>`).join('')}</div></section>` : ''}
      <div id="decisiones">${wiki.decisions.filter((one) => one.quest === id).map(decisionHtml).join('')}</div>
      ${plans ? `<div id="planos"><h3 class="between">Planos</h3>${plans}</div>` : ''}
      ${design ? `<details class="spec-accordion" id="diseno"><summary>Diseño original y assets</summary><div class="accordion-body"><div class="callout rambo"><span class="callout-label">No es lo que está en el juego</span>Son los borradores previos. Donde no coinciden con la guía, vale la guía.</div>${design}</div></details>` : ''}
      <nav class="pager">${all[at - 1] ? `<a href="${hashOf(all[at - 1])}">← ${esc(all[at - 1].title)}</a>` : '<span></span>'}${all[at + 1] ? `<a href="${hashOf(all[at + 1])}">${esc(all[at + 1].title)} →</a>` : ''}</nav>`
  }

  function homePage() {
    const row = (quest) => `<a class="quest-card" href="${hashOf(quest)}"><span class="mission-num">${esc(quest.number)}</span><span><strong>${esc(quest.title)}</strong><span>${esc(quest.summary)}</span></span></a>`
    const starts = wiki.quests.filter(({ starts }) => starts).map((quest) => ({ ...quest.starts, mark: quest.kind === 'detour' ? `D${quest.number}` : quest.number, title: `${labelOf(quest)}: ${quest.title}`, href: hashOf(quest) }))
    return `${head('Wiki de la campaña', `Todo lo que se hace y se dice en las 12 misiones y los 3 desvíos, sacado de los datos del juego. Versión del ${esc(wiki.game.date.split('-').reverse().join('/'))}.`)}
      <section class="card"><h3>Dónde empieza cada una</h3>${worldMap(starts, { whole: true, label: 'Mapa del mundo con el inicio de cada misión' })}</section>
      <section class="card"><h3>Antes de la misión 01</h3>${bullets(wiki.start.map(esc))}</section>
      <section class="card"><h3>Misiones</h3><div class="quest-cards">${wiki.quests.filter(({ kind }) => kind === 'mission').map(row).join('')}</div></section>
      <section class="card"><h3>Desvíos opcionales</h3><div class="quest-cards">${wiki.quests.filter(({ kind }) => kind === 'detour').map(row).join('')}</div></section>`
  }

  const actionsPage = () => `${head('Acciones y controles', 'Qué hace cada botón y qué se puede hacer en las misiones.')}
    <section class="card scroll"><h3>Controles</h3><table class="summary-table"><thead><tr><th>Acción</th><th>Teclado y mouse</th><th>Mando</th><th>Qué hace</th></tr></thead><tbody>
      ${wiki.commands.map(({ name, does, keyboard, pad }) => `<tr><td><strong>${esc(name)}</strong></td><td>${keyboard.map((key) => `<kbd>${esc(key)}</kbd>`).join(' o ') || '—'}</td><td>${pad.map((key) => `<kbd>${esc(key)}</kbd>`).join(' o ') || '—'}</td><td>${esc(does)}</td></tr>`).join('')}
    </tbody></table></section>
    <section class="card"><h3>Qué se puede hacer</h3><div class="spec-cards">${wiki.mechanics.map(({ name, does, quests = [] }) => `<div class="spec-mini"><div class="spec-mini-title">${esc(name)}</div><p>${esc(does)}</p><div>${questChips(quests)}</div></div>`).join('')}</div></section>`

  const decisionsPage = () => `${head('Decisiones y consecuencias', 'Lo que se elige, qué pasa en el momento y dónde vuelve después.')}
    ${wiki.decisions.map(decisionHtml).join('')}
    <section class="card scroll" id="cuenta"><h3>La cuenta del escribano</h3><p>Al grupo le prometen ${pesos(wiki.wageCents)}. En la misión 10 el escribano muestra la deuda y en la 12 el recibo, que siempre da cero. Entran solo las líneas de lo que pasó en tu partida.</p>
      <table class="summary-table"><thead><tr><th>Qué cobra</th><th>Cuánto</th></tr></thead><tbody>${wiki.ledger.map(({ text, cents }) => `<tr><td>${words(text)}</td><td class="nowrap">${pesos(cents)}</td></tr>`).join('')}</tbody></table></section>`

  const GROUPS = [['fort', 'La gente del fuerte'], ['villager', 'Los vecinos y el mercenario'], ['squad', 'El grupo, de marcha y en combate'], ['camp', 'En los campamentos'], ['sulfur', 'En el lago de azufre']]
  function talkTurns({ situation, turns }) {
    return `<div class="exchange"><div class="situation">${esc(situation)}</div>${turns.map((turn, i) => `<div class="turn${i ? ' answer' : ''}">${turn.map(({ who, says }) => `<div>${who || turn.length > 1 ? `<span class="who">${esc(who ?? 'Cualquier otro')}</span>` : ''}${says.map((line) => `<p>${words(line)}</p>`).join('')}</div>`).join('')}</div>`).join('')}</div>`
  }
  const dialoguesPage = () => `${head('Diálogos', 'Todo lo que se dice en el juego. Usá el buscador para encontrar una frase, y el botón del menú para ver también el inglés.')}
    <nav class="jump"><a href="#dialogos/misiones">Misiones</a>${GROUPS.map(([id, name]) => `<a href="#dialogos/${id}">${esc(name)}</a>`).join('')}</nav>
    <section class="card" id="misiones"><h3>En las misiones</h3>${wiki.quests.map((quest) => {
      const seen = new Set()
      return `<details class="script" id="guion-${esc(quest.id)}"><summary>${esc(labelOf(quest))} · ${esc(quest.title)}</summary>${quest.stages.map((stage) => [stage, linesOf(stage, seen)]).filter(([, lines]) => lines.length).map(([stage, lines]) => `<h4><a href="${hashOf(quest)}/${esc(stage.id)}">${esc(stage.text)}</a></h4>${lines.join('')}`).join('')}</details>`
    }).join('')}</section>
    ${GROUPS.map(([id, name]) => `<section class="card" id="${id}"><h3>${esc(name)}</h3><div class="exchanges">${wiki.talks.filter(({ group }) => group === id).map(talkTurns).join('')}</div></section>`).join('')}`

  const SQUAD = ['the-impulsive', 'the-superstitious', 'the-pragmatic', 'the-secret-coward', 'mateo', 'pedro']
  function saysOf({ name }) {
    return wiki.quests.flatMap((quest) =>
      quest.stages.flatMap(({ spoken, things }) => [...spoken.filter(({ by }) => by[0] === name).map(({ says }) => says), ...things.filter(({ speaker }) => speaker === name).map(({ says }) => says)]).map((says) => ({ quest, says })),
    )
  }
  function personHtml(person) {
    const said = [...new Map(saysOf(person).map((one) => [one.says, one])).values()]
    return `<article class="spec-mini" id="persona-${esc(person.id)}"><div class="spec-mini-title">${esc(person.name)}</div><p>${esc(person.bio)}</p>${person.quests.length ? `<div>${questChips(person.quests)}</div>` : ''}
      ${said.length ? `<details class="lines"><summary>Lo que dice en las misiones (${said.length})</summary>${said.map(({ quest, says }) => `<p>${words(says)} <a class="muted" href="${hashOf(quest)}">${esc(labelOf(quest))}</a></p>`).join('')}</details>` : ''}</article>`
  }
  function peoplePage() {
    const squad = SQUAD.map(personNamed)
    const fort = wiki.people.filter(({ id, inTheFort }) => inTheFort && !SQUAD.includes(id))
    const others = wiki.people.filter((one) => !squad.includes(one) && !fort.includes(one))
    return `${head('Personajes', 'Quién es cada uno, en qué misiones está y qué dice.')}
      ${[['El grupo', squad], ['En las misiones', others], ['En el fuerte', fort]].map(([name, some]) => `<section class="card"><h3>${name}</h3><div class="spec-cards">${some.map(personHtml).join('')}</div></section>`).join('')}`
  }

  function foesPage() {
    const inQuests = wiki.foes.filter(({ quests, tip }) => quests.length || tip)
    const facts = ({ health, metres, damage, speed }) => [health === null ? 'No se lo puede matar a golpes' : `${health} de vida`, damage && `pega ${damage}`, `${number(metres)} m de alto`, `${number(speed)} m/s en combate`].filter(Boolean).join(' · ')
    return `${head('Enemigos', 'Los de las misiones, con cómo se los vence, y el resto de los que andan por el mapa. Un soldado del grupo tiene 20 de vida y la espada pega 8.')}
      <section class="card"><h3>En las misiones</h3><div class="spec-cards">${inQuests.map((foe) => `<article class="spec-mini" id="enemigo-${esc(foe.id)}"><div class="spec-mini-title">${esc(foe.name)}</div><p class="muted">${esc(facts(foe))}</p><p>${esc(foe.tip)}</p>${bullets(foe.traits.map(esc))}<div>${questChips(foe.quests)}</div></article>`).join('')}</div></section>
      <section class="card scroll"><h3>Sueltos por el mapa</h3><p class="muted">Los golpes los lastiman pero no les cortan el ataque.</p><table class="summary-table"><thead><tr><th>Enemigo</th><th>Vida</th><th>Golpe</th><th>Alto</th><th>Dónde</th></tr></thead><tbody>${wiki.foes.filter((foe) => !inQuests.includes(foe)).map(({ id, name, health, damage, metres, regions }) => `<tr id="enemigo-${esc(id)}"><td><strong>${esc(name)}</strong></td><td>${health}</td><td>${damage ?? '—'}</td><td class="nowrap">${number(metres)} m</td><td>${esc(regions.map((one) => one.name).join(', ')) || '—'}</td></tr>`).join('')}</tbody></table></section>`
  }

  const placesPage = () => `${head('Lugares', 'Los lugares del mundo abierto por región, qué misiones pasan por ahí y qué dice de ellos la historia base.')}
    ${wiki.places.filter(({ places }) => places.length).map(({ id, name, places }) => `<section class="card" id="${esc(id)}"><h3>${esc(name)}</h3><div class="spec-cards">${places.map((place) => `<article class="spec-mini" id="lugar-${esc(place.id)}"><div class="spec-mini-title">${esc(place.name)}</div><p>${esc(place.about)}</p><div>${questChips(place.quests)}</div>${place.story.length ? `<details class="lines"><summary>Historia base</summary>${place.story.map((quote) => `<p>«${esc(quote)}»</p>`).join('')}</details>` : ''}</article>`).join('')}</div></section>`).join('')}`

  const items = [
    ...wiki.quests.flatMap((quest) => [
      { type: labelOf(quest), title: quest.title, text: quest.summary, href: hashOf(quest) },
      ...quest.stages.flatMap((stage) => {
        const href = `${hashOf(quest)}/${stage.id}`
        const type = labelOf(quest)
        return [
          { type, title: stage.text, text: [stage.guide.do, ...(stage.guide.tips ?? [])].join(' '), href },
          ...stage.spoken.map(({ by, says }) => ({ type: `Diálogo · ${type}`, title: says, text: by[0], href })),
          ...stage.things.filter(({ kind }) => kind === 'talk').flatMap(({ says, speaker, options }) => [{ type: `Diálogo · ${type}`, title: says, text: speaker, href }, ...options.map(({ text, reply }) => ({ type: `Respuesta · ${type}`, title: text, text: reply ?? '', href }))]),
        ]
      }),
    ]),
    ...wiki.people.map(({ id, name, bio }) => ({ type: 'Personaje', title: name, text: bio, href: `#personajes/${id}` })),
    ...wiki.foes.map(({ id, name, tip, traits }) => ({ type: 'Enemigo', title: name, text: [tip, ...traits].join(' '), href: `#enemigos/${id}` })),
    ...wiki.places.flatMap(({ places }) => places.map(({ id, name, about }) => ({ type: 'Lugar', title: name, text: about, href: `#lugares/${id}` }))),
    ...[...wiki.mechanics, ...wiki.commands].map(({ name, does }) => ({ type: 'Acción', title: name, text: does, href: '#acciones' })),
    ...wiki.decisions.map(({ title, options }) => ({ type: 'Decisión', title, text: options.map(({ name }) => name).join(', '), href: '#decisiones' })),
    ...wiki.talks.flatMap(({ group, situation, turns }) => turns.flat().flatMap(({ who, says }) => says.map((line) => ({ type: `Charla · ${situation}`, title: line, text: who ?? '', href: `#dialogos/${group}` })))),
  ].map((item) => ({ ...item, inTitle: plain(`${item.title} ${wiki.english[item.title] ?? ''}`), all: plain(`${item.type} ${item.title} ${item.text} ${wiki.english[item.title] ?? ''}`) }))
  const unique = [...new Map(items.map((item) => [`${item.type}|${item.title}|${item.href.split('/')[0]}`, item])).values()]

  function search(asked) {
    const wanted = plain(asked).split(/\s+/).filter(Boolean)
    const found = unique.filter(({ all }) => wanted.every((word) => all.includes(word)))
    return found.sort((a, b) => Number(wanted.every((word) => b.inTitle.includes(word))) - Number(wanted.every((word) => a.inTitle.includes(word))))
  }

  return {
    quests: wiki.quests,
    search,
    pages: { inicio: homePage, acciones: actionsPage, decisiones: decisionsPage, dialogos: dialoguesPage, personajes: peoplePage, enemigos: foesPage, lugares: placesPage },
    questPage,
  }
}
