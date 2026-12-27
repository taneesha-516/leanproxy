// The 3D world. Everything is drawn from one number, `t` (story time): step 3 is t = 3.
// The prompt is a light bulb. The filament is what the AI needs; the machinery around it is waste.
// Two looks: `parts` are painted metal that can fly apart (built), `pen` is line drawing (coming).
import * as THREE from 'three'
import { LineSegments2 } from 'three/examples/jsm/lines/LineSegments2.js'
import { LineSegmentsGeometry } from 'three/examples/jsm/lines/LineSegmentsGeometry.js'
import { LineMaterial } from 'three/examples/jsm/lines/LineMaterial.js'
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js'
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js'
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js'
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js'

const NIGHT = new THREE.Color('#151619')
const CHALK = new THREE.Color('#d9d4c8')
const AMBER = '#ff9a2e'
const STEEL = '#8b8f98', IRON = '#3a3d45', COAL = '#24262c', BRASS = '#c79a55'

export const METHODS = [
  { name: 'Tidy JSON', colour: '#ff4d3d' },
  { name: 'Remove noise', colour: '#4f8dff' },
  { name: 'Collapse repeats', colour: '#1fc48c' },
  { name: 'Group paths', colour: '#ff86b5' },
  { name: 'Point to duplicates', colour: '#d6e04a' },
  { name: 'Cache marker' },
  { name: 'Test focus' },
  { name: 'Trace trim' },
  { name: 'Long-log cut' },
]

const TAU = Math.PI * 2
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x))
const smooth = (x) => { x = clamp(x); return x * x * (3 - 2 * x) }
const mix = (a, b, k) => a + (b - a) * k
const between = (t, a, b) => clamp((t - a) / (b - a))
const V = (x, y, z) => new THREE.Vector3(x, y, z)

// Same "random" numbers on every visit, so the scene never changes between reloads.
let seed = 7
const rand = (a = 0, b = 1) => {
  seed = (seed * 16807) % 2147483647
  return a + (b - a) * (seed / 2147483647)
}

// ---------- shapes ----------

const move = (geo, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) =>
  geo.applyMatrix4(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(rx, ry, rz)).setPosition(x, y, z))
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d)
const rod = (r, h, sides = 20, top = r) => new THREE.CylinderGeometry(top, r, h, sides)
const tube = (points, r, steps = 24, sides = 8) =>
  new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points), steps, r, sides)
const coil = (r, h, turns, wire, sides = 7) =>
  tube(Array.from({ length: turns * 10 + 1 }, (_, i) => {
    const a = (i / 10) * TAU
    return V(Math.cos(a) * r, (i / (turns * 10) - 0.5) * h, Math.sin(a) * r)
  }), wire, turns * 16, sides)

function gear(r, teeth, h, hole) {
  const shape = new THREE.Shape()
  for (let i = 0; i < teeth * 4; i++) {
    const a = (i / (teeth * 4)) * TAU, q = i % 4 < 2 ? r : r * 0.84
    shape[i ? 'lineTo' : 'moveTo'](Math.cos(a) * q, Math.sin(a) * q)
  }
  shape.holes.push(new THREE.Path().absarc(0, 0, hole, 0, TAU))
  return move(new THREE.ExtrudeGeometry(shape, { depth: h, bevelEnabled: false, curveSegments: 14 }), 0, -h / 2, 0, -Math.PI / 2)
}

const HOLE = 1.2
/** A plate with cut corners and a round hole for the bulb to fall through. */
function plate(w, d, h) {
  const x = w / 2, y = d / 2, c = 0.4
  const shape = new THREE.Shape()
  shape.moveTo(-x + c, -y).lineTo(x - c, -y).lineTo(x, -y + c).lineTo(x, y - c)
    .lineTo(x - c, y).lineTo(-x + c, y).lineTo(-x, y - c).lineTo(-x, -y + c)
  shape.holes.push(new THREE.Path().absarc(0, 0, HOLE, 0, TAU))
  const geo = new THREE.ExtrudeGeometry(shape, { depth: h, curveSegments: 40, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 1 })
  return move(geo, 0, -h / 2, 0, -Math.PI / 2)
}

/** A wall made of crooked tiles. Whole, you see no cracks. Broken, every tile flies alone. */
function shards(w, h, nx, ny, depth) {
  const spot = Array.from({ length: ny + 1 }, (_, j) => Array.from({ length: nx + 1 }, (_, i) => [
    ((i + (i % nx ? rand(-0.36, 0.36) : 0)) / nx - 0.5) * w, ((j + (j % ny ? rand(-0.36, 0.36) : 0)) / ny - 0.5) * h]))
  const out = []
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const a = spot[j][i], b = spot[j][i + 1], c = spot[j + 1][i + 1], d = spot[j + 1][i]
    for (const tri of rand() > 0.5 ? [[a, b, c], [a, c, d]] : [[a, b, d], [b, c, d]]) {
      const shape = new THREE.Shape(tri.map(([x, y]) => new THREE.Vector2(x, y)))
      out.push(new THREE.ExtrudeGeometry(shape, { depth, bevelEnabled: false }).translate(0, 0, -depth / 2))
    }
  }
  return out
}

// ---------- look one: metal that flies apart ----------

const flat = (geo) => {
  const g = geo.index ? geo.toNonIndexed() : geo
  g.deleteAttribute('uv')
  return g
}

/** Teach a three.js material to break: `burst` 0 is whole, 1 is gone. Scrolling back repairs it.
 *  `cap` is the brightest it may get, so that reflections never glow like lamps. */
function breakable(material, cap = 0.85) {
  const burst = { value: 0 }
  material.onBeforeCompile = (shader) => {
    shader.uniforms.burst = burst
    shader.fragmentShader = shader.fragmentShader.replace('#include <opaque_fragment>',
      `outgoingLight = min(outgoingLight, vec3(${cap.toFixed(2)}));\n#include <opaque_fragment>`)
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', `#include <common>
        attribute vec3 aCentre; attribute vec3 aWay; attribute vec2 aLate; uniform float burst;
        mat3 spin(vec3 a, float g) {
          float c = cos(g), s = sin(g), o = 1. - c;
          return mat3(o*a.x*a.x+c, o*a.x*a.y+a.z*s, o*a.z*a.x-a.y*s, o*a.x*a.y-a.z*s, o*a.y*a.y+c, o*a.y*a.z+a.x*s, o*a.z*a.x+a.y*s, o*a.y*a.z-a.x*s, o*a.z*a.z+c);
        }`)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>
        float gone = clamp(burst * (1. + aLate.x) - aLate.x * fract(aLate.y * 7.31), 0., 1.);
        mat3 turn = spin(normalize(aWay.yzx + vec3(.01, .3, .2)), gone * aLate.y);
        objectNormal = turn * objectNormal;`)
      .replace('#include <begin_vertex>', `
        vec3 transformed = aCentre + turn * (position - aCentre) * (1. - smoothstep(.62, 1., gone))
          + aWay * (1. - (1. - gone) * (1. - gone)) - vec3(0., gone * gone * .8, 0.);`)
  }
  material.customProgramCacheKey = () => `breakable ${cap}`
  material.burst = burst
  return material
}

const metal = (extra) => breakable(new THREE.MeshStandardMaterial({ vertexColors: true, metalness: 0.45, roughness: 0.42, ...extra }))

/** Merge [shape, colour, direction?] items into one mesh in which every item can fly on its own. */
function parts(list, { reach = 2.4, lift = 1, late = 0.8, turn = 7, material = metal() } = {}) {
  const geos = list.map(([geo, colour, way]) => {
    const g = flat(geo)
    g.computeBoundingBox()
    const centre = g.boundingBox.getCenter(new THREE.Vector3())
    const out = way ? way.clone() : V(centre.x, 0, centre.z)
    if (out.length() < 0.05) out.set(rand(-1, 1), 0, rand(-1, 1))
    if (!way) out.normalize().multiplyScalar(reach * rand(0.6, 1.3)).add(V(rand(-0.4, 0.4), rand(-0.4, 1) * lift, rand(-0.4, 0.4)))
    const c = new THREE.Color(colour), n = g.attributes.position.count, r = rand(turn * 0.4, turn)
    const fill = (name, values) => {
      const a = new Float32Array(n * values.length)
      for (let i = 0; i < a.length; i++) a[i] = values[i % values.length]
      g.setAttribute(name, new THREE.BufferAttribute(a, values.length))
    }
    fill('color', [c.r, c.g, c.b])
    fill('aCentre', centre.toArray())
    fill('aWay', out.toArray())
    fill('aLate', [late, r])
    return g
  })
  const mesh = new THREE.Mesh(mergeGeometries(geos), material)
  mesh.frustumCulled = false // parts travel outside the box three.js measured
  mesh.burst = (k) => { material.burst.value = k; mesh.visible = k < 0.999 }
  return mesh
}

