#!/usr/bin/env node
// Escribe data/wiki.json con las quests, los diálogos, la gente, los enemigos y los lugares del juego.
// Uso: node scripts/wiki.mjs <carpeta de demons-must-die>
// Lo que el juego no dice (guías, nombres en español, biografías) sale de data/guides.json.
import { execFileSync } from 'node:child_process'
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const toThe = (name) => `a ${name}`.replace(/^a el /, 'al ')

const game = process.argv[2]
if (!game) {
  console.error('Falta la carpeta de demons-must-die: node scripts/wiki.mjs ../demons-must-die')
  process.exit(1)
}
const here = join(dirname(fileURLToPath(import.meta.url)), '..')
const content = (...path) => join(game, 'src/content', ...path)
const read = (path) => JSON.parse(readFileSync(path, 'utf8'))
const jsonIn = (folder) => readdirSync(folder).filter((name) => name.endsWith('.json')).sort().map((name) => [name.slice(0, -5), read(join(folder, name))])

const guides = read(join(here, 'data/guides.json'))
const problems = []
const used = new Map()
function curated(part, id) {
  const found = guides[part]?.[id]
  if (found === undefined) problems.push(`falta ${part}."${id}" en data/guides.json`)
  if (!used.has(part)) used.set(part, new Set())
  used.get(part).add(id)
  return found ?? id
}

const TICKS_PER_SECOND = 60
const WORLD = 'open-world'
const inEnglish = read(content('locale/spanish-to-english.json'))
const lines = read(content('locale/es.json'))
const persons = read(content('dialogue/persons.json'))
const rules = read(content('dialogue/rules.json'))
const placeInfo = read(content('places/places.json')).places
const controlNames = read(content('locale/en.json')).controls
const bindings = read(content('bindings/gameplay.json')).contexts.gameplay
const ledger = read(content('ledger/ledger.json'))
const terrain = read(content('scenarios', WORLD, 'terrain.json'))
const archetypes = Object.fromEntries(jsonIn(content('archetypes')))
const weapons = Object.fromEntries(jsonIn(content('weapons')))
const walks = jsonIn(content('quests/walks'))
const quests = jsonIn(content('quests')).map(([, quest]) => ({ places: [], objects: [], cast: [], ...quest }))
quests.sort((a, b) => Number(a.id.startsWith('detour')) - Number(b.id.startsWith('detour')) || a.id.localeCompare(b.id))

const scenarios = Object.fromEntries(
  readdirSync(content('scenarios'), { withFileTypes: true })
    .filter((entry) => entry.isDirectory() && existsSync(content('scenarios', entry.name, 'scenario.json')))
    .map(({ name }) => {
      const scenario = read(content('scenarios', name, 'scenario.json'))
      const folder = content('scenarios', name, 'regions')
      const regions = existsSync(folder) ? jsonIn(folder).map(([, region]) => region) : []
      const all = (part) => [...(scenario[part] ?? []), ...regions.flatMap((region) => region[part] ?? [])]
      return [name, { ...scenario, regions, arrivals: all('arrivals'), spawns: all('spawns'), camps: all('camps') }]
    }),
)
const world = scenarios[WORLD]

const english = {}
const say = (spanish) => {
  if (inEnglish[spanish]) english[spanish] = inEnglish[spanish]
  return spanish
}
const personName = (id) => guides.people?.[id]?.name ?? persons[id]?.name ?? id
const enemyName = (id) => (archetypes[id]?.side === 'hell' ? curated('enemies', id).name ?? id : null)
const counted = (n, [one, many]) => `${n} ${n === 1 ? one : many}`
const enemies = (id, n) => counted(n, [enemyName(id), guides.enemies?.[id]?.many ?? enemyName(id)])
const listed = (items) => (items.length < 2 ? items.join('') : `${items.slice(0, -1).join(', ')} y ${items.at(-1)}`)
const bodyPart = { head: 'la cabeza', torso: 'el torso', leftArm: 'el brazo izquierdo', rightArm: 'el brazo derecho', leftLeg: 'la pierna izquierda', rightLeg: 'la pierna derecha' }

