// Orb v3 preview: the app's own face-screen code on Orb, set up as avatarScene.ts does it.
import {
  ACESFilmicToneMapping, AnimationAction, AnimationMixer, CanvasTexture, DirectionalLight, LoopOnce,
  LoopRepeat, Mesh, MeshPhysicalMaterial, PerspectiveCamera, PMREMGenerator, Scene, SRGBColorSpace,
  Timer, WebGLRenderer,
} from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { createFaceScreen } from '@tutor/faceScreen'
import { EXPRESSIONS, type Expression } from '@tutor/faces'
import { GESTURES, REST_CLIP, loops, clipAfter, CROSSFADE_SECONDS, type Clip } from '@tutor/avatarMachine'

const params = new URLSearchParams(location.search)
const framing = params.get('framing') === 'bust' ? 'bust' : 'full'
const CAMERA_VIEWS = {
  full: { from: [0.3, 0.5, 2.55], at: [0, 0.43, 0] },
  bust: { from: [0.15, 0.52, 1.5], at: [0, 0.47, 0] },
} as const

async function main(): Promise<void> {
  const layout = await (await fetch('orb.layout.json')).json()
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
  const camera = new PerspectiveCamera(26, canvas.clientWidth / canvas.clientHeight, 0.05, 20)
  const view = CAMERA_VIEWS[framing]
  camera.position.set(...view.from); camera.lookAt(...view.at)

  const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('orb_v3_web.glb')
  scene.add(gltf.scene)

  const faceCanvas = document.createElement('canvas')
  faceCanvas.width = 512
  faceCanvas.height = Math.round(512 / layout.uvAspect)
  const face = createFaceScreen(faceCanvas.getContext('2d')!, faceCanvas.width, faceCanvas.height, layout)
  const faceTexture = new CanvasTexture(faceCanvas)
  faceTexture.flipY = false
  faceTexture.colorSpace = SRGBColorSpace
  const faceMaterials: MeshPhysicalMaterial[] = []
  gltf.scene.traverse((o) => {
    if (o instanceof Mesh && o.material instanceof MeshPhysicalMaterial && o.material.name === 'FaceScreen') {
      const m = o.material
      m.emissiveMap = faceTexture; m.emissive.setRGB(1, 1, 1); m.emissiveIntensity = 1.7
      m.envMapIntensity = 0.3; m.needsUpdate = true; faceMaterials.push(m)
    }
  })

  const mixer = new AnimationMixer(gltf.scene)
  const actions = new Map<string, AnimationAction>()
  for (const clip of gltf.animations) {
    const a = mixer.clipAction(clip)
    const repeat = loops(clip.name as Clip)
    a.setLoop(repeat ? LoopRepeat : LoopOnce, repeat ? Infinity : 1)
    a.clampWhenFinished = !repeat
    actions.set(clip.name, a)
  }
  let current: AnimationAction | undefined
  const play = (name: string): void => {
    const next = actions.get(name); if (!next) return
    current?.fadeOut(CROSSFADE_SECONDS); next.reset().fadeIn(CROSSFADE_SECONDS).play(); current = next
  }
  mixer.addEventListener('finished', (e: { action: AnimationAction }) => {
    if (e.action === current) play(clipAfter(e.action.getClip().name as Clip))
  })
  play(REST_CLIP)

  let speaking = 0
  const timer = new Timer()
  let time = 0
  renderer.setAnimationLoop(() => {
    timer.update(); const d = Math.min(timer.getDelta(), 0.1); time += d
    mixer.update(d)
    if (face.update(d, speaking)) faceTexture.needsUpdate = true
    const pulse = 0.5 + 0.5 * Math.sin(time * 14)
    for (const m of faceMaterials) m.emissiveIntensity = 1.7 * (1 + 0.25 * speaking * pulse)
    renderer.render(scene, camera)
  })

  const ui = document.getElementById('ui')!
  const button = (label: string, fn: () => void): void => {
    const b = document.createElement('button'); b.textContent = label; b.onclick = fn; ui.appendChild(b)
  }
  for (const g of GESTURES) button(g, () => play(g))
  ui.appendChild(document.createElement('br'))
  for (const e of EXPRESSIONS) button(e, () => face.setExpression(e as Expression))
  button('speak on/off', () => { speaking = speaking ? 0 : 1 })

  const required: string[] = [REST_CLIP, ...GESTURES]
  ;(window as any).__preview = {
    ready: true, faceMaterials: faceMaterials.length, gltf, faceCanvas,
    clips: gltf.animations.map((c) => c.name),
    missing: required.filter((c) => !actions.has(c)),
    play, setExpression: (e: Expression) => face.setExpression(e), setGaze: (x: number, y: number) => face.setGaze(x, y),
    setSpeaking: (v: number) => { speaking = v },
  }
}
main().catch((e) => { (window as any).__preview = { error: String(e) }; console.error(e) })