const glow = (colour, power = 1) => new THREE.MeshBasicMaterial({ color: new THREE.Color(colour).multiplyScalar(power) })

// ---------- look two: a drawing ----------

const penFill = () => new THREE.ShaderMaterial({
  side: THREE.DoubleSide,
  polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1,
  uniforms: { night: { value: NIGHT }, chalk: { value: CHALK } },
  vertexShader: `
    varying vec3 vP; varying vec3 vN;
    void main() {
      vP = position; vN = mat3(modelMatrix) * normal;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);
    }`,
  fragmentShader: `
    uniform vec3 night; uniform vec3 chalk;
    varying vec3 vP; varying vec3 vN;
    float strokes(vec3 way, float gap, float width) {
      float c = dot(vP, way) * gap + sin(dot(vP, way.zxy) * 5.) * .16;
      float soft = fwidth(c);
      return (1. - smoothstep(width, width + soft, abs(fract(c) - .5))) * step(.001, width);
    }
    void main() {
      vec3 n = normalize(gl_FrontFacing ? vN : -vN);
      float light = dot(n, normalize(vec3(.45, .8, .55))) * .5 + .5;
      // On black paper the pen draws the light, not the shadow.
      float one = strokes(vec3(.62, .55, .56), 11., .17 * smoothstep(.55, .95, light));
      vec3 c = mix(night * 1.5, chalk, one * .5);
      gl_FragColor = vec4(c, 1.);
      #include <colorspace_fragment>
    }`,
})

/** Edges drawn twice with a small wobble, like a pen going over a line again. */
function penLines(geo) {
  const p = new THREE.EdgesGeometry(geo, 24).attributes.position
  const a = V(), b = V(), q = V()
  const out = []
  for (let pass = 0; pass < 2; pass++) {
    const wobble = (v, axis) => 0.012 * Math.sin(v.x * 9.7 + v.y * 13.1 + v.z * 11.3 + axis * 2.1 + pass * 2.6)
    for (let i = 0; i < p.count; i += 2) {
      a.fromBufferAttribute(p, i)
      b.fromBufferAttribute(p, i + 1)
      const n = Math.max(1, Math.round(a.distanceTo(b) / 0.4))
      for (let k = 0; k < n; k++) for (const e of [k, k + 1]) {
        q.lerpVectors(a, b, e / n)
        out.push(q.x + wobble(q, 0), q.y + wobble(q, 1), q.z + wobble(q, 2))
      }
    }
  }
  return new LineSegmentsGeometry().setPositions(out)
}

/** `look` is shared by all the pieces of one object. */
const newLook = () => ({ fill: penFill(), line: new LineMaterial({ color: CHALK, linewidth: 1.25 }) })
function pen(geos, look) {
  const geo = mergeGeometries(geos.map(flat))
  return new THREE.Group().add(new THREE.Mesh(geo, look.fill), new LineSegments2(penLines(geo), look.line))
}

// ---------- the prompt: a bulb ----------

const OUTLINE = new THREE.SplineCurve([[0.46, -0.98], [0.5, -0.7], [0.68, -0.25], [1.02, 0.25], [1.16, 0.75], [1.02, 1.25], [0.62, 1.64], [0.3, 1.75], [0.001, 1.77]]
  .map(([x, y]) => new THREE.Vector2(x, y))).getPoints(44)
/** How wide the glass is at a height, so that the machinery stays inside. */
const inside = (y) => OUTLINE.reduce((a, p) => (Math.abs(p.y - y) < Math.abs(a.y - y) ? p : a)).x

function newGlass() {
  const lathe = new THREE.LatheGeometry(OUTLINE, 84).toNonIndexed()
  const p = lathe.attributes.position, n = lathe.attributes.normal
  // Give every small triangle to its nearest crack centre. Each centre becomes one shard.
  const seeds = Array.from({ length: 58 }, () => {
    const o = OUTLINE[Math.floor(rand(2, OUTLINE.length))], a = rand(0, TAU)
    return { at: V(Math.cos(a) * o.x, o.y, Math.sin(a) * o.x), p: [], n: [] }
  })
  const c = V()
  for (let i = 0; i < p.count; i += 3) {
    c.set(0, 0, 0)
    for (let k = 0; k < 3; k++) c.add(V().fromBufferAttribute(p, i + k))
    c.divideScalar(3)
    const home = seeds.reduce((a, s) => (s.at.distanceToSquared(c) < a.at.distanceToSquared(c) ? s : a))
    for (let k = 0; k < 9; k++) { home.p.push(p.array[i * 3 + k]); home.n.push(n.array[i * 3 + k]) }
  }
  const list = seeds.filter((s) => s.p.length).map((s) => {
    const g = new THREE.BufferGeometry()
    g.setAttribute('position', new THREE.Float32BufferAttribute(s.p, 3))
    g.setAttribute('normal', new THREE.Float32BufferAttribute(s.n, 3))
    return [g, '#000', V(s.at.x, s.at.y - 0.5, s.at.z).normalize().multiplyScalar(rand(2, 4.5))]
  })
  // Black, shiny and added to what is behind it: only the reflections show, which is what glass is.
  const material = breakable(new THREE.MeshPhysicalMaterial({
    vertexColors: true, roughness: 0.04, metalness: 0, ior: 1.75, envMapIntensity: 1.5, side: THREE.DoubleSide,
    transparent: true, blending: THREE.AdditiveBlending, depthWrite: false,
  }), 0.42)
  const glass = parts(list, { late: 0.15, turn: 5, material })
  glass.renderOrder = 5
  return glass
}

/** Five machines, one for each method that will rip it out. */
function machines() {
  const [red, blue, green, pink, lime] = METHODS.map((m) => m.colour)
  const ring = (angle, r, y) => [Math.cos(angle) * r, y, Math.sin(angle) * r]

  // 1. Empty scaffolding: takes a lot of room and does nothing.
  const cage = []
  for (let i = 0; i < 10; i++) {
    const a = (i / 10) * TAU
    cage.push([tube([-0.55, -0.1, 0.4, 0.9, 1.3].map((y) => V(...ring(a, inside(y) - 0.13, y))), 0.018, 16, 6), i % 2 ? STEEL : red])
    for (const y of [0.05, 0.62, 1.18]) cage.push([move(box(0.09, 0.09, 0.09), ...ring(a, inside(y) - 0.13, y), 0, -a), i % 2 ? red : BRASS])
  }
  for (const y of [0.05, 0.62, 1.18]) for (let i = 0; i < 5; i++) {
    cage.push([move(new THREE.TorusGeometry(inside(y) - 0.13, 0.026, 6, 12, TAU / 5 - 0.05), 0, y, 0, Math.PI / 2, 0, (i / 5) * TAU), red])
  }

  // 2. Noise: springs, dials and aerials that shake all the time.
  const noise = []
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * TAU + 0.5, r = 0.62
    noise.push([coil(0.085, 0.55, 7, 0.016, 5).translate(...ring(a, r, 0.62)), blue])
    noise.push([rod(0.035, 0.62, 8).translate(...ring(a, r, 0.62)), STEEL])
    noise.push([rod(0.11, 0.07, 14).translate(...ring(a, r, 0.95)), BRASS], [rod(0.11, 0.07, 14).translate(...ring(a, r, 0.3)), blue])
    noise.push([move(rod(0.1, 0.05, 18), ...ring(a + 0.5, 0.66, 0.98), Math.PI / 2, 0, a), IRON])
    noise.push([rod(0.008, 0.36, 5).translate(...ring(a + 0.5, 0.42, 1.24)), STEEL], [new THREE.SphereGeometry(0.03, 8, 8).translate(...ring(a + 0.5, 0.42, 1.43)), blue])
  }

  // 3. The same gear, again and again.
  const repeats = []
  for (let i = 0; i < 15; i++) repeats.push([move(gear(0.36, 14, 0.032, 0.09), 0, -0.92 + i * 0.056, 0, 0, i * 0.12), i % 3 === 2 ? STEEL : green])
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * TAU
    repeats.push([move(gear(0.15, 10, 0.05, 0.05), ...ring(a, 0.4, 0.1)), green], [rod(0.03, 0.2, 8).translate(...ring(a, 0.4, 0.1)), BRASS])
  }

  // 4. Many pipes that all lead to the same place.
  const pipes = []
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * TAU + 0.2, r = i % 2 ? 0.5 : 0.38
    pipes.push([tube([ring(a, 0.34, -0.7), ring(a, 0.38, -0.2), ring(a + 0.15, r + 0.12, 0.35), ring(a + 0.25, r + 0.12, 0.95), ring(a + 0.1, 0.2, 1.36)].map((p) => V(...p)), 0.03, 26, 7), i % 3 ? pink : STEEL])
    pipes.push([rod(0.05, 0.06, 10).translate(...ring(a + 0.19, r + 0.12, 0.55)), BRASS])
  }

  // 5. Twins: the same block twice.
  const twins = []
  for (const s of [-1, 1]) {
    const b = (w, h, d, x, y, z, c) => twins.push([box(w, h, d).translate(s * x, y, s * z), c])
    b(0.34, 0.62, 0.42, 0.52, 0.5, 0, COAL)
    for (let i = 0; i < 6; i++) b(0.38, 0.03, 0.46, 0.53, 0.26 + i * 0.095, 0, i % 2 ? lime : STEEL)
    b(0.2, 0.14, 0.3, 0.5, 0.9, 0, lime)
    b(0.1, 0.1, 0.1, 0.72, 0.5, 0.12, BRASS)
    b(0.1, 0.1, 0.1, 0.72, 0.5, -0.12, lime)
    for (const z of [-0.1, 0, 0.1]) twins.push([rod(0.03, 0.2, 10).translate(s * 0.5, 1.05, z), z ? STEEL : lime])
  }
  return [cage, noise, repeats, pipes, twins].map((list) => parts(list))
}