function doorTo(inside) {
  const seen = new Set([WORLD])
  let ways = world.exits.map((exit) => ({ to: exit.toScenario, door: exit }))
  while (ways.length) {
    const found = ways.find(({ to }) => to === inside)
    if (found) return { x: found.door.x, y: found.door.y }
    const next = ways.filter(({ to }) => !seen.has(to))
    next.forEach(({ to }) => seen.add(to))
    ways = next.flatMap(({ to, door }) => (scenarios[to]?.exits ?? []).filter((exit) => !seen.has(exit.toScenario)).map((exit) => ({ to: exit.toScenario, door })))
  }
  problems.push(`no hay puerta del mundo a "${inside}"`)
  return null
}
const spot = ({ x, y, in: inside }) => (inside && inside !== WORLD ? { ...doorTo(inside), inside: scenarios[inside].name } : { x, y })

function tellQuest(quest) {
  const scenesOf = [quest.scenario, ...new Set([...quest.objects, ...quest.cast, ...quest.places].flatMap((thing) => thing.in ?? []))]
  const spawns = [
    ...quest.cast.map((one) => ({ ...one, in: one.in ?? quest.scenario })),
    ...scenesOf.flatMap((id) => scenarios[id].spawns.map((one) => ({ ...one, in: id }))),
    ...quests.flatMap((other) => other.cast.map((one) => ({ ...one, in: one.in ?? other.scenario }))),
  ]
  const objectNamed = (id) => quest.objects.find((one) => one.id === id)
  const spawnNamed = (id) => spawns.find((one) => one.id === id)
  const speaker = (id) => {
    if (id === 'any-mate') return 'Cualquiera del grupo'
    const spawn = spawnNamed(id)
    return spawn?.person ? personName(spawn.person) : id
  }
  const placeName = (id) => {
    const own = quest.places.some((place) => place.id === id)
    return own ? curated('questPlaces', id) : (placeInfo[`${WORLD}/${id}`]?.name ?? world.arrivals.find((arrival) => arrival.id === id)?.name ?? id)
  }
  const placeAt = (id) => {
    const place = quest.places.find((one) => one.id === id) ?? world.arrivals.find((one) => one.id === id)
    return place ? spot(place) : null
  }
  const members = (ids) => {
    const own = ids.flatMap((id) => quest.cast.filter((one) => [one.id, one.pack, one.herd].includes(id)))
    const found = own.length ? own : ids.flatMap((id) => spawns.filter((one) => one.id === id || one.pack === id))
    if (!found.length) problems.push(`${quest.id}: no hay nadie en ${ids}`)
    return found
  }
  const crowd = (group) => {
    const byKind = new Map()
    group.forEach(({ archetype }) => byKind.set(archetype, (byKind.get(archetype) ?? 0) + 1))
    return listed([...byKind].map(([id, n]) => enemies(id, n)))
  }
  const prompts = (ids) => listed([...new Set(ids.map((id) => objectNamed(id)?.prompt ?? id))].map((prompt) => `«${prompt}»`))
  const times = (ids) => (new Set(ids.map((id) => objectNamed(id)?.prompt)).size === 1 && ids.length > 1 ? ` (${ids.length} veces, en lugares distintos)` : '')
  const optionOf = (choice) => {
    const [object, option] = choice.split('.')
    return { talk: objectNamed(object), option: objectNamed(object).options.find((one) => one.id === option) }
  }

  function objective({ id, wants, optional }) {
    const told = {
      'place.entered': () => [`Llegar ${toThe(placeName(wants.of))}`, placeAt(wants.of)],
      'group.cleared': () => [`Que no quede nadie: ${crowd(members(wants.of))}`, spot(members(wants.of)[0])],
      'object.used': () => [`${prompts(wants.of)}${times(wants.of)}`, spot(objectNamed(wants.of[0]))],
      'work.started': () => [prompts([wants.of]), spot(objectNamed(wants.of))],
      'cargo.delivered': () => {
        const takers = quest.objects.filter((one) => one.kind === 'takes' && wants.of.some((cargo) => one.takes.includes(cargo)))
        return [`${prompts(wants.of)}, y después ${prompts(takers.map((one) => one.id))}`, spot(takers[0])]
      },
      'talk.chosen': () => {
        const { talk, option } = optionOf(wants.of)
        return [`${talk.prompt}, y elegir «${option.text}»`, spot(talk)]
      },
      'shot.fired': () => [wants.at ? `Pegarle un tiro en ${listed(wants.at.parts.map((part) => bodyPart[part]))} a ${enemyName(spawnNamed(wants.at.spawn).archetype)}` : 'Disparar un arma de fuego', wants.at ? spot(spawnNamed(wants.at.spawn)) : null],
      'time.passed': () => [`Esperar ${counted(wants.seconds, ['segundo', 'segundos'])}`, null],
    }[wants.when]()
    return { id, text: told[0], at: told[1], ...(optional && { optional: true }) }
  }

  function effect(order) {
    switch (order.type) {
      case 'barrier.open': return `Se abre: ${curated('barriers', order.barrier)}`
      case 'barrier.close': return `Se cierra: ${curated('barriers', order.barrier)}`
      case 'signal.raise': return `El juego recuerda: ${curated('signals', order.signal)}`
      case 'squad.join': return `${speaker(order.spawn)} entra al grupo`
      case 'squad.leave': return `${speaker(order.spawn)} deja el grupo`
      case 'unit.wound': return `${enemyName(spawnNamed(order.spawn).archetype)} queda herido en ${bodyPart[order.part]}`
      case 'unit.fall': return `Muere: ${enemyName(spawnNamed(order.spawn).archetype)}`
      case 'ground.fall': return 'Se derrumba el suelo y mata a quien esté encima, también al jugador'
      case 'squad.move': return `La pantalla se oscurece y el grupo aparece en ${world.arrivals.some(({ id }) => id === order.arrival) ? placeName(order.arrival) : scenarios['valdelodo-interiors'].arrivals.find(({ id }) => id === order.arrival)?.name ?? placeName(order.arrival)}`
      default: problems.push(`${quest.id}: no sé contar "${order.type}"`)
    }
  }

  const recalled = ({ chosen, signal }) => (chosen ? `elegiste «${chosen}»` : curated('signals', signal))
  const when = (spoken) => (spoken.if ? `Si ${recalled(spoken.if)}` : spoken.unless ? `Si no ${recalled(spoken.unless)}` : null)

  function arrivalsOf(stage) {
    const group = quest.cast.filter((one) => archetypes[one.archetype].side === 'hell' && (!one.during || one.during.includes(stage.id)))
    const moments = new Map()
    for (const one of group) {
      const { afterSeconds = 0, afterFall, withAllies, againAfterSeconds } = one.comes ?? {}
      const isNew = !one.during || one.during[0] === stage.id
      const moment = !isNew ? 'Siguen de la etapa anterior' : !one.comes ? 'Desde el principio' : `${afterSeconds ? `A los ${afterSeconds} s` : 'Al empezar la etapa'}${afterFall ? ' de que cae el anterior' : ''}${withAllies ? `, si quedan ${withAllies} compañeros o más` : ''}${againAfterSeconds ? `, y vuelve a los ${againAfterSeconds} s de morir` : ''}`
      moments.set(moment, [...(moments.get(moment) ?? []), one])
    }
    const inOrder = (moment) => Number(moment.match(/A los (\d+)/)?.[1] ?? 0)
    return [...moments].sort(([a], [b]) => inOrder(a) - inOrder(b)).map(([moment, some]) => ({ when: moment, who: crowd(some) }))
  }

  const usable = (stage) =>
    quest.objects
      .filter((one) => one.kind !== 'scenery' && one.prompt && (!one.during || one.during.includes(stage.id)))
      .map((one) => ({
        id: one.id,
        kind: one.kind,
        prompt: say(one.prompt),
        inside: one.in ? scenarios[one.in].name : null,
        ...(one.seconds && { seconds: one.seconds }),
        ...(one.by && { by: speaker(one.by) }),
        ...(one.slowsTo && { slowsTo: one.slowsTo }),
        ...(one.tires && { tires: one.tires }),
        ...(one.holds && { holds: one.holds }),
        ...(one.salts && { salts: one.salts }),
        ...(one.worth && { worth: one.worth }),
        ...(one.kind === 'talk' && { speaker: personName(curated('speakers', one.id)), says: say(one.says), options: one.options.map(({ id, text, reply }) => ({ id, text: say(text), ...(reply && { reply: say(reply) }) })) }),
      }))

  const stages = quest.stages.map((stage, i) => {
    const guide = guides.quests?.[quest.id]?.stages?.[stage.id]
    if (!guide) problems.push(`falta la guía de ${quest.id}, etapa "${stage.id}"`)
    const goals = stage.objectives.map(objective)
    const following = quest.stages[i + 1]?.id ?? null
    const next = typeof stage.next === 'object' && stage.next !== null
      ? Object.entries(stage.next).map(([goal, to]) => ({ if: goals.find(({ id }) => id === goal).text, to }))
      : [{ to: stage.next === undefined ? following : stage.next }]
    return {
      id: stage.id,
      text: say(stage.text),
      guide: guide ?? null,
      goals,
      any: stage.complete === 'any',
      sameLeg: stage.sameLeg === true,
      next,
      things: usable(stage),
      enemies: arrivalsOf(stage),
      hints: (stage.hints ?? []).map(({ command, says }) => ({ command, says: say(says) })),
      spoken: (stage.spoken ?? []).map((one) => ({ by: one.by.map(speaker), says: say(one.says), when: when(one), inside: one.in ? scenarios[one.in].name : null, inAFight: one.evenInAFight === true })),
      lost: stage.lostIf ? say(stage.lostIf.says) : null,
      onEnter: (stage.onEnter ?? []).map(effect),
      onComplete: (stage.onComplete ?? []).map(effect),
    }
  })
  const own = guides.quests?.[quest.id]
  Object.keys(own?.stages ?? {}).filter((id) => !stages.some((stage) => stage.id === id)).forEach((id) => problems.push(`sobra la guía de ${quest.id}, etapa "${id}"`))

  const tellStep = (action) => {
    const [verb, what] = Object.entries(action)[0]
    switch (verb) {
      case 'goTo': return `Ir ${toThe(placeName(what))}`
      case 'goThrough': {
        const exit = Object.values(scenarios).flatMap(({ exits = [] }) => exits).find(({ id }) => id === what)
        return exit.toScenario === WORLD ? `Salir a ${placeInfo[`${WORLD}/${exit.toArrival}`]?.name ?? 'afuera'}` : `Entrar: ${scenarios[exit.toScenario].name}`
      }
      case 'choose': {
        const { talk, option } = optionOf(what)
        return `${talk.prompt}: «${option.text}»`
      }
      case 'use': case 'start': case 'carry': return objectNamed(what).prompt
      case 'haul': return `${objectNamed(what).prompt} y llevarla por turnos: ${objectNamed(action.to).prompt}`
      case 'deliver': return objectNamed(action.to).prompt
      case 'shoot': return 'Disparar'
      case 'waitFor': return what === 'end' ? 'Aguantar hasta que termine' : `Esperar: ${quest.stages.find(({ id }) => id === what).text}`
      case 'waitForBarrier': return `Esperar que se abra: ${curated('barriers', what)}`
      default: problems.push(`${quest.id}: no sé contar el paso "${verb}"`)
    }
  }
  const routes = walks
    .filter(([, walk]) => walk.quest === quest.id)
    .sort(([a], [b]) => a.length - b.length)
    .map(([id, walk]) => ({ name: curated('routes', id), steps: walk.actions.map(tellStep) }))

  return {
    id: quest.id,
    kind: quest.id.startsWith('detour') ? 'detour' : 'mission',
    number: quest.id.split('-')[1],
    title: say(quest.title),
    summary: own?.summary ?? '',
    fails: own?.fails ?? [],
    requires: quest.requires ?? [],
    startsAt: quest.startsAt ? placeName(quest.startsAt) : null,
    starts: placeAt(quest.startsAt ?? quest.begins),
    beginsAt: placeName(quest.startsAt ?? quest.begins),
    insides: scenesOf.filter((id) => id !== WORLD).map((id) => scenarios[id].name),
    people: [...new Set([...quest.cast.flatMap(({ person }) => person ?? []), ...quest.objects.flatMap(({ kind, id }) => (kind === 'talk' && persons[guides.speakers?.[id]] ? guides.speakers[id] : []))])],
    foes: [...new Set([...quest.cast.map(({ archetype }) => archetype), ...quest.stages.flatMap(({ objectives }) => objectives.flatMap(({ wants }) => (wants.when === 'group.cleared' ? members(wants.of).map(({ archetype }) => archetype) : [])))])].filter((id) => archetypes[id].side === 'hell'),
    arrivals: [...new Set([quest.startsAt, quest.begins, ...quest.stages.flatMap(({ objectives }) => objectives.flatMap(({ wants }) => (wants.when === 'place.entered' ? wants.of : [])))])].filter((id) => id && placeInfo[`${WORLD}/${id}`]),
    stages,
    routes,
  }
}

