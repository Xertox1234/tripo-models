// One review sheet per character, drawn with the app's own tutor code (faceScreen, FACES, tutorBloom,
// the robot kit's room and rim lights): a bloom row at several strengths on the app's dark and light
// page colours, every face expression in the bust view, and every clip sampled at 6 moments.
// Bundled and run by review.sh: the page POSTs the PNG to /result (errors to /error, progress to /log)
// on review_server.py, which writes the file; review.sh then closes Chrome.
// URL: review.html?glb=<url>&layout=<url>&app=<character key or ''>&name=<title>&strengths=0,0.4,0.8
import {
  ACESFilmicToneMapping, AnimationMixer, Box3, CanvasTexture, DirectionalLight, Mesh, MeshStandardMaterial,
  PerspectiveCamera, PMREMGenerator, Scene, SRGBColorSpace, WebGLRenderer,
} from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { createFaceScreen } from '@tutor/faceScreen'
import { EXPRESSIONS } from '@tutor/faces'
import { CHARACTER_SPECS } from '@tutor/characters'
import { createTutorBloom, supportsBloom } from '@tutor/tutorBloom'

type View = { from: [number, number, number]; at: [number, number, number] }
const params = new URLSearchParams(location.search)
const log: string[] = []
const post = (path: string, body: BodyInit): Promise<Response> => fetch(path, { method: 'POST', body })
const say = (s: string): void => { void post('/log', s) }

