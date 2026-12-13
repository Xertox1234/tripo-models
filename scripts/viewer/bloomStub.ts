// Stand-in for Learning Studio's tutorBloom.ts, bundled when the app's checkout has no such module
// (or when build.sh is told to, for the test). It never makes a bloom, so the viewer draws plainly
// and reports bloom as "unavailable". Keep the shapes the same as the app's module.
import type { Camera, MeshStandardMaterial, Scene, WebGLRenderer } from 'three'

export interface BloomSettings { strength: number; radius: number; face?: number }
export interface TutorBloom {
  render(): void
  setSize(width: number, height: number): void
  dispose(): void
}

export function createTutorBloom(
  _renderer: WebGLRenderer, _scene: Scene, _camera: Camera,
  _settings: BloomSettings, _faceMaterials: readonly MeshStandardMaterial[],
): TutorBloom | undefined {
  return undefined
}