const told = quests.map(tellQuest)
for (const quest of told) quest.leadsTo = quests.filter(({ requires = [] }) => requires.includes(quest.id)).map(({ id }) => id)

const echoesOf = ({ signal, without, choice, cargo, isLeft }) => ({
  lines: quests.flatMap((quest) =>
    quest.stages.flatMap((stage) =>
      (stage.spoken ?? [])
        .filter((one) => (signal && one.if?.signal === signal) || (without && one.unless?.signal === without) || (choice && one.if?.chosen === choice))
        .map((one) => ({ quest: quest.id, says: one.says })),
    ),
  ),
  charged: ledger.lines.filter(({ when }) => (choice && when.is === 'chosen' && when.of === choice) || (cargo && when.is === (isLeft ? 'leftBehind' : 'delivered') && when.of === cargo)).map(({ text, cents }) => ({ text, cents })),
})
const decisions = guides.decisions.map((decision) => {
  const quest = quests.find(({ id }) => id === decision.quest)
  if (!quest) problems.push(`decisión de una quest que no existe: ${decision.quest}`)
  const raised = quests.flatMap(({ stages }) => stages.flatMap(({ onEnter = [], onComplete = [] }) => [...onEnter, ...onComplete].flatMap(({ signal }) => signal ?? [])))
  const choices = quests.flatMap(({ objects }) => objects.flatMap(({ id, options = [] }) => options.map((option) => `${id}.${option.id}`)))
  for (const { signal, without, choice } of decision.options) {
    if ((signal ?? without) && !raised.includes(signal ?? without)) problems.push(`decisión "${decision.title}": nadie levanta "${signal ?? without}"`)
    if (choice && !choices.includes(choice)) problems.push(`decisión "${decision.title}": no hay opción "${choice}"`)
  }
  return { ...decision, options: decision.options.map((option) => ({ name: option.name, result: option.result, ...echoesOf(option) })) }
})