function newBulb() {
  const group = new THREE.Group()
  const waste = machines()
  const glass = newGlass()

  // The screw cap.
  const cap = []
  for (let i = 0; i < 5; i++) cap.push([move(new THREE.TorusGeometry(0.45 - i * 0.012, 0.062, 10, 44), 0, -1.02 - i * 0.125, 0, Math.PI / 2 + 0.05), BRASS])
  cap.push([rod(0.42, 0.66, 40, 0.46).translate(0, -1.27, 0), '#8f6d39'], [rod(0.13, 0.24, 30, 0.4).translate(0, -1.72, 0), COAL], [rod(0.1, 0.08, 20, 0.13).translate(0, -1.88, 0), STEEL])
  const capMesh = parts(cap, { reach: 2, late: 0.4 })

  // What the AI really needs.
  const heat = new THREE.ShaderMaterial({ // white in the middle of the wire, amber at its edge
    uniforms: { power: { value: 1 }, edge: { value: new THREE.Color(AMBER) } },
    vertexShader: `varying vec3 n; varying vec3 eye;
      void main() { vec4 m = modelViewMatrix * vec4(position, 1.); n = normalMatrix * normal; eye = -m.xyz; gl_Position = projectionMatrix * m; }`,
    fragmentShader: `uniform float power; uniform vec3 edge; varying vec3 n; varying vec3 eye;
      void main() { float f = pow(max(0., dot(normalize(n), normalize(eye))), 3.); gl_FragColor = vec4(mix(edge * vec3(1., .75, .6), vec3(1.5, 1.15, .62), f) * power, 1.); }`,
  })
  const wire = new THREE.Mesh(coil(0.2, 0.95, 8, 0.026, 8).translate(0, 0.66, 0), heat)
  const core = new THREE.Mesh(coil(0.09, 0.8, 12, 0.012, 6).translate(0, 0.66, 0), heat)
  const holder = parts([
    [tube([V(0.07, -0.95, 0), V(0.08, -0.2, 0), V(0.2, 0.1, 0), V(0.2, 0.19, 0)], 0.016, 16, 6), BRASS],
    [tube([V(-0.07, -0.95, 0), V(-0.1, -0.2, 0), V(-0.32, 0.2, 0), V(-0.32, 1, 0), V(0.2, 1.14, 0)], 0.016, 30, 6), BRASS],
  ])
  group.add(...waste, capMesh, glass, wire, core, holder)

  /** broken: 0-1 for each machine. glassGone: 0-1. */
  group.pose = (broken, glassGone, power, now) => {
    waste.forEach((m, i) => m.burst(broken[i]))
    waste[2].rotation.y = now * 0.5
    waste[1].position.y = Math.sin(now * 31) * 0.004
    glass.burst(glassGone)
    capMesh.burst(clamp(glassGone * 1.4 - 0.4))
    holder.burst(capMesh.material.burst.value)
    heat.uniforms.power.value = power
  }
  return group
}

/** Sparks thrown out at the moment a machine is ripped away. */
function newSparks() {
  const count = 420, way = new Float32Array(count * 3)
  for (let i = 0; i < count; i++) {
    const a = rand(0, TAU), r = rand(1.2, 5)
    way.set([Math.cos(a) * r, rand(-1.4, 2.4), Math.sin(a) * r], i * 3)
  }
  const geo = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(way, 3))
  const material = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { k: { value: 0 }, colour: { value: new THREE.Color() }, size: { value: 1 } },
    vertexShader: `uniform float k; uniform float size; varying float a;
      void main() {
        float e = 1. - pow(1. - k, 2.5);
        vec3 p = position * e * .8 - vec3(0., k * k * 1.6, 0.) + normalize(position) * .3;
        a = (1. - k) * smoothstep(0., .12, k) * (.4 + .6 * fract(position.x * 37.));
        vec4 m = modelViewMatrix * vec4(p, 1.);
        gl_Position = projectionMatrix * m;
        gl_PointSize = size * (.02 + .035 * fract(position.z * 53.)) / -m.z;
      }`,
    fragmentShader: `uniform vec3 colour; varying float a;
      void main() { if (length(gl_PointCoord - .5) > .5) discard; gl_FragColor = vec4(colour * a * 2., 1.); }`,
  })
  const points = new THREE.Points(geo, material)
  points.frustumCulled = false
  return points
}

// ---------- the engines ----------

const RED = '#d8170c', YELLOW = '#ffc81f', CHROME = '#cdd2da'

/** The model inside the engine: a dome of linked points that the bulb plugs into. Bigger model, bigger dome. */
function newBrain(count, r, long) {
  const at = []
  for (let i = 0; i < count; i++) {
    const y = (i + 0.5) / count, q = Math.sqrt(1 - y * y), a = i * 2.39996, far = i % 3 ? 1 : 0.8
    at.push(V(Math.cos(a) * q * r * far, y * 1.5 * far, Math.sin(a) * q * long * far))
  }
  const links = []
  at.forEach((p, i) => {
    const near = [...at.keys()].filter((k) => k !== i).sort((a, b) => at[a].distanceToSquared(p) - at[b].distanceToSquared(p))
    for (const k of near.slice(0, 3)) links.push(p, at[k])
  })
  const uniforms = { size: { value: 1 }, time: { value: 0 }, busy: { value: 0 }, power: { value: 1 }, hot: { value: new THREE.Color(AMBER) } }
  const look = (extra) => new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    uniforms: { ...uniforms, extra: { value: extra } },
    // Thinking: light climbs through the points, faster and hotter while the bulb is plugged in.
    vertexShader: `uniform float size, time, busy, power, extra; uniform vec3 hot; varying vec3 c;
      void main() {
        float wave = pow(.5 + .5 * sin(position.y * 5. + position.x * 1.7 - time), 4.);
        c = mix(vec3(.62, .66, .74), hot, max(wave, busy * .6)) * (.45 + wave * (.7 + busy * 1.3)) * power * extra;
        vec4 m = modelViewMatrix * vec4(position, 1.);
        gl_Position = projectionMatrix * m;
        gl_PointSize = size * (.085 + wave * .05) / -m.z;
      }`,
    fragmentShader: 'varying vec3 c; void main() { gl_FragColor = vec4(c, 1.); }',
  })
  const brain = new THREE.Group().add(
    new THREE.Points(new THREE.BufferGeometry().setFromPoints(at), look(1.3)),
    new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(links), look(0.55)))
  brain.position.y = 2.05
  brain.uniforms = uniforms
  return brain
}

