// Reusable tutor viewer: any character's GLB with the app's own face-screen and clip code, set up
// as avatarScene.ts does it. Generalised from characters/orb/work/v3/preview.ts.
// URL: index.html?glb=<url>&layout=<url>[&framing=bust]. Without layout, no face is drawn.
// More parameters, all optional:
//   w, h      canvas size in CSS pixels (420 and 560); dpr: pixel ratio (1)
//   bg        dark (default) or light: the page colour, with the app's soft pool behind the tutor
//   bloom=1   draw with the app's bloom module; strength, radius, face: its settings
//   speak=1   hold the face at the brightest point of the speaking pulse
//   expression, clip, t   start on this expression; hold this clip at t seconds
// The status adds `bloom`: "off" (not asked for), "on", or "unavailable" (asked for, but the app's
// checkout has no module, or the module declined), `bloomSettings` when on, and `canvas`
// (the drawing buffer's size in device pixels).
//   measure=1  adds a `glow` block to the status: the first frame drawn several ways and compared,
//              each picture laid over the page's base colour (see measureGlow below)
// With the first frame it writes window.__preview's state as JSON into <pre id="status">, so a
// headless `chrome --dump-dom` can read it (tests/test_viewer.sh).
// Clip playback follows learning_studio's avatarScene.ts: only `idle` loops, a gesture plays once and
// hands back to idle, face materials are any MeshStandardMaterial named FaceScreen.
// Unlike the app it sets a MeshoptDecoder (optimize.sh output needs one); `extensionsRequired` in the
// status says whether the file needs it, because the app's own loader has none.
import {
  ACESFilmicToneMapping, AnimationAction, AnimationMixer, Box3, CanvasTexture, DirectionalLight, Light, LoopOnce,
  LoopRepeat, Mesh, MeshStandardMaterial, PerspectiveCamera, PMREMGenerator, Scene, SRGBColorSpace,
  Timer, Vector3, WebGLRenderer,
} from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { createFaceScreen } from '@tutor/faceScreen'
import { EXPRESSIONS, type Expression } from '@tutor/faces'
import { GESTURES, CROSSFADE_SECONDS } from '@tutor/avatarMachine'
import { CHARACTER_SPECS, clipLoops } from '@tutor/characters'
import { createTutorBloom, type BloomSettings, type TutorBloom } from '@tutor-bloom'

const SPEC = CHARACTER_SPECS.robot // standard clip names: idle plus the six gestures

const params = new URLSearchParams(location.search)
const glbUrl = params.get('glb')
const layoutUrl = params.get('layout')
const framing = params.get('framing') === 'bust' ? 'bust' : 'full'
// Optional: start on this expression, so a headless screenshot can show each one.
const startExpression = params.get('expression')
// Optional: hold this clip at t seconds (paused), so a headless screenshot can show a pose.
const holdClip = params.get('clip')
const holdTime = Number(params.get('t') ?? '0')
const FOV = 26

// A number from the URL, or the fallback when it is missing or not a number.
function numberParam(name: string, fallback: number): number {
  const raw = params.get(name)
  const value = raw === null || raw === '' ? NaN : Number(raw)
  return Number.isFinite(value) ? value : fallback
}
const width = Math.max(1, numberParam('w', 420))
const height = Math.max(1, numberParam('h', 560))
const pixelRatio = Math.max(0.25, numberParam('dpr', 1))
const light = params.get('bg') === 'light'
const wantBloom = params.get('bloom') === '1'
const bloomSettings: BloomSettings = {
  strength: numberParam('strength', 0.07),
  radius: numberParam('radius', 0.1),
  face: numberParam('face', 1),
}
const holdSpeaking = params.get('speak') === '1'
const measure = params.get('measure') === '1'
// The page colours, and the pool of the theme's glow colour the app puts behind a full-body tutor
// (tutor-avatar.css; the glow is --t-glow of its midnight and frost themes).
const PAGE = light ? '#f5f7fb' : '#1d2230'
const PAGE_RGB = light ? [245, 247, 251] : [29, 34, 48]
const POOL = light ? 'rgba(31, 95, 209, 0.16)' : 'rgba(143, 194, 255, 0.38)'

function writeStatus(state: Record<string, unknown>): void {
  const pre = document.getElementById('status')
  if (pre) pre.textContent = JSON.stringify(state)
}

