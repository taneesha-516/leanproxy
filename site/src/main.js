import { createWorld, METHODS } from './world.js'

const $ = (s) => document.querySelector(s)
const root = document.documentElement
const calm = matchMedia('(prefers-reduced-motion: reduce)')

// Characters left after each method, printed by `python site/measure.py`.
const LEFT = [6762, 5360, 4564, 3472, 2576, 2037]

const ENGINES = {
  v2: ['The small model takes it.', 'Listing files is easy work. A small, cheap AI model does it just as well.'],
  v4: ['The medium model takes it.', 'A normal fix needs an AI model that can think, but not the most expensive one.'],
  v8: ['The large model takes it.', 'Planning a big change is hard. This is where the strongest AI model earns its price.'],
}

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x))
const smooth = (x) => x * x * (3 - 2 * x)

// Copy buttons work with or without the 3D world.
for (const button of document.querySelectorAll('[data-copy]')) {
  button.setAttribute('aria-label', `Copy: ${button.dataset.copy}`)
  button.addEventListener('click', async () => {
    const label = button.querySelector('span')
    let word = 'Copied'
    try {
      await navigator.clipboard.writeText(button.dataset.copy)
    } catch {
      getSelection().selectAllChildren(button.querySelector('code'))
      word = 'Selected'
    }
    label.textContent = word
    $('#said').textContent = `${word}: ${button.dataset.copy}`
    setTimeout(() => (label.textContent = 'Copy'), 1600)
  })
}

// Headings rise letter by letter. Screen readers get the whole sentence.
const split = (heading, text = heading.textContent) => {
  heading.setAttribute('aria-label', text)
  let n = 0
  heading.replaceChildren(...text.split(' ').flatMap((word) => {
    const box = document.createElement('span')
    box.ariaHidden = 'true'
    box.className = 'word'
    for (const letter of word) {
      const i = document.createElement('i')
      i.textContent = letter
      i.style.setProperty('--n', n++)
      box.append(i)
    }
    return [box, ' ']
  }))
}
const seen = new IntersectionObserver((list) => {
  for (const { target, isIntersecting } of list) target.classList.toggle('in', isIntersecting)
}, { rootMargin: '-8% 0px' })
for (const heading of document.querySelectorAll('h2')) {
  split(heading)
  seen.observe(heading)
}

let world
try {
  world = createWorld($('#world'))
} catch (error) {
  console.warn('3D is not available, showing the text version.', error)
  root.classList.add('flat')
}

if (world) start(world)

function start(world) {
  const steps = [...document.querySelectorAll('[data-step]')]
  let centres = []
  const measure = () => {
    centres = steps.map((s) => {
      const box = s.getBoundingClientRect()
      return box.top + scrollY + box.height / 2
    })
    // On phones the text is at the bottom of its step, so the scene should be ready there.
    if (innerWidth <= 760) {
      centres = steps.map((s, i) =>
        s.matches('.hero, .engines') ? centres[i] : s.getBoundingClientRect().bottom + scrollY - innerHeight / 2)
    }
    world.resize(innerWidth, innerHeight)
  }
  new ResizeObserver(measure).observe(document.body)
  addEventListener('resize', measure)

  // Scroll position -> story time. 3.5 means halfway between steps 3 and 4.
  const story = () => {
    const y = scrollY + innerHeight / 2
    if (y <= centres[0]) return 0
    for (let i = 1; i < centres.length; i++) {
      if (y < centres[i]) return i - 1 + smooth((y - centres[i - 1]) / (centres[i] - centres[i - 1]))
    }
    return centres.length - 1 + clamp((y - centres.at(-1)) / innerHeight)
  }

  const labels = METHODS.map(({ name, colour }) => {
    const span = document.createElement('span')
    span.textContent = name
    if (colour) span.style.setProperty('--c', colour)
    else span.className = 'pen'
    return $('#labels').appendChild(span)
  })

  const strata = [['#ff9a2e', LEFT.at(-1)], ...METHODS.slice(0, 5).map((m, i) => [m.colour, LEFT[i] - LEFT[i + 1]])]
    .map(([colour, size]) => {
      const bar = document.createElement('i')
      bar.style.background = colour
      $('#strata').append(bar)
      return { bar, size }
    })

  const methods = document.querySelectorAll('.method')
  const chapters = [...document.querySelectorAll('#rail a')]
  const starts = [0, 0.6, 3.6, 4.6, 6.6, 14.5, 15.6] // story time at which each chapter begins

  let engine = 'v4'
  $('#picker').addEventListener('change', (e) => {
    engine = e.target.value
    const [title, text] = ENGINES[engine]
    split($('#picked h2'), title)
    $('#picked p').textContent = text
  })
  // A browser may restore an earlier choice on reload.
  $('#picker :checked').dispatchEvent(new Event('change', { bubbles: true }))

  const pointer = { x: 0, y: 0 }
  addEventListener('pointermove', (e) => {
    pointer.x = e.clientX / innerWidth - 0.5
    pointer.y = e.clientY / innerHeight - 0.5
  })

  let t = null
  let last = 0
  const frame = (now) => {
    requestAnimationFrame(frame)
    const dt = (now - last) / 1000
    last = now
    const goal = story()
    // Reduced motion: show one still picture per step instead of moving between them.
    if (calm.matches) t = Math.round(goal)
    else t = t === null ? goal : t + (goal - t) * (1 - Math.exp(-dt * 7))

    const grown = clamp((t - 1.15) / 0.8)
    const gone = METHODS.slice(0, 5).map((_, i) => clamp((t - 7.55 - i) / 0.75))
    const left = LEFT[0] - gone.reduce((sum, g, i) => sum + g * (LEFT[i] - LEFT[i + 1]), 0)

    root.style.setProperty('--w', `${150 - 100 * clamp(t / 0.6)}%`)
    root.style.setProperty('--mark', clamp((t - 0.7) * 5))
    $('#count').textContent = Math.round(left * grown).toLocaleString('en')
    strata.forEach(({ bar, size }, i) => {
      bar.style.width = `${(100 * size * grown * (i ? 1 - gone[i - 1] : 1)) / LEFT[0]}%`
    })
    methods.forEach((s, i) => s.style.setProperty('--k', Math.min(1, gone[i] * 1.8)))
    const chapter = starts.findLastIndex((s) => t >= s)
    chapters.forEach((a, i) => (i === chapter ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current')))
    const inside = (a, b) => clamp((t - a) * 5) * clamp((b - t) * 5)
    $('#meter').style.opacity = Math.max(inside(1.2, 3.6), inside(7.4, 12.7))

    const canvasOn = 1 - clamp((t - 15.45) * 2.5)
    $('#world').style.opacity = canvasOn
    if (canvasOn > 0) {
      const { spots } = world.draw({ t, now: calm.matches ? 0 : now / 1000, dt: Math.min(0.1, dt), engine, pointer, gone, still: calm.matches })
      spots.forEach(([x, y], i) => {
        // Phones have no room for the second set of labels, and the text names the same four.
        const show = Math.max(inside(6.75, 7.4), i > 4 && innerWidth > 760 ? inside(12.7, 13.4) : 0)
        labels[i].style.opacity = show
        if (show) labels[i].style.transform = `translate(${x}px, ${y}px) translateY(-50%)`
      })
    }
  }
  measure()
  requestAnimationFrame(frame)
}