/** A racing engine: red cam covers, open intake trumpets, gold exhausts that run into one pipe. */
function newEngine(cylinders) {
  const group = new THREE.Group()
  const paint = metal({ side: THREE.DoubleSide, metalness: 0.5, roughness: 0.34 })
  const rows = cylinders / 2, gap = 1.08, long = rows * gap + 0.3, lean = 0.62
  const pieces = [] // [mesh, direction it moves when the engine opens]
  const add = (list, way) => {
    const piece = parts(list, { material: paint })
    group.add(piece)
    pieces.push([piece, way])
    return piece
  }
  const lengthways = (r, l, sides = 20) => rod(r, l, sides).rotateX(Math.PI / 2)

  const profile = new THREE.Shape()
  profile.moveTo(-0.55, -0.6).lineTo(0.55, -0.6).lineTo(0.95, -0.2).lineTo(0.95, 0.25).lineTo(0.3, 0.8).lineTo(-0.3, 0.8).lineTo(-0.95, 0.25).lineTo(-0.95, -0.2)
  const slab = (depth, z, size = 1) => new THREE.ExtrudeGeometry(profile, { depth, bevelEnabled: false }).scale(size, size, 1).translate(0, 0, z)
  const block = [[slab(long, -long / 2), '#5b606a'], [slab(0.12, long / 2, 1.06), IRON], [slab(0.16, -long / 2 - 0.16, 1.12), COAL]]
  for (let i = 0; i <= rows; i++) block.push([slab(0.07, (i / rows - 0.5) * (long - 0.1) - 0.035, 1.05), STEEL])
  for (const [x, y] of [[-0.8, 0.2], [0.8, 0.2], [-0.8, -0.2], [0.8, -0.2], [-0.45, -0.5], [0.45, -0.5], [0.3, 0.68], [-0.3, 0.68]]) block.push([lengthways(0.05, 0.08, 6).translate(x, y, long / 2 + 0.15), CHROME])
  // The socket that the prompt screws into.
  block.push([rod(0.44, 0.24, 24).translate(0, 1, 0), COAL], [rod(0.36, 0.3, 24).translate(0, 1.25, 0), RED], [new THREE.CylinderGeometry(0.42, 0.42, 0.16, 24, 1, true).translate(0, 1.45, 0), CHROME])
  add(block, V(0, 0, 0))

  // A flat racing sump, so that the engine sits low in the car.
  const sump = [[box(1.35, 0.14, long + 0.25).translate(0, -0.72, 0), STEEL], [box(1.15, 0.24, long).translate(0, -0.9, 0), COAL]]
  for (let i = 0; i < rows * 4; i++) sump.push([box(1.19, 0.2, 0.05).translate(0, -0.92, ((i + 0.5) / (rows * 4) - 0.5) * long), IRON])
  for (let i = 0; i < rows * 3; i++) for (const s of [-1, 1]) sump.push([rod(0.04, 0.1, 8).translate(s * 0.62, -0.6, (i / Math.max(1, rows * 3 - 1) - 0.5) * long), CHROME])
  add(sump, V(0, -0.8, 0))

  const crank = [[lengthways(0.12, long + 0.5, 14), CHROME]]
  for (let i = 0; i < rows; i++) crank.push([lengthways(0.34, 0.12).translate(0.1 * (i % 2 ? 1 : -1), 0, (i - (rows - 1) / 2) * gap), STEEL])
  add(crank, V(0, -0.35, 0))

  const pistons = [], fires = [], wheels = []
  const pistonList = () => [[rod(0.31, 0.26, 24), CHROME], [rod(0.32, 0.03, 24).translate(0, 0.06, 0), IRON], [rod(0.08, 0.8, 10).translate(0, -0.45, 0), STEEL]]
  const pistonMesh = parts(pistonList(), { material: paint })
  const fireGeo = new THREE.SphereGeometry(0.2, 16, 12).scale(1, 0.55, 1)
  const flare = new THREE.LatheGeometry([[0.13, 0], [0.12, 0.35], [0.14, 0.62], [0.2, 0.76], [0.25, 0.8]].map(([x, y]) => new THREE.Vector2(x, y)), 22)
  for (const side of [-1, 1]) {
    const barrels = [], heads = [], exhaust = []
    const bank = V(Math.sin(side * lean), Math.cos(lean), 0)
    // out: away from the middle of the engine. up: along the cylinders.
    const tilt = (geo, up, z = 0, out = 0) => move(geo.translate(side * out, up, 0), 0, 0, z, 0, 0, -side * lean)
    heads.push([tilt(box(0.9, 0.3, long), 1.98), '#5b606a'], [tilt(box(0.94, 0.05, long + 0.04), 2.13), CHROME])
    for (const out of [-0.25, 0.25]) {
      heads.push([tilt(lengthways(0.245, long), 2.2, 0, out), RED])
      for (const end of [-1, 1]) heads.push([tilt(lengthways(0.255, 0.06), 2.2, (end * long) / 2, out), COAL])
      for (let i = 0; i < rows * 3; i++) heads.push([tilt(lengthways(0.254, 0.03), 2.2, ((i + 0.5) / (rows * 3) - 0.5) * long, out), '#9c0f07'])
    }
    heads.push([tilt(rod(0.1, 0.1, 6), 2.47, long / 2 - 0.3, 0.24), YELLOW])
    for (let i = 0; i < rows; i++) {
      const z = (i - (rows - 1) / 2) * gap
      for (let f = 0; f < 7; f++) barrels.push([tilt(new THREE.TorusGeometry(0.43, 0.04, 6, 26).rotateX(Math.PI / 2), 0.85 + f * 0.13, z), f % 2 ? STEEL : CHROME])
      // Spark plug and its yellow lead.
      heads.push([tilt(rod(0.06, 0.24, 10), 2.3, z), COAL], [tilt(tube([V(0, 0, 0), V(0, 0.16, 0), V(side * -0.2, 0.2, 0.1), V(side * -0.46, -0.05, 0.14)], 0.028, 14, 6), 2.4, z), YELLOW])
      heads.push([flare.clone().translate(side * 0.76, 1.62, z), CHROME], [rod(0.15, 0.1, 18).translate(side * 0.76, 1.78, z), RED])
      // Every exhaust is bent on its own way and ends in the same pipe.
      exhaust.push([tube([V(side * 1.3, 1.25, z), V(side * 1.82, 1.12, z), V(side * (1.98 + 0.05 * i), 0.55, z - 0.1), V(side * 1.9, 0.02 + 0.09 * (i % 2), z - 0.55), V(side * 1.72, -0.12, -long / 2 - 0.35)], 0.115, 30, 10), i % 2 ? BRASS : '#d9ad63'])
      exhaust.push([move(rod(0.17, 0.07, 14), side * 1.36, 1.24, z, 0, 0, Math.PI / 2 - side * 0.2), CHROME])
      const guide = new THREE.Group()
      guide.position.z = z
      guide.rotation.z = -side * lean
      const slide = pistonMesh.clone()
      const fire = new THREE.Mesh(fireGeo, glow(AMBER))
      guide.add(slide, fire)
      group.add(guide)
      pistons.push(slide)
      fires.push(fire)
    }
    exhaust.push([rod(0.17, 0.95, 18, 0.27).rotateX(-Math.PI / 2).translate(side * 1.72, -0.12, -long / 2 - 0.75), CHROME])
    add(barrels, bank.clone().multiplyScalar(0.25))
    const head = add(heads, bank.clone().multiplyScalar(0.8))
    add(exhaust, V(side * 0.6, -0.1, 0))
    for (const out of [-0.24, 0.24]) {
      const wheel = parts([[move(gear(0.19, 14, 0.06, 0.05), 0, 0, 0, Math.PI / 2), CHROME]], { material: paint })
      wheel.position.set(side * (Math.sin(lean) * 2.12 + Math.cos(lean) * out), Math.cos(lean) * 2.12 - Math.sin(lean) * out, long / 2 + 0.12)
      head.add(wheel)
      wheels.push(wheel)
    }
  }
  const front = parts([[move(gear(0.46, 26, 0.1, 0.3), 0, 0, 0, Math.PI / 2), CHROME], [lengthways(0.13, 0.2), RED],
    ...Array.from({ length: 10 }, (_, i) => [move(box(0.035, 0.3, 0.05).translate(0, 0.2, 0), 0, 0, 0, 0, 0, (i * TAU) / 10), CHROME])], { material: paint })
  group.add(front)
  const brain = newBrain(cylinders * 13 + 8, 0.95 + rows * 0.16, Math.max(1, long * 0.5))
  group.add(brain)

  group.run = (angle, chosen, open, busy, pixels) => {
    pieces.forEach(([p, way]) => p.position.copy(way).multiplyScalar(open))
    pistons.forEach((p, i) => {
      const phase = angle + (i * TAU * 3) / cylinders
      p.position.y = 1.34 + 0.22 * Math.sin(phase) + open * 0.45
      fires[i].position.y = 1.72 + open * 0.75
      const bang = Math.max(0, Math.sin(phase)) ** 3 * busy * chosen
      fires[i].scale.setScalar(0.001 + bang * 1.4)
      fires[i].material.color.set(AMBER).multiplyScalar(0.6 + bang * 1.4)
    })
    front.position.z = long / 2 + 0.3 + open * 0.7
    front.rotation.z = -angle * 0.6
    wheels.forEach((w, i) => (w.rotation.z = angle * (i % 2 ? 0.3 : -0.3)))
    paint.color.setScalar(mix(0.3, 1, chosen))
    const u = brain.uniforms
    u.size.value = pixels
    u.time.value = angle * 0.9
    u.busy.value = busy * chosen
    u.power.value = mix(0.45, 1, chosen)
  }
  return group
}

