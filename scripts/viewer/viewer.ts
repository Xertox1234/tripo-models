// Reusable tutor viewer: any character's GLB with the app's own face-screen and clip code, set up
// as avatarScene.ts does it. Generalised from characters/orb/work/v3/preview.ts.
// URL: index.html?glb=<url>&layout=<url>[&framing=bust]. Without layout, no face is drawn.
// After the first frame it writes window.__preview's state as JSON into <pre id="status">, so a
// headless `chrome --dump-dom` can read it (tests/test_viewer.sh).
// Clip playback follows learning_studio's avatarScene.ts: only `idle` loops, a gesture plays once and
// hands back to idle, face materials are any MeshStandardMaterial named FaceScreen.
// Unlike the app it sets a MeshoptDecoder (optimize.sh output needs one); `extensionsRequired` in the
// status says whether the file needs it, because the app's own loader has none.
import {
  ACESFilmicToneMapping, AnimationAction, AnimationMixer, Box3, CanvasTexture, DirectionalLight, LoopOnce,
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
  renderer.setSize(canvas.clientWidth, canvas.clientHeight, false)
  const scene = new Scene()
  const pmrem = new PMREMGenerator(renderer)
  const room = new RoomEnvironment()
  scene.environment = pmrem.fromScene(room, 0.04).texture
  scene.environmentIntensity = 0.7
  for (const x of [-1.6, 1.6]) {
    const rim = new DirectionalLight(0xbfdcff, 2.4); rim.position.set(x, 1.4, -2); scene.add(rim)
  }
  const camera = new PerspectiveCamera(FOV, canvas.clientWidth / canvas.clientHeight, 0.05, 20)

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

  const required: string[] = [SPEC.clips.idle, ...GESTURES]
  const state = {
    ready: true,
    glb: glbUrl,
    layout: layoutUrl,
    faceMaterials: faceMaterials.length,
    clips: gltf.animations.map((c) => c.name),
    missing: required.filter((c) => !actions.has(c)),
    extensionsRequired: (gltf.parser.json.extensionsRequired ?? []) as string[],
  }

  let speaking = 0
  let firstFrame = true
  const timer = new Timer()
  let time = 0
  renderer.setAnimationLoop(() => {
    timer.update(); const d = Math.min(timer.getDelta(), 0.1); time += d
    mixer.update(d)
    if (face?.update(d, speaking)) faceTexture.needsUpdate = true
    const pulse = 0.5 + 0.5 * Math.sin(time * 14)
    if (face) for (const m of faceMaterials) m.emissiveIntensity = 1.7 * (1 + 0.25 * speaking * pulse)
    renderer.render(scene, camera)
    if (firstFrame) { firstFrame = false; writeStatus(state) }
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