const inTheFort = new Set(world.regions.find(({ id }) => id === 'first-fort').spawns.flatMap(({ person }) => person ?? []))
const GUARDS = ['gate-guard-gaspar', 'gate-guard-inigo']
const answered = new Set(rules.flatMap(({ followUp }) => followUp?.concept ?? []))
function whoSays(rule) {
  const moods = rule.criteria.filter(({ fact }) => fact === 'speaker.disposition').flatMap(({ value }) => value)
  if (!moods.length) return null
  const isGuard = rule.id.startsWith('fort-gate') || rule.concept.startsWith('speakerNoticed.bridge')
  const known = Object.entries(persons).filter(([id, { temperament }]) => moods.includes(temperament) && (rule.id.startsWith('fort-') ? inTheFort.has(id) && GUARDS.includes(id) === isGuard : rule.id.startsWith('villager') ? inTheFort.has(id) && !GUARDS.includes(id) : id.startsWith('the-') && persons[id].role === 'soldier'))
  return known.length ? listed(known.map(([id]) => personName(id))) : listed(moods.map((mood) => curated('moods', mood)))
}
function turnsFrom(rule) {
  const turn = (some) => some.map((one) => ({ who: whoSays(one), says: one.lines.map(({ id }) => say(lines[id])) }))
  const turns = [turn([rule])]
  const seen = new Set()
  let concept = rule.followUp?.concept
  while (concept && !seen.has(concept)) {
    seen.add(concept)
    const answers = rules.filter((one) => one.concept === concept)
    turns.push(turn(answers))
    concept = answers.find(({ followUp }) => followUp)?.followUp.concept
  }
  return turns
}
const groupOf = (id) => ['fort', 'villager', 'sulfur', 'camp'].find((group) => id.startsWith(`${group}-`)) ?? 'squad'
const talks = rules.filter(({ concept }) => !answered.has(concept)).map((rule) => ({ group: groupOf(rule.id), situation: curated('situations', rule.concept), turns: turnsFrom(rule) }))