/** What the engine does to the bulb: rings of light that climb the glass, one after the other. */
function newScan() {
  const group = new THREE.Group()
  for (let i = 0; i < 4; i++) group.add(new THREE.Mesh(new THREE.TorusGeometry(1, 0.022, 8, 72).rotateX(Math.PI / 2), glow(AMBER)))
  group.pose = (angle, busy) => group.children.forEach((ring, i) => {
    const k = (angle * 0.055 + i / 4) % 1, y = mix(-0.95, 1.7, k)
    ring.position.y = y
    ring.scale.set(inside(y) + 0.06, 1, inside(y) + 0.06)
    ring.material.color.set(AMBER).multiplyScalar(1.5 * busy * Math.sin(k * Math.PI))
  })
  group.children.forEach((ring) => { ring.material.blending = THREE.AdditiveBlending; ring.material.transparent = true; ring.material.depthWrite = false })
  return group
}

// ---------- the server ----------

const GAP_SHUT = 1.02, GAP_OPEN = 3.6
const SERVER_Y = -40

/** Chips, fins and capacitors, placed around the hole. */
function circuit(count, accent) {
  const out = []
  for (let n = 0; n < count;) {
    const x = rand(-2.55, 2.55), z = rand(-1.85, 1.85)
    if (Math.hypot(x, z) < 1.62) continue
    n++
    const kind = rand(), c = rand() < 0.3 ? accent : rand() < 0.5 ? STEEL : IRON
    if (kind < 0.35) out.push([box(rand(0.14, 0.42), 0.07, rand(0.14, 0.36)).translate(x, 0.17, z), rand() < 0.5 ? COAL : c])
    else if (kind < 0.6) out.push([rod(rand(0.04, 0.09), rand(0.1, 0.26), 12).translate(x, 0.22, z), c])
    else if (kind < 0.8) for (let f = 0; f < 5; f++) out.push([box(0.3, 0.2, 0.025).translate(x, 0.22, z + f * 0.055 - 0.11), c])
    else out.push([box(rand(0.3, 0.8), 0.02, 0.025).translate(x, 0.145, z), BRASS])
  }
  return out
}

function newModule(index) {
  const colour = METHODS[index].colour
  const look = colour ? null : newLook()
  const make = (list) => (colour ? parts(list) : pen(list.map((p) => p[0]), look))
  const group = new THREE.Group()
  const still = [[plate(5.8, 4.3, 0.2), COAL], ...circuit(colour ? 54 : 26, colour)]
  const add = (geo, c = colour) => still.push([geo, c])
  for (const x of [-2.7, 2.7]) for (const z of [-1.7, 1.7]) add(rod(0.09, 0.3, 6).translate(x, 0.2, z), STEEL)
  for (let i = 0; i < 28; i++) { // teeth around the hole
    const a = (i / 28) * TAU
    add(move(box(0.14, 0.12, 0.05), Math.cos(a) * 1.38, 0.17, Math.sin(a) * 1.38, 0, -a), i % 2 ? colour : STEEL)
  }
  let work = () => {} // k: 0-1, how far this piece has done its job

  if (index === 0) { // brackets that squeeze
    const jaws = [-1, 1].map((s) => {
      const jaw = make([
        [box(0.26, 0.55, 2.3).translate(s * 0.13, 0.45, 0), colour], [box(0.6, 0.55, 0.24).translate(-s * 0.18, 0.45, 1.04), colour], [box(0.6, 0.55, 0.24).translate(-s * 0.18, 0.45, -1.04), colour],
        ...[-0.6, 0, 0.6].map((z) => [move(rod(0.07, 0.9, 12), s * 0.6, 0.45, z, 0, 0, Math.PI / 2), STEEL]),
      ])
      group.add(jaw)
      return [jaw, s]
    })
    work = (k) => jaws.forEach(([jaw, s]) => (jaw.position.x = s * mix(1.95, 1.3, Math.sin(k * Math.PI))))
  } else if (index === 1) { // brush rollers
    const rollers = [-1, 1].map((s) => {
      const r = make([[move(rod(0.12, 4.9), 0, 0, 0, 0, 0, Math.PI / 2), STEEL],
        ...Array.from({ length: 19 }, (_, i) => [move(gear(0.36, 9, 0.12, 0.05), -2.1 + i * 0.233, 0, 0, i * 0.3, 0, Math.PI / 2), i % 4 === 3 ? COAL : colour])])
      r.position.set(0, 0.52, s * 1.5)
      group.add(r)
      return [r, s]
    })
    work = (k) => rollers.forEach(([r, s]) => (r.rotation.x = s * k * 16))
  } else if (index === 2) { // many rings press into one
    const rings = Array.from({ length: 6 }, (_, i) => {
      const r = make([[gear(1.72, 44, 0.075, 1.36), i % 2 ? colour : STEEL]])
      group.add(r)
      return r
    })
    for (const a of [0.7, 2.4, 3.9, 5.5]) add(rod(0.07, 1.2, 12).translate(Math.cos(a) * 1.85, 0.6, Math.sin(a) * 1.85), STEEL)
    work = (k) => rings.forEach((r, i) => { r.position.y = 0.2 + i * mix(0.2, 0.08, smooth(k)); r.rotation.y = k * (i % 2 ? 2 : -2) })
  } else if (index === 3) { // many pipes, one path
    for (const z of [-1.55, 1.55]) add(move(rod(0.17, 5), 0, 0.32, z, 0, 0, Math.PI / 2))
    const pipes = make(Array.from({ length: 18 }, (_, i) => {
      const s = i < 9 ? -1 : 1, x = -2.1 + (i % 9) * 0.525
      return [tube([V(x, 0, s * 1.55), V(x, 0.4, s * 1.55), V(x, 0.6, s * 1.75), V(x, 0.6, s * 2.1)], 0.085, 14, 10), i % 3 ? colour : STEEL]
    }))
    group.add(pipes)
    work = (k) => (pipes.position.y = mix(0.55, 0.12, smooth(k)))
  } else if (index === 4) { // twins: the second one becomes a pointer
    const twin = () => [[box(0.8, 0.7, 1.8), COAL], ...Array.from({ length: 7 }, (_, i) => [box(0.86, 0.05, 1.86).translate(0, -0.3 + i * 0.1, 0), i % 2 ? STEEL : colour])]
    for (const [g, c] of twin()) add(g.translate(-2.1, 0.5, 0), c)
    const second = make(twin())
    const arrow = make([[move(new THREE.ConeGeometry(0.42, 0.8, 4), 0, 0, 0, 0, 0, Math.PI / 2), colour], [box(0.5, 0.14, 0.2).translate(0.6, 0, 0), STEEL]])
    second.position.set(2.1, 0.5, 0)
    arrow.position.set(1.95, 0.55, 0)
    group.add(second, arrow)
    work = (k) => { second.burst(k); arrow.scale.setScalar(Math.max(0.001, smooth(k * 2 - 1))) }
  } else if (index === 5) { // a flag that marks the place
    const flag = new THREE.Shape().moveTo(0, 0).lineTo(1.4, 0).lineTo(1.05, 0.26).lineTo(1.4, 0.52).lineTo(0, 0.52)
    for (const [x, z] of [[-2.4, 1.6], [1, -1.6]]) { add(rod(0.05, 1.3, 10).translate(x, 0.7, z)); add(new THREE.ExtrudeGeometry(flag, { depth: 0.05, bevelEnabled: false }).translate(x, 0.8, z)) }
  } else if (index === 6) { // a lens over the one failing test
    add(move(new THREE.TorusGeometry(0.6, 0.1, 10, 34), -2.05, 0.7, 0.2, Math.PI / 2)); add(move(rod(0.09, 1.1, 12), -2.05, 0.7, 1.35, Math.PI / 2))
    for (let i = 0; i < 9; i++) add(box(0.7, i === 4 ? 0.6 : 0.16, 0.16).translate(2.15, i === 4 ? 0.4 : 0.2, -1.2 + i * 0.3))
  } else if (index === 7) { // steps that get shorter
    for (let i = 0; i < 6; i++) for (const s of [-1, 1]) add(box(0.95 - i * 0.14, 0.13, 2.7 - i * 0.3).translate(s * (2.1 + i * 0.05), 0.2 + i * 0.14, 0))
  } else { // a long roll, cut
    for (const x of [-2.1, 2.1]) { add(move(rod(0.42, 2.5, 26), x, 0.58, 0, Math.PI / 2)); add(move(rod(0.12, 3, 14), x, 0.58, 0, Math.PI / 2)) }
    for (const z of [-1.62, 1.62]) add(move(gear(0.5, 22, 0.05, 0.1), 0, 0.6, z, Math.PI / 2))
  }
  group.add(make(still))

  if (colour) {
    const lip = new THREE.Mesh(move(new THREE.TorusGeometry(HOLE + 0.02, 0.035, 8, 64), 0, 0.13, 0, Math.PI / 2), glow(colour))
    group.add(lip)
    group.work = (k) => { work(k); lip.material.color.set(colour).multiplyScalar(0.7 + Math.sin(k * Math.PI) * 1.8) }
  } else group.work = work
  group.work(0)
  return group
}

