// Shard's still portrait for Learning Studio (shard-portrait.webp): the app's own scene set-up and the
// shard's own "full" camera view from characters.ts, so the still lines up with the live robot that
// replaces it. Neutral face, idle clip held at its first frame, transparent background.
// Bundled and shot by portrait.sh. URL: portrait.html?glb=<url>&layout=<url>
import {
  ACESFilmicToneMapping, AnimationMixer, CanvasTexture, DirectionalLight, Mesh, MeshStandardMaterial,
  PerspectiveCamera, PMREMGenerator, Scene, SRGBColorSpace, WebGLRenderer,
} from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { createFaceScreen } from '@tutor/faceScreen'
import { CHARACTER_SPECS } from '@tutor/characters'

const SPEC = CHARACTER_SPECS.shard
const params = new URLSearchParams(location.search)

async function main(): Promise<void> {
  const layout = await (await fetch(params.get('layout')!)).json()
  const canvas = document.getElementById('c') as HTMLCanvasElement
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true })
  renderer.toneMapping = ACESFilmicToneMapping
  renderer.setPixelRatio(window.devicePixelRatio)
  renderer.setSize(canvas.clientWidth, canvas.clientHeight, false)
  const scene = new Scene()
  scene.environment = new PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture
  scene.environmentIntensity = 0.7
  for (const x of [-1.6, 1.6]) {
    const rim = new DirectionalLight(0xbfdcff, 2.4); rim.position.set(x, 1.4, -2); scene.add(rim)
  }
  const view = SPEC.views[(params.get('view') ?? 'full') as 'full' | 'bust']
  const camera = new PerspectiveCamera(26, canvas.clientWidth / canvas.clientHeight, 0.05, 20)
  camera.position.set(...view.from)
  camera.lookAt(...view.at)

  const gltf = await new GLTFLoader().loadAsync(params.get('glb')!)
  scene.add(gltf.scene)

  const faceCanvas = document.createElement('canvas')
  faceCanvas.width = 512
  faceCanvas.height = Math.round(512 / layout.uvAspect)
  const face = createFaceScreen(faceCanvas.getContext('2d')!, faceCanvas.width, faceCanvas.height, layout)
  face.update(1, 0)
  face.update(0, 0)
  const faceTexture = new CanvasTexture(faceCanvas)
  faceTexture.flipY = false
  faceTexture.colorSpace = SRGBColorSpace
  gltf.scene.traverse((o) => {
    if (!(o instanceof Mesh)) return
    const m = o.material
    if (!(m instanceof MeshStandardMaterial) || m.name !== 'FaceScreen') return
    m.emissiveMap = faceTexture; m.emissive.setRGB(1, 1, 1); m.emissiveIntensity = 1.7
    m.envMapIntensity = 0.3; m.needsUpdate = true
  })

  const mixer = new AnimationMixer(gltf.scene)
  const idle = gltf.animations.find((c) => c.name === SPEC.clips.idle)
  if (idle) { const a = mixer.clipAction(idle); a.play(); a.paused = true; mixer.update(0) }
  renderer.setAnimationLoop(() => renderer.render(scene, camera))
}

main().catch((e) => { document.title = `error: ${String(e)}`; console.error(e) })