const people = Object.entries(persons).map(([id, { name, role }]) => {
  const { bio, name: given } = curated('people', id)
  return { id, name: given ?? name, role, bio: bio ?? '', inTheFort: inTheFort.has(id), quests: told.filter(({ people }) => people.includes(id)).map((quest) => quest.id) }
})

const roaming = (id) => world.regions.map(({ name, spawns = [] }) => ({ name, n: spawns.filter(({ archetype }) => archetype === id).length })).filter(({ n }) => n).sort((a, b) => b.n - a.n)
const foes = Object.values(archetypes)
  .filter(({ side }) => side === 'hell')
  .map((one) => {
    const { name, tip } = curated('enemies', one.id)
    const traits = [
      one.plates && 'De frente no le entra ningún golpe de mano: hay que ir por atrás o por el costado. Los tiros y el fuego sí le entran.',
      one.charge && `Embiste a quien está entre ${String(one.charge.beyond).replace('.', ',')} y ${one.charge.distance} m. En el barro no puede.`,
      one.spit && `Escupe fuego hasta ${one.spit.distance} m, ${one.spit.charges} veces en su vida. Un golpe o un tiro en la cabeza mientras se le hincha el cuello le rompe la mandíbula, y no escupe más.`,
      one.knees && `Parado casi no recibe daño. ${one.knees.blows} golpes bajos en una pierna, o un tiro en ella, lo hacen caer; en el piso, cualquier golpe lo remata.`,
      one.undying && 'Ningún golpe ni bala lo lastima. Solo una quest puede herirlo o matarlo.',
      one.faceShotTicks && `Un tiro en la cara lo frena ${String(one.faceShotTicks / TICKS_PER_SECOND).replace('.', ',')} s.`,
      one.crawl && !one.knees && 'Si pierde una pierna al quedarse sin vida, no muere: se arrastra. Hay que rematarlo.',
      one.unstoppable && !one.undying && 'Los golpes lo lastiman pero no le cortan el ataque.',
    ].filter(Boolean)
    return { id: one.id, name, tip: tip ?? '', health: one.undying ? null : one.health, metres: one.height, speed: one.speedByMood.combat, damage: weapons[one.weapon]?.damage ?? null, traits, regions: roaming(one.id), quests: told.filter((quest) => quest.foes.includes(one.id)).map(({ id }) => id) }
  })