function newServer() {
  const group = new THREE.Group()
  const modules = METHODS.map((_, i) => newModule(i))
  const lidList = (s) => [[plate(6.3, 4.9, 0.34), IRON], [plate(5.6, 4.2, 0.1).translate(0, s * 0.24, 0), COAL],
    ...[-2.6, 2.6].flatMap((x) => [-1.9, 1.9].map((z) => [rod(0.16, 0.16, 6).translate(x, s * 0.24, z), STEEL]))]
  const lid = parts(lidList(1)), foot = parts(lidList(-1))
  const halo = new THREE.Mesh(move(new THREE.TorusGeometry(HOLE + 0.06, 0.04, 8, 64), 0, 0.3, 0, Math.PI / 2), glow(AMBER, 1.3))
  lid.add(halo)

  // The housing: four walls of crooked tiles, plus nine drive bays on the front.
  const tall = GAP_SHUT * 9 + 0.1, W = 6.1, D = 4.7
  const list = []
  const fly = (x, y, z) => V(x * rand(5, 11), y * rand(0.2, 1) + rand(-4, 5), z * rand(5, 12)).add(V(rand(-3, 3), 0, rand(-3, 3)))
  const paint = () => (rand() < 0.75 ? '#2b2e36' : '#31353e')
  for (const s of [-1, 1]) {
    for (const g of shards(W, tall, 7, 11, 0.16)) list.push([g.translate(0, 0, (s * D) / 2), paint(), fly(rand(-0.4, 0.4), 0, s)])
    for (const g of shards(D, tall, 6, 11, 0.16)) list.push([move(g, (s * W) / 2, 0, 0, 0, Math.PI / 2), paint(), fly(s, 0, rand(-0.4, 0.4))])
  }
  const lights = new THREE.Group()
  METHODS.forEach(({ colour }, i) => {
    const y = (4 - i) * GAP_SHUT, z = D / 2 + 0.1
    const front = (g, c) => list.push([g, c, fly(rand(-0.6, 0.6), 0, 1)])
    front(box(5.5, 0.84, 0.12).translate(0, y, z), COAL)
    front(box(0.5, 0.84, 0.16).translate(-2.5, y, z + 0.02), colour ?? '#4a4d55')
    for (let k = 0; k < 14; k++) front(box(0.09, 0.56, 0.06).translate(-1.95 + k * 0.2, y, z + 0.08), k % 5 ? IRON : STEEL)
    front(move(new THREE.TorusGeometry(0.2, 0.035, 6, 16, Math.PI), 2.35, y, z + 0.08, 0, 0, -Math.PI / 2), STEEL)
    for (let k = 0; k < 4; k++) {
      const led = new THREE.Mesh(box(0.13, 0.13, 0.05), glow(k === 0 ? colour ?? '#777' : k === 1 ? AMBER : '#4b4e57', k < 2 ? 1.25 : 1))
      led.position.set(1.15 + k * 0.24, y, z + 0.08)
      lights.add(led)
    }
  })
  const shell = parts(list, { late: 0.9, turn: 9, material: metal({ metalness: 0.6, roughness: 0.38 }) })
  group.add(lid, foot, ...modules, shell, lights)
  group.position.y = SERVER_Y

  group.pose = (t, gone, now) => {
    const open = smooth(between(t, 6.48, 6.99))
    const gap = mix(GAP_SHUT, GAP_OPEN, open)
    modules.forEach((m, i) => {
      m.position.y = (4 - i) * gap - 0.35 * (1 - open)
      m.rotation.y = Math.sin(open * Math.PI) * (i % 2 ? 0.5 : -0.5)
      m.work(gone[i] ?? 0)
    })
    lid.position.y = 4.5 * gap + 0.25 + open * 0.8
    foot.position.y = -4.5 * gap - 0.25
    shell.burst(between(t, 6.42, 6.98))
    lights.visible = t < 6.47
    lights.children.forEach((led, i) => (led.visible = i % 4 !== 1 || Math.sin(now * 9 + i * 5) > -0.3))
  }
  return { group, modules }
}

// ---------- the AI ----------

const AI_Y = -80
function newMind() {
  const group = new THREE.Group()
  group.position.y = AI_Y
  const wave = { value: 0 }, size = { value: 1 }, time = { value: 0 }
  const palette = [AMBER, '#ffffff', ...METHODS.slice(0, 5).map((m) => m.colour)].map((c) => new THREE.Color(c))

  const count = 2600, at = [], colour = []
  for (let i = 0; i < count; i++) {
    const y = 1 - (2 * (i + 0.5)) / count, r = Math.sqrt(1 - y * y), a = i * 2.39996
    const far = i % 5 ? rand(3.6, 4.7) : rand(1.2, 3.4)
    at.push(V(Math.cos(a) * r, y, Math.sin(a) * r).multiplyScalar(far))
    colour.push(palette[i % 3 ? 0 : i % palette.length])
  }
  const cloud = (list) => new THREE.BufferGeometry()
    .setAttribute('position', new THREE.Float32BufferAttribute(list.flatMap((i) => at[i].toArray()), 3))
    .setAttribute('color', new THREE.Float32BufferAttribute(list.flatMap((i) => colour[i].toArray()), 3))
  const look = (extra) => new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexColors: true,
    uniforms: { wave, size, time, power: { value: extra } },
    // Light runs from the middle outwards, then keeps pulsing.
    vertexShader: `uniform float wave, size, time, power; varying vec3 c;
      void main() {
        float d = length(position);
        float lit = smoothstep(0., .8, wave - d), front = exp(-abs(wave - d) * 2.2) * step(.01, wave);
        float pulse = .75 + .25 * sin(d * 3.5 - time * 2.4);
        c = color * (.05 + lit * pulse + front * 1.6) * power;
        vec4 m = modelViewMatrix * vec4(position, 1.);
        gl_Position = projectionMatrix * m;
        gl_PointSize = size * (.045 + front * .06) / -m.z;
      }`,
    fragmentShader: 'varying vec3 c; void main() { gl_FragColor = vec4(c, 1.); }',
  })
  const all = [...at.keys()]
  const links = []
  for (let i = 0; i < count; i += 2) {
    const near = all.filter((k) => k !== i && at[k].distanceToSquared(at[i]) < 0.9)
      .sort((a, b) => at[a].distanceToSquared(at[i]) - at[b].distanceToSquared(at[i]))
    for (const k of [near[1], near[4], near[8]]) if (k !== undefined) links.push(i, k)
  }
  group.add(new THREE.Points(cloud(all), look(1.1)), new THREE.LineSegments(cloud(links), look(0.4)))

  // A dark armour of 500 plates that bursts open when the prompt gets there.
  const ball = new THREE.IcosahedronGeometry(5.1, 4).attributes.position
  const plates = []
  for (let i = 0; i < ball.count; i += 3) {
    const tri = [0, 1, 2].map((k) => V().fromBufferAttribute(ball, i + k))
    const mid = tri.reduce((a, b) => a.clone().add(b)).divideScalar(3)
    const top = tri.map((p) => p.clone().lerp(mid, 0.1).multiplyScalar(1 + (i % 7) * 0.006)), low = top.map((p) => p.clone().multiplyScalar(0.94))
    const [a, b, c] = top, [d, e, f] = low
    const g = new THREE.BufferGeometry().setFromPoints([a, b, c, f, e, d, a, d, b, b, d, e, b, e, c, c, e, f, c, f, a, a, f, d])
    g.computeVertexNormals()
    plates.push([g, rand() < 0.07 ? METHODS[Math.floor(rand(0, 5))].colour : rand() < 0.3 ? IRON : COAL, mid.normalize().multiplyScalar(rand(1.6, 6))])
  }
  const armour = parts(plates, { late: 0.5, turn: 4 })
  group.add(armour)

  group.pose = (t, now, pixels) => {
    wave.value = between(t, 14.86, 15.4) * 6.4
    size.value = pixels
    time.value = now
    armour.burst(0.66 * between(t, 14.62, 15.3))
    group.rotation.y = now * 0.08 + t * 0.6
  }
  return group
}