async function main(): Promise<void> {
  const layout = await (await fetch(params.get('layout')!)).json()
  const glbUrl = params.get('glb')!
  const glbBytes = (await (await fetch(glbUrl)).arrayBuffer()).byteLength
  const strengths = (params.get('strengths') ?? '0,0.4,0.8').split(',').map(Number)
  const radius = Number(params.get('radius') ?? '0.4')
  const faceBloom = Number(params.get('faceBloom') ?? '0.5')

  const gl = document.getElementById('gl') as HTMLCanvasElement
  const renderer = new WebGLRenderer({ canvas: gl, antialias: true, alpha: true, preserveDrawingBuffer: true })
  renderer.toneMapping = ACESFilmicToneMapping
  renderer.setPixelRatio(1)
  const scene = new Scene()
  scene.environment = new PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture
  scene.environmentIntensity = 0.7
  for (const x of [-1.6, 1.6]) {
    const rim = new DirectionalLight(0xbfdcff, 2.4); rim.position.set(x, 1.4, -2); scene.add(rim)
  }
  say('page started')
  const gltf = await new GLTFLoader().loadAsync(glbUrl)
  say('model loaded')
  scene.add(gltf.scene)
  let tris = 0
  gltf.scene.traverse((o) => {
    if (o instanceof Mesh) tris += (o.geometry.index ? o.geometry.index.count : o.geometry.attributes.position.count) / 3
  })

  // views: the app's own when the character is in the app, else framed from the model's size
  const app = params.get('app') ?? ''
  const spec = app && app in CHARACTER_SPECS ? CHARACTER_SPECS[app as keyof typeof CHARACTER_SPECS] : undefined
  const box = new Box3().setFromObject(gltf.scene)
  const h = box.max.y - box.min.y
  const views: Record<'full' | 'bust', View> = spec ? spec.views as Record<'full' | 'bust', View> : {
    full: { from: [0.3 * h, 0.55 * h, 3.0 * h], at: [0, 0.5 * h, 0] },
    bust: { from: [0.15 * h, 0.82 * h, 1.5 * h], at: [0, 0.8 * h, 0] },
  }
  log.push(spec ? `views: app "${app}"` : 'views: framed from model height (not in the app yet)')

  // face screen, as the app sets it up for the robot kit
  const faceCanvas = document.createElement('canvas')
  faceCanvas.width = 512
  faceCanvas.height = Math.round(512 / layout.uvAspect)
  const faceCtx = faceCanvas.getContext('2d')!
  const faceTexture = new CanvasTexture(faceCanvas)
  faceTexture.flipY = false
  faceTexture.colorSpace = SRGBColorSpace
  const faceMaterials: MeshStandardMaterial[] = []
  gltf.scene.traverse((o) => {
    if (!(o instanceof Mesh)) return
    const m = o.material
    if (!(m instanceof MeshStandardMaterial) || m.name !== 'FaceScreen') return
    m.emissiveMap = faceTexture; m.emissive.setRGB(1, 1, 1); m.emissiveIntensity = 1.7
    m.envMapIntensity = 0.3; m.needsUpdate = true
    faceMaterials.push(m)
  })
  if (!faceMaterials.length) log.push('WARNING: no FaceScreen material')
  const showFace = (e: string): void => {
    const f = createFaceScreen(faceCtx, faceCanvas.width, faceCanvas.height, layout, () => 0.999)
    f.setExpression(e as Parameters<typeof f.setExpression>[0])
    f.update(0.1, 0); f.update(0.1, 0); f.update(0.05, 0)
    faceTexture.needsUpdate = true
  }

  const mixer = new AnimationMixer(gltf.scene)
  const clipNames = gltf.animations.map((c) => c.name)
  const idleName = spec?.clips.idle ?? (clipNames.includes('idle') ? 'idle' : clipNames[0])
  const pose = (name: string, t: number): void => {
    mixer.stopAllAction()
    const clip = gltf.animations.find((c) => c.name === name)
    if (!clip) return
    const a = mixer.clipAction(clip); a.reset(); a.play(); mixer.setTime(t * clip.duration)
  }

  const camera = new PerspectiveCamera(26, 1, 0.05, 50)
  const shoot = (view: View, w: number, hgt: number, strength: number): CanvasImageSource => {
    renderer.setSize(w, hgt, false)
    camera.aspect = w / hgt; camera.updateProjectionMatrix()
    camera.position.set(...view.from); camera.lookAt(...view.at)
    if (strength > 0 && supportsBloom(renderer)) {
      const bloom = createTutorBloom(renderer, scene, camera, { strength, radius, face: faceBloom }, faceMaterials)
      if (bloom) { bloom.setSize(w, hgt); bloom.render(); bloom.dispose() } else renderer.render(scene, camera)
    } else renderer.render(scene, camera)
    return gl
  }
  if (!supportsBloom(renderer)) log.push('WARNING: this GPU cannot draw bloom; bloom cells are plain')

  const PAD = 12, HEAD = 64, LABEL = 18
  const bloomW = 220, bloomH = 300, faceW = 120, faceH = 120, clipW = 120, clipH = 150, N = 6
  const bgs: [string, string][] = [['#14161b', 'dark page'], ['#f4f5f7', 'light page']]
  const bloomCells = bgs.length * strengths.length
  const facesPerRow = 11
  const faceRows = Math.ceil(EXPRESSIONS.length / facesPerRow)
  const W = Math.max(PAD + bloomCells * (bloomW + PAD), PAD + facesPerRow * (faceW + PAD), PAD + 110 + N * (clipW + PAD))
  const H = HEAD + (LABEL + bloomH + PAD) + LABEL + faceRows * (faceH + LABEL + PAD) + LABEL + clipNames.length * (clipH + PAD) + 40
  const sheet = document.createElement('canvas'); sheet.width = W; sheet.height = H
  const ctx = sheet.getContext('2d')!
  ctx.fillStyle = '#20232a'; ctx.fillRect(0, 0, W, H)
  const text = (s: string, x: number, y: number, size = 13, color = '#e8eaed'): void => {
    ctx.fillStyle = color; ctx.font = `${size}px -apple-system, Helvetica, sans-serif`; ctx.fillText(s, x, y)
  }
  text(`${params.get('name') ?? 'character'}: review sheet`, PAD, 28, 22)
  text(`${(glbBytes / 1e6).toFixed(3)} MB, ${Math.round(tris).toLocaleString()} triangles, ${clipNames.length} clips. ` +
       `Bloom radius ${radius}, face ${faceBloom}. ${log.join('. ')}`, PAD, 50, 12, '#aab')

  let y = HEAD
  showFace('neutral'); pose(idleName, 0)
  let x = PAD
  for (const [bg, bgName] of bgs) for (const s of strengths) {
    text(`bloom ${s} on ${bgName}`, x, y + 13, 12)
    ctx.fillStyle = bg; ctx.fillRect(x, y + LABEL, bloomW, bloomH)
    ctx.drawImage(shoot(views.full, bloomW, bloomH, s), x, y + LABEL)
    x += bloomW + PAD
  }
  y += LABEL + bloomH + PAD
  say('bloom row done')
  const sMid = strengths[Math.floor(strengths.length / 2)]
  text(`faces (bust view, bloom ${sMid})`, PAD, y + 13, 14); y += LABEL
  EXPRESSIONS.forEach((e, i) => {
    const cx = PAD + (i % facesPerRow) * (faceW + PAD)
    const cy = y + Math.floor(i / facesPerRow) * (faceH + LABEL + PAD)
    showFace(e)
    ctx.fillStyle = bgs[0][0]; ctx.fillRect(cx, cy, faceW, faceH)
    ctx.drawImage(shoot(views.bust, faceW, faceH, sMid), cx, cy)
    text(e, cx, cy + faceH + 13, 11, '#ccd')
  })
  y += faceRows * (faceH + LABEL + PAD)
  say('faces done')
  showFace('neutral')
  text(`clips (full view, ${N} moments each: start ... end)`, PAD, y + 13, 14); y += LABEL
  for (const name of clipNames) {
    text(name, PAD, y + clipH / 2, 13)
    const dur = gltf.animations.find((c) => c.name === name)!.duration
    text(`${dur.toFixed(2)} s`, PAD, y + clipH / 2 + 16, 11, '#99a')
    for (let k = 0; k < N; k++) {
      pose(name, k / (N - 1) * 0.999)
      const cx = PAD + 110 + k * (clipW + PAD)
      ctx.fillStyle = bgs[0][0]; ctx.fillRect(cx, y, clipW, clipH)
      ctx.drawImage(shoot(views.full, clipW, clipH, 0), cx, y)
    }
    y += clipH + PAD
  }
  const png = await new Promise<Blob>((resolve) => sheet.toBlob((b) => resolve(b!), 'image/png'))
  await post('/result', png)
}
window.addEventListener('error', (e) => { void post('/error', String(e.error?.stack ?? e.message)) })
main().catch((e) => { void post('/error', String(e?.stack ?? e)) })