const places = world.regions.map(({ id, name, arrivals = [] }) => ({
  id,
  name,
  places: arrivals.map(({ id: place, name: own, x, y }) => {
    const info = placeInfo[`${WORLD}/${place}`]
    return { id: place, name: info?.name ?? own, about: info?.about ?? '', x, y, story: (info?.story ?? []).map(({ quote }) => quote), quests: told.filter(({ arrivals: ids }) => ids.includes(place)).map((quest) => quest.id) }
  }),
}))

const COMMAND_ORDER = Object.keys(guides.commands)
const controlName = (control) => controlNames[control] ?? control.replace(/^key:(Key|Digit)?/, '').replace('Arrow', 'Flecha ')
const commands = COMMAND_ORDER.map((command) => {
  const own = bindings.filter((one) => one.command === command)
  if (!own.length) problems.push(`el juego ya no tiene la orden "${command}"`)
  const told = (some) => [...new Set(some.map(({ composite, control, interaction }) => (composite ? Object.values(composite).map(controlName).join(' ') : `${interaction?.kind === 'hold' ? 'Mantener ' : ''}${guides.controls?.[control] ?? controlName(control)}`)))]
  return { id: command, ...curated('commands', command), keyboard: told(own.filter(({ composite, control }) => composite || !control.startsWith('pad:'))), pad: told(own.filter(({ control }) => control?.startsWith('pad:'))) }
})
new Set(bindings.map(({ command }) => command)).forEach((command) => COMMAND_ORDER.includes(command) || problems.push(`falta commands."${command}" en data/guides.json`))