// ---------- the air ----------

function newDust() {
  const count = 700, p = new Float32Array(count * 3).map(() => rand(-20, 20))
  const material = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false,
    uniforms: { eye: { value: V() }, size: { value: 1 }, colour: { value: CHALK } },
    // The cloud repeats around the camera, so the dust never ends.
    vertexShader: `uniform vec3 eye; uniform float size; varying float a;
      void main() {
        vec3 p = mod(position - eye + 20., 40.) - 20. + eye;
        vec4 m = viewMatrix * vec4(p, 1.);
        gl_Position = projectionMatrix * m;
        gl_PointSize = max(1.5, size * .024 / -m.z);
        a = .4 * smoothstep(20., 6., length(p - eye)) * smoothstep(1., 4., -m.z);
      }`,
    fragmentShader: `uniform vec3 colour; varying float a;
      void main() { gl_FragColor = vec4(colour, a * smoothstep(.5, .3, length(gl_PointCoord - .5)));\n#include <colorspace_fragment>\n}`,
  })
  const points = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(p, 3)), material)
  points.frustumCulled = false
  return points
}

/** Measuring rings, like the scale on an instrument. */
function newDial(y, r, count) {
  const p = []
  for (let i = 0; i < count; i++) {
    const a = (i / count) * TAU, end = r + (i % 10 ? 0.12 : 0.34)
    p.push(Math.cos(a) * r, 0, Math.sin(a) * r, Math.cos(a) * end, 0, Math.sin(a) * end)
  }
  const dial = new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(p, 3)),
    new THREE.LineBasicMaterial({ color: '#7d7a73' }))
  dial.position.y = y
  return dial
}

/** What the metal and the glass reflect: a dark studio with a few long lamps. */
function studio(renderer) {
  const room = new THREE.Scene()
  room.background = new THREE.Color('#0b0c0f')
  const lamp = (w, h, x, y, z, colour, power) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), glow(colour, power))
    m.material.side = THREE.DoubleSide
    m.position.set(x, y, z)
    m.lookAt(0, 0, 0)
    room.add(m)
  }
  lamp(3, 14, -9, 3, 5, '#ffffff', 9)
  lamp(1, 14, -6, 2, 9, '#dfe8ff', 5)
  lamp(2, 12, 10, 1, 2, '#ffd9b0', 6)
  lamp(9, 3, 1, 11, 2, '#ffffff', 9)
  lamp(8, 1.2, 2, -9, 5, '#8fb0ff', 2.5)
  lamp(10, 5, 0, 2, -12, '#aab4cc', 1.6)
  return new THREE.PMREMGenerator(renderer).fromScene(room, 0.01).texture
}

// ---------- the path through the story ----------

const moduleY = (i) => SERVER_Y + (4 - i) * GAP_OPEN
const ENGINE_Y = SERVER_Y + 24 // above the server, which waits below until the engine is done
const ENGINE_X = { v2: -6.8, v4: 0, v8: 6.8 }

// [height, turn, size, lean] of the bulb at each step.
const PROMPT = [
  [0.1, -0.5, 1.3, 0.62], [-0.1, 0.2, 1.15, 0], [0, 1.1, 1.25, 0], [0, 1.8, 1, 0],
  [SERVER_Y + 8.3, 2.4, 0.85, 0], [ENGINE_Y + 6.1, 3.2, 0.72, 0], [ENGINE_Y + 2.45, 6, 0.56, 0], [moduleY(0) + 5, 7, 0.85, 0],
  ...[0, 1, 2, 3, 4].map((i) => [moduleY(i) + 0.35, 8.2 + i * 1.1, 0.85, 0]),
  [moduleY(6.5), 14, 0.85, 0], [moduleY(9) - 4.6, 15, 1.25, 0], [AI_Y - 0.3, 17, 0.5, 0],
]
// [look-at height, distance, orbit, tilt, text beside it (1) or not (0), width that must fit].
const CAMERA = [
  [0.1, 13, 0.25, 0.1, 1, 4.4], [0, 9.5, 0.3, 0.16, 1, 3.2], [0, 9.2, 0.55, 0.2, 1, 3.4], [0, 22, 0.5, 0.22, 1, 11],
  [SERVER_Y + 2.2, 36, 0.6, 0.18, 1, 8], [ENGINE_Y + 1.7, 27, 0.16, 0.2, 0, 19],
  [ENGINE_Y + 1, 15.5, 0.62, 0.26, 1, 6.5], [SERVER_Y + 1.5, 78, 0.5, 0.16, 1, 24],
  ...[0, 1, 2, 3, 4].map((i) => [moduleY(i) + 0.5, 14.5, i % 2 ? -0.42 : 0.5, 0.36, 1, 6.6]),
  [moduleY(6.5) + 0.1, 36, 0.45, 0.28, 1, 9], [moduleY(9) - 4.6, 10, 0.3, 0.12, 1, 3.6], [AI_Y + 0.2, 31, 0.2, 0.12, 1, 13],
]
const along = (list, t) => {
  const i = Math.min(list.length - 1, Math.floor(t)), next = list[Math.min(list.length - 1, i + 1)]
  return list[i].map((v, k) => mix(v, next[k], t - i))
}