// Frame the model's bounding box from the front (+Z in glTF), slightly right and above, as Orb's
// fixed views did: the whole body for "full", the top 60% (head and shoulders) for "bust".
function frame(camera: PerspectiveCamera, box: Box3): void {
  const size = box.getSize(new Vector3())
  const centre = box.getCenter(new Vector3())
  const height = framing === 'bust' ? size.y * 0.6 : size.y
  const targetY = framing === 'bust' ? box.max.y - height / 2 : centre.y
  const halfFov = (FOV * Math.PI) / 360
  const fitHeight = (height * 1.15) / 2 / Math.tan(halfFov)
  const fitWidth = (Math.max(size.x, 0.01) * 1.15) / 2 / Math.tan(halfFov) / camera.aspect
  const distance = Math.max(fitHeight, fitWidth) + size.z / 2
  camera.position.set(centre.x + distance * 0.12, targetY + distance * 0.03, centre.z + distance)
  camera.near = distance / 50
  camera.far = distance * 10
  camera.updateProjectionMatrix()
  camera.lookAt(centre.x, targetY, centre.z)
}

async function main(): Promise<void> {
  if (!glbUrl) throw new Error('no ?glb=<url> given')
  const layout = layoutUrl ? await (await fetch(layoutUrl)).json() : null
  const canvas = document.getElementById('c') as HTMLCanvasElement
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true })
  renderer.toneMapping = ACESFilmicToneMapping
  canvas.style.width = `${width}px`
  canvas.style.height = `${height}px`
  document.body.style.background = PAGE
  if (light) document.body.style.color = '#333'
  if (framing === 'full') {
    canvas.style.background = `radial-gradient(ellipse 62% 55% at 50% 46%, ${POOL}, transparent 72%)`
  }
  renderer.setPixelRatio(pixelRatio)
  // resize=1: start on a canvas of another size and shape, and take the asked size only once the
  // glow exists. That is the order the app works in, and it exercises the glow's own resize.
  const resizeAfter = params.get('resize') === '1'
  if (resizeAfter) renderer.setSize(Math.max(1, Math.round(width / 2)), Math.max(1, Math.round(height / 3)), false)
  else renderer.setSize(width, height, false)
  const scene = new Scene()
  const pmrem = new PMREMGenerator(renderer)
  const room = new RoomEnvironment()
  scene.environment = pmrem.fromScene(room, 0.04).texture
  scene.environmentIntensity = 0.7
  for (const x of [-1.6, 1.6]) {
    const rim = new DirectionalLight(0xbfdcff, 2.4); rim.position.set(x, 1.4, -2); scene.add(rim)
  }
  const camera = new PerspectiveCamera(FOV, width / height, 0.05, 20)

  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(glbUrl)
  scene.add(gltf.scene)
  gltf.scene.updateMatrixWorld(true)
  frame(camera, new Box3().setFromObject(gltf.scene))

  const faceCanvas = document.createElement('canvas')
  faceCanvas.width = 512
  faceCanvas.height = Math.round(512 / (layout?.uvAspect ?? 1))
  const face = layout ? createFaceScreen(faceCanvas.getContext('2d')!, faceCanvas.width, faceCanvas.height, layout) : null
  if (face && startExpression && (EXPRESSIONS as string[]).includes(startExpression)) {
    face.setExpression(startExpression as Expression)
    face.update(1, 0) // finish the swap now: headless screenshots come after only a few frames
    face.update(1, 0)
  }
  const faceTexture = new CanvasTexture(faceCanvas)
  faceTexture.flipY = false
  faceTexture.colorSpace = SRGBColorSpace
  const faceMaterials: MeshStandardMaterial[] = []
  gltf.scene.traverse((o) => {
    if (!(o instanceof Mesh)) return
    const materials: unknown[] = Array.isArray(o.material) ? o.material : [o.material]
    for (const m of materials) {
      if (!(m instanceof MeshStandardMaterial) || m.name !== 'FaceScreen' || faceMaterials.includes(m)) continue
      if (face) { m.emissiveMap = faceTexture; m.emissive.setRGB(1, 1, 1); m.emissiveIntensity = 1.7 }
      m.envMapIntensity = 0.3; m.needsUpdate = true; faceMaterials.push(m)
    }
  })

  const mixer = new AnimationMixer(gltf.scene)
  const actions = new Map<string, AnimationAction>()
  for (const clip of gltf.animations) {
    const a = mixer.clipAction(clip)
    const repeat = clipLoops(SPEC, clip.name)
    a.setLoop(repeat ? LoopRepeat : LoopOnce, repeat ? Infinity : 1)
    a.clampWhenFinished = !repeat
    actions.set(clip.name, a)
  }
  let current: AnimationAction | undefined
  const play = (name: string): void => {
    const next = actions.get(name); if (!next) return
    if (next === current) { next.reset().play(); return }
    current?.fadeOut(CROSSFADE_SECONDS); next.reset().fadeIn(CROSSFADE_SECONDS).play(); current = next
  }
  mixer.addEventListener('finished', (e: { action: AnimationAction }) => {
    if (e.action === current) play(SPEC.clips.idle)
  })
  const held = holdClip ? actions.get(holdClip) : undefined
  if (held) {
    held.reset().play()
    held.time = Number.isFinite(holdTime) ? holdTime : 0
    held.paused = true
    current = held
  } else {
    play(SPEC.clips.idle)
  }

  // Bloom only when asked for. The module may decline (it returns nothing on a GPU that cannot do
  // it) or throw; either way the viewer draws plainly and says so, as the app would.
  let bloom: TutorBloom | undefined
  if (wantBloom) {
    try {
      bloom = createTutorBloom(renderer, scene, camera, bloomSettings, faceMaterials)
    } catch (e) {
      console.error(e)
    }
  }
  if (resizeAfter) {
    renderer.setSize(width, height, false)
    bloom?.setSize(width, height)
  }
  const draw = (): void => { if (bloom) bloom.render(); else renderer.render(scene, camera) }

  // The numbers behind the bloom tests. The same frame is drawn several ways, one after the other
  // with nothing moving in between, and read back from the canvas. A canvas pixel is premultiplied,
  // so over the page it shows as rgb + (1 - alpha) * page.
  //   outside     pixels outside the outline (alpha 0 in the plain picture) that the glow changes
  //               by more than 4/255 in any channel
  //   edge        how many of those lie on the canvas's outermost row or column (a cut-off glow)
  //   bodyDelta   mean change, 0 to 1, inside the outline further than 5% of the canvas height
  //               from anything the emission-only picture lights; bodyPixels: how many such pixels
  //               (Shard's seams leave no body pixel further away than that)
  //   strayDelta  largest difference between the plain picture and a bloom frame when no material
  //               emits anything: light and reflections on the body must not get into the glow
  //   coreRatio   brightness of the brightly lit pixels with the glow, divided by without
  //   baseDelta   largest difference, 0 to 255, between plain pictures taken before and after a
  //               bloom frame (the bloom must leave the scene as it found it)
  //   zeroDelta   largest difference between the plain picture and a bloom frame at strength 0
  // With bloom not on, the plain picture is compared with itself.
  const measureGlow = (): Record<string, number> => {
    const gl = renderer.getContext()
    const w = canvas.width
    const h = canvas.height
    const grab = (drawIt: () => void): Uint8Array => {
      drawIt()
      const pixels = new Uint8Array(w * h * 4)
      gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, pixels)
      return pixels
    }
    const plain = (): void => renderer.render(scene, camera)
    const before = grab(plain)
    const on = grab(draw)
    const after = grab(plain)
    let zero = before
    if (bloom) {
      const none = createTutorBloom(renderer, scene, camera, { ...bloomSettings, strength: 0 }, faceMaterials)
      if (none) { zero = grab(() => none.render()); none.dispose() }
    }
    // The viewer's own emission-only picture: every light and the environment at 0, then put back.
    const lights: Light[] = []
    scene.traverse((o) => { if (o instanceof Light) lights.push(o) })
    const intensities = lights.map((l) => l.intensity)
    const environment = scene.environmentIntensity
    for (const l of lights) l.intensity = 0
    scene.environmentIntensity = 0
    const emission = grab(plain)
    lights.forEach((l, i) => { l.intensity = intensities[i] })
    scene.environmentIntensity = environment
    // Nothing emitting: the bloom frame must then be the plain one.
    const emitters: MeshStandardMaterial[] = []
    scene.traverse((o) => {
      if (!(o instanceof Mesh)) return
      for (const m of (Array.isArray(o.material) ? o.material : [o.material]) as unknown[]) {
        if (m instanceof MeshStandardMaterial && !emitters.includes(m)) emitters.push(m)
      }
    })
    const emitting = emitters.map((m) => m.emissiveIntensity)
    for (const m of emitters) m.emissiveIntensity = 0
    const darkPlain = grab(plain)
    const darkOn = grab(draw)
    emitters.forEach((m, i) => { m.emissiveIntensity = emitting[i] })

    const over = (pixels: Uint8Array, i: number, c: number): number =>
      pixels[i + c] + (1 - pixels[i + 3] / 255) * PAGE_RGB[c]
    const largest = (a: Uint8Array, b: Uint8Array): number => {
      let most = 0
      for (let i = 0; i < a.length; i++) most = Math.max(most, Math.abs(a[i] - b[i]))
      return most
    }
    // lit[y][x] summed from the corner, so "any lit pixel within reach" is four look-ups.
    const sums = new Uint32Array((w + 1) * (h + 1))
    let outside = 0, edge = 0, coreOn = 0, coreOff = 0
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        const i = (y * w + x) * 4
        const lit = Math.max(emission[i], emission[i + 1], emission[i + 2])
        sums[(y + 1) * (w + 1) + x + 1] =
          (lit > 0.05 * 255 ? 1 : 0) + sums[y * (w + 1) + x + 1] + sums[(y + 1) * (w + 1) + x] - sums[y * (w + 1) + x]
        if (lit > 0.5 * 255) {
          for (let c = 0; c < 3; c++) { coreOn += over(on, i, c); coreOff += over(before, i, c) }
        }
        if (before[i + 3] !== 0) continue
        let changed = false
        for (let c = 0; c < 3; c++) if (Math.abs(over(on, i, c) - over(before, i, c)) > 4) changed = true
        if (!changed) continue
        outside++
        if (x === 0 || y === 0 || x === w - 1 || y === h - 1) edge++
      }
    }
    const reach = Math.round(h * 0.05)
    let bodyChange = 0, bodyPixels = 0
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        const i = (y * w + x) * 4
        if (before[i + 3] !== 255) continue
        const x0 = Math.max(0, x - reach), x1 = Math.min(w, x + reach + 1)
        const y0 = Math.max(0, y - reach), y1 = Math.min(h, y + reach + 1)
        const near = sums[y1 * (w + 1) + x1] - sums[y0 * (w + 1) + x1] - sums[y1 * (w + 1) + x0] + sums[y0 * (w + 1) + x0]
        if (near > 0) continue
        bodyPixels++
        for (let c = 0; c < 3; c++) bodyChange += Math.abs(on[i + c] - before[i + c]) / 255 / 3
      }
    }
    return {
      outside, edge,
      bodyDelta: bodyPixels ? bodyChange / bodyPixels : 0, bodyPixels,
      coreRatio: coreOff ? coreOn / coreOff : 1,
      strayDelta: largest(darkPlain, darkOn),
      baseDelta: largest(before, after),
      zeroDelta: largest(before, zero),
    }
  }

  const required: string[] = [SPEC.clips.idle, ...GESTURES]
  const state: Record<string, unknown> = {
    bloom: !wantBloom ? 'off' : bloom ? 'on' : 'unavailable',
    ...(bloom ? { bloomSettings } : {}),
    canvas: [canvas.width, canvas.height],
    ...(resizeAfter ? { resized: true } : {}),
    ready: true,
    glb: glbUrl,
    layout: layoutUrl,
    faceMaterials: faceMaterials.length,
    clips: gltf.animations.map((c) => c.name),
    missing: required.filter((c) => !actions.has(c)),
    extensionsRequired: (gltf.parser.json.extensionsRequired ?? []) as string[],
  }

  let speaking = holdSpeaking ? 1 : 0
  const timer = new Timer()
  let time = 0
  // Moves the clip and the face on by d seconds.
  const step = (d: number): void => {
    time += d
    mixer.update(d)
    if (face?.update(d, speaking)) faceTexture.needsUpdate = true
    const pulse = holdSpeaking ? 1 : 0.5 + 0.5 * Math.sin(time * 14)
    if (face) for (const m of faceMaterials) m.emissiveIntensity = 1.7 * (1 + 0.25 * speaking * pulse)
  }
  // The first frame is drawn here and now, not in the animation loop, and the status written with
  // it: a headless Chrome often dumps the page before the loop's first turn. If drawing or
  // measuring throws, the status says so.
  try {
    step(0)
    if (measure) state.glow = measureGlow()
    draw()
    writeStatus(state)
  } catch (e) {
    writeStatus({ ready: false, error: String(e) })
    console.error(e)
  }
  renderer.setAnimationLoop(() => {
    timer.update()
    step(Math.min(timer.getDelta(), 0.1))
    draw()
  })

  const ui = document.getElementById('ui')!
  const button = (label: string, fn: () => void): void => {
    const b = document.createElement('button'); b.textContent = label; b.onclick = fn; ui.appendChild(b)
  }
  for (const g of GESTURES) button(g, () => play(g))
  if (face) {
    ui.appendChild(document.createElement('br'))
    for (const e of EXPRESSIONS) button(e, () => face.setExpression(e as Expression))
    button('speak on/off', () => { speaking = speaking ? 0 : 1 })
  }

  ;(window as any).__preview = {
    ...state, gltf, faceCanvas, play,
    setExpression: (e: Expression) => face?.setExpression(e),
    setGaze: (x: number, y: number) => face?.setGaze(x, y),
    setSpeaking: (v: number) => { speaking = v },
  }
}

main().catch((e) => {
  const state = { ready: false, error: String(e) }
  ;(window as any).__preview = state
  writeStatus(state)
  console.error(e)
})