for (const mechanic of guides.mechanics) for (const id of mechanic.quests ?? []) if (!quests.some((quest) => quest.id === id)) problems.push(`mecánica "${mechanic.name}": no existe ${id}`)
for (const part of ['enemies', 'people', 'signals', 'barriers', 'questPlaces', 'routes', 'speakers', 'situations'])
  Object.keys(guides[part]).filter((id) => !used.get(part)?.has(id)).forEach((id) => problems.push(`sobra ${part}."${id}" en data/guides.json`))

if (problems.length) {
  console.error(`No se escribió nada. ${problems.length} problemas:\n${[...new Set(problems)].map((one) => `- ${one}`).join('\n')}`)
  process.exit(1)
}

const round = (line) => line.map(([x, y]) => [Math.round(x), Math.round(y)])
const git = (...args) => execFileSync('git', ['-C', game, ...args], { encoding: 'utf8' }).trim()
const wiki = {
  game: { commit: git('rev-parse', '--short', 'HEAD'), date: git('log', '-1', '--format=%cs') },
  quests: told,
  decisions,
  ledger: ledger.lines.map(({ text, cents }) => ({ text, cents })),
  wageCents: ledger.wageCents,
  talks,
  people,
  foes,
  places,
  commands,
  mechanics: guides.mechanics,
  start: guides.start,
  english,
  map: {
    lands: terrain.lands.map(({ outline }) => round(outline)),
    rivers: terrain.cuts.filter(({ kind }) => kind === 'river').map(({ width, line }) => ({ width, line: round(line) })),
    lakes: terrain.pools.filter(({ outline }) => outline).map(({ outline }) => round(outline)),
    roads: terrain.roads.map(({ line }) => round(line)),
  },
}

const path = join(here, 'data/wiki.json')
if (existsSync(path)) {
  const before = new Map(read(path).quests.flatMap(({ id, stages }) => stages.map((stage) => [`${id}/${stage.id}`, JSON.stringify({ ...stage, guide: null })])))
  const changed = told.flatMap(({ id, stages }) => stages.filter((stage) => before.has(`${id}/${stage.id}`) && before.get(`${id}/${stage.id}`) !== JSON.stringify({ ...stage, guide: null })).map((stage) => `${id}/${stage.id}`))
  if (changed.length) console.log(`Cambiaron en el juego, revisá su guía en data/guides.json:\n${changed.map((one) => `- ${one}`).join('\n')}`)
}
writeFileSync(path, `${JSON.stringify(wiki)}\n`)
console.log(`data/wiki.json: ${told.length} quests, ${told.flatMap(({ stages }) => stages).length} etapas, ${talks.length} charlas, ${people.length} personas, del commit ${wiki.game.commit}`)