export function createWorld(canvas) {
  const renderer = new THREE.WebGLRenderer({ canvas, powerPreference: 'high-performance' })
  renderer.toneMapping = THREE.NoToneMapping // flat, blunt colour; only the filament is brighter than white
  const scene = new THREE.Scene()
  scene.background = NIGHT
  scene.environment = studio(renderer)
  scene.environmentIntensity = 0.9
  const key = new THREE.DirectionalLight('#ffffff', 2.1)
  key.position.set(-4, 8, 7)
  const back = new THREE.DirectionalLight('#7fa2ff', 1.1)
  back.position.set(6, 1, -6)
  const lamp = new THREE.PointLight(AMBER, 6, 9, 1.6)
  scene.add(key, back, lamp)
  const camera = new THREE.PerspectiveCamera(30, 1, 0.5, 260)

  const bulb = newBulb()
  // Step 3: the same bulb three more times. Shared shapes and paint, so they cost almost nothing.
  const copies = [1, 2, 3].map((i) => {
    const copy = new THREE.Group().add(...bulb.children.map((c) => c.clone()))
    copy.position.set(-i * 3.1, 0, -i * 1.7)
    return copy
  })
  const sparks = newSparks()
  // The engines use the shared "random" numbers too. Rewind, so that the server and the AI keep their look.
  const before = seed
  const engines = { v2: newEngine(2), v4: newEngine(4), v8: newEngine(8) }
  seed = before
  const scan = newScan()
  for (const [name, engine] of Object.entries(engines)) engine.position.set(ENGINE_X[name], ENGINE_Y, 0)
  const server = newServer()
  const mind = newMind()
  const dust = newDust()
  const dials = [newDial(-2.9, 3.3, 180), newDial(-2.9, 4.3, 240), newDial(ENGINE_Y - 2.2, 11, 360), newDial(SERVER_Y - 5.6, 6, 240), newDial(AI_Y, 9.5, 360), newDial(AI_Y, 11, 420)]
  scene.add(bulb, ...copies, sparks, scan, ...Object.values(engines), server.group, mind, dust, ...dials)

  const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }))
  const bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), 0.55, 0.55, 0.92)
  composer.addPass(new RenderPass(scene, camera))
  composer.addPass(bloom)
  composer.addPass(new OutputPass())
  // Prepare every shader now, or the page freezes when the engines first appear.
  renderer.compile(scene, camera)

  let w = 1, h = 1, angle = 0, pickX = 0, born = null
  const chosen = { v2: 0, v4: 1, v8: 0 }
  const target = V(), spot = V()
  const toScreen = (x, y, z) => {
    spot.set(x, y, z).project(camera)
    return [((spot.x + 1) / 2) * w, ((1 - spot.y) / 2) * h]
  }

  return {
    resize(width, height) {
      if (w === width && h === height) return
      w = width; h = height
      const ratio = Math.min(devicePixelRatio, 1.5)
      renderer.setPixelRatio(ratio)
      renderer.setSize(w, h, false)
      composer.setPixelRatio(ratio)
      composer.setSize(w, h)
      camera.aspect = w / h
    },
    draw({ t, now, dt, engine, pointer, gone, still }) {
      born ??= now
      const ease = still ? 1 : 1 - Math.exp(-dt * 5)
      const pixels = renderer.domElement.height / (2 * Math.tan(Math.PI / 12))
      pickX += (ENGINE_X[engine] - pickX) * ease

      // The bulb
      const [py, turn, size, lean] = along(PROMPT, t)
      const near = smooth(between(t, 4.95, 5.5)) * (1 - smooth(between(t, 6.3, 6.8)))
      bulb.position.set(pickX * near, py, 0)
      bulb.scale.setScalar(size)
      const idle = still ? 0 : Math.sin(now * 0.5) * 0.18 * (1 - between(t, 5.4, 5.9))
      bulb.rotation.set(0, turn + idle + pointer.x * 0.9 * (1 - clamp(t)), lean)
      bulb.visible = t < 15.35

      // Engines: idle slowly, then open up and run hard while the prompt is plugged in.
      const busy = smooth(between(t, 5.75, 6)) * (1 - smooth(between(t, 6.1, 6.35)))
      angle += dt * (still ? 0 : 1.6 + busy * 13)
      const surge = busy * (0.6 + 0.4 * Math.sin(angle * 2))

      // On arrival the machinery builds itself. It leaves for step 1 and comes back in step 2.
      const intro = still ? 1 : between(now - born, 0.2, 2.6)
      const first = 1 - smooth(between(t, 0.12, 0.85))
      const grown = Math.max(first * intro, between(t, 1.12, 1.95))
      const broken = gone.map((g, i) => Math.max(1 - smooth(grown * 1.8 - (4 - i) * 0.2), g))
      // The glass cracks open to let each machine out, and closes again.
      const busyWith = gone.findIndex((g) => g > 0 && g < 1)
      const crack = busyWith < 0 ? 0 : Math.sin(gone[busyWith] * Math.PI)
      const left = gone.reduce((sum, g) => sum + g, 0) / 5
      bulb.pose(broken, Math.max(crack * 0.13, between(t, 14.5, 14.98)), 1.15 + left * 0.9 + surge * 0.8, still ? 0 : now)
      // The engine works on the bulb: rings of light climb it and the filament flares with every stroke.
      scan.visible = busy > 0.01
      scan.position.copy(bulb.position)
      scan.scale.setScalar(size)
      scan.pose(angle, busy)
      lamp.position.set(bulb.position.x, py + 0.6 * size, 0)
      lamp.intensity = 5 + left * 9 + surge * 10

      const repeat = smooth(between(t, 2.25, 2.95)) * (1 - smooth(between(t, 3.15, 3.6)))
      copies.forEach((copy, i) => {
        copy.visible = repeat > 0.001
        copy.scale.setScalar(Math.max(0.001, size * smooth(repeat * 2 - i * 0.35)))
        copy.rotation.y = bulb.rotation.y
        // Copies are made before the parts hide themselves, so they follow the real bulb.
        copy.children.forEach((c, k) => { c.visible = bulb.children[k].visible; c.rotation.y = bulb.children[k].rotation.y })
      })

      sparks.visible = busyWith >= 0
      if (sparks.visible) {
        sparks.position.set(0, py + 0.4, 0)
        sparks.material.uniforms.k.value = gone[busyWith]
        sparks.material.uniforms.colour.value.set(METHODS[busyWith].colour)
        sparks.material.uniforms.size.value = pixels
      }

      const enter = smooth(between(t, 4.15, 4.7))
      for (const [name, e] of Object.entries(engines)) {
        e.visible = t > 4.15 && t < 6.45
        if (!e.visible) continue
        const on = name === engine ? 1 : 0
        chosen[name] += (on - chosen[name]) * ease
        e.run(angle * (0.35 + chosen[name] * 0.65) + t * 3, chosen[name], smooth(between(t, 5.6, 6)) * (1 - smooth(between(t, 6.1, 6.35))) * chosen[name], busy, pixels * e.scale.x)
        e.rotation.y = 0.6 + (t - 5) * 0.12
        e.position.y = ENGINE_Y + (still ? 0 : Math.sin(angle * 2.3) * 0.02 * busy * on)
        // The engines you did not pick leave, so that the text has room.
        const leave = enter * (1 - smooth(between(t, 6.15, 6.45)))
        const full = leave * mix(0.86 * (1 - smooth(between(t, 5.35, 5.8))), 1, chosen[name])
        e.visible = full > 0.01
        e.scale.setScalar(Math.max(0.01, full))
      }

      dials[2].scale.setScalar(Math.max(0.001, enter * (1 - smooth(between(t, 6.15, 6.45)))))

      server.group.visible = t > 2.9 && t < 14.9
      if (server.group.visible) server.group.pose(t, gone, still ? 0 : now)
      mind.visible = t > 13.4
      if (mind.visible) mind.pose(t, still ? 0 : now, pixels)

      // The camera
      const [ty, far, orbit, tilt, beside, fit] = along(CAMERA, t)
      const phone = w <= 760
      const room = 2 * Math.tan(Math.PI / 12) * camera.aspect * (phone || !beside ? 0.92 : 0.6)
      const d = Math.max(far * (phone ? 1.25 : 1), fit / room)
      const engineView = smooth(between(t, 5.1, 5.9)) * (1 - smooth(between(t, 6.1, 6.7)))
      target.set(pickX * engineView - 3.4 * smooth(between(t, 2.3, 3)) * (1 - smooth(between(t, 3, 3.7))), ty, 0)
      const a = orbit + pointer.x * (still ? 0 : -0.16), e = tilt + pointer.y * (still ? 0 : 0.1)
      // A small shake when something breaks.
      const kick = still ? 0 : (crack * 0.035 + Math.sin(between(t, 6.42, 6.9) * Math.PI) * 0.12 + Math.sin(between(t, 14.6, 15) * Math.PI) * 0.1)
      camera.position.set(
        target.x + Math.sin(a) * Math.cos(e) * d + Math.sin(now * 47) * kick,
        target.y + Math.sin(e) * d + Math.sin(now * 39) * kick, Math.cos(a) * Math.cos(e) * d)
      camera.lookAt(target)
      // Phones: the scene sits above the text, except on the first screen, where it sits below.
      // The open server is tall: on phones it sits lower, clear of the top edge.
      const lower = 0.06 * smooth(between(t, 6.4, 7)) * (1 - smooth(between(t, 7, 7.6)))
      if (phone) camera.setViewOffset(w, h, 0, h * (mix(-0.12, 0.2 * beside, smooth(between(t, 0.1, 0.9))) - lower), w, h)
      else camera.setViewOffset(w, h, -w * 0.2 * beside, 0, w, h)
      camera.updateMatrixWorld()
      dust.material.uniforms.eye.value.copy(target).lerp(camera.position, 0.5)
      dust.material.uniforms.size.value = pixels
      dials.forEach((dial, i) => (dial.rotation.y = (still ? 0 : now * 0.04) * (i % 2 ? -1 : 1) + t * (i % 2 ? -0.4 : 0.4)))
      composer.render()

      return { spots: server.modules.map((m) => toScreen(3, SERVER_Y + m.position.y, 0)) }
    },
  }
}
