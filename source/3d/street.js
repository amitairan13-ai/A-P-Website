// 3D street for the A&P Infotech home page. One draw call per building shell (merged geometry),
// a few animated extras on top. Starts only when wanted, stops when hidden, never blocks the page.
import {
  WebGLRenderer, Scene, PerspectiveCamera, HemisphereLight, DirectionalLight, PointLight, Color, Fog, Group, Mesh, InstancedMesh,
  BoxGeometry, CylinderGeometry, SphereGeometry, PlaneGeometry, ConeGeometry, CapsuleGeometry, IcosahedronGeometry,
  MeshStandardMaterial, MeshBasicMaterial, ShaderMaterial, CanvasTexture, DataTexture, SRGBColorSpace, RepeatWrapping, LinearFilter, LinearMipmapLinearFilter,
  Vector2, Vector3, Matrix4, Euler, Quaternion, Raycaster, PCFShadowMap, BufferAttribute, DoubleSide, BackSide, AdditiveBlending, HalfFloatType, WebGLRenderTarget, NeutralToneMapping, PMREMGenerator,
} from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';

const C = { wall: 0xfbfcff, floor: 0xe3e8f2, ground: 0xdfe8f8, road: 0x5d6b88, dash: 0xf4f7fd, kerb: 0xf7f9fe, leaf: 0x3f9b74, leaf2: 0x58b189, trunk: 0x7a5a45,
  teal: 0x0f7f86, tealD: 0x0c3f3b, black: 0x14161a, red: 0xd9002a, indigo: 0x2b3a8c, cream: 0xf3ead8, orange: 0xe06a1c, wood: 0xc99a6b, steel: 0x9aa7bf, skin: 0xb9825c, glass: 0xbfe0f5, yellow: 0xf6c22d, green: 0x2f8f4e };

/** Collects simple shapes and bakes them into one coloured mesh. */
class Kit {
  constructor() { this.parts = []; }
  add(geo, color, x, y, z, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) {
    const g = geo.index ? geo.toNonIndexed() : geo.clone();
    g.applyMatrix4(new Matrix4().compose(new Vector3(x, y, z), new Quaternion().setFromEuler(new Euler(rx, ry, rz)), new Vector3(sx, sy, sz)));
    const c = new Color(color), n = g.attributes.position.count, a = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) c.toArray(a, i * 3);
    g.setAttribute('color', new BufferAttribute(a, 3));
    // Project texture coordinates from world size, so plaster grain is the same scale on every wall.
    const P = g.attributes.position, N = g.attributes.normal, uv = new Float32Array(n * 2);
    for (let i = 0; i < n; i++) { const ax = Math.abs(N.getX(i)), ay = Math.abs(N.getY(i)), az = Math.abs(N.getZ(i)); uv[i * 2] = (ax > ay && ax > az ? P.getZ(i) : P.getX(i)) * 0.7; uv[i * 2 + 1] = (ay > ax && ay > az ? P.getZ(i) : P.getY(i)) * 0.7; }
    g.setAttribute('uv', new BufferAttribute(uv, 2));
    this.parts.push(g);
    return this;
  }
  /** Box by size, sitting with its bottom at y. */
  box(color, w, h, d, x, y, z, ry = 0) { return this.add(BOX, color, x, y + h / 2, z, 0, ry, 0, w, h, d); }
  rod(color, r, h, x, y, z, rx = 0, rz = 0) { return this.add(ROD, color, x, y, z, rx, 0, rz, r, h, r); }
  ball(color, r, x, y, z, sy = 1) { return this.add(BALL, color, x, y, z, 0, 0, 0, r, r * sy, r); }
  mesh(mat = MAT) {
    const m = new Mesh(mergeGeometries(this.parts), mat);
    m.castShadow = m.receiveShadow = mat !== GLOW;
    this.parts.forEach((p) => p.dispose()); this.parts = [];
    return m;
  }
}
const BOX = new BoxGeometry(1, 1, 1), ROD = new CylinderGeometry(1, 1, 1, 12), BALL = new SphereGeometry(1, 16, 12);

// ── surfaces: every texture is computed here, nothing is downloaded ────────
function rng(seed) { let a = seed; return () => { a = (a * 16807) % 2147483647; return (a - 1) / 2147483646; }; }
/** Seamless layered noise, 0..1. */
function noise(size, cells, octaves, seed) {
  const out = new Float32Array(size * size); let amp = 1, sum = 0;
  for (let o = 0; o < octaves; o++) {
    const c = cells << o, rnd = rng(seed + o * 91), grid = Float32Array.from({ length: c * c }, rnd);
    for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
      const fx = (x / size) * c, fy = (y / size) * c, x0 = fx | 0, y0 = fy | 0, u = fx - x0, v = fy - y0, su = u * u * (3 - 2 * u), sv = v * v * (3 - 2 * v), x1 = (x0 + 1) % c, y1 = (y0 + 1) % c;
      const a = grid[y0 * c + x0], b = grid[y0 * c + x1], d = grid[y1 * c + x0], e = grid[y1 * c + x1];
      out[y * size + x] += amp * (a + (b - a) * su + (d - a) * sv + (a - b - d + e) * su * sv);
    }
    sum += amp; amp *= 0.55;
  }
  return out.map((v) => v / sum);
}
function dataTex(size, fn, srgb) {
  const d = new Uint8Array(size * size * 4);
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) { const [r, g, b] = fn(x, y), i = (y * size + x) * 4; d[i] = r; d[i + 1] = g; d[i + 2] = b; d[i + 3] = 255; }
  const t = new DataTexture(d, size, size); t.wrapS = t.wrapT = RepeatWrapping; t.magFilter = LinearFilter; t.minFilter = LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4;
  if (srgb) t.colorSpace = SRGBColorSpace;
  t.needsUpdate = true; return t;
}
const normalTex = (h, size, k) => dataTex(size, (x, y) => { const at = (i, j) => h[((j + size) % size) * size + ((i + size) % size)], dx = (at(x - 1, y) - at(x + 1, y)) * k, dy = (at(x, y - 1) - at(x, y + 1)) * k, l = Math.hypot(dx, dy, 1); return [(dx / l * 0.5 + 0.5) * 255, (dy / l * 0.5 + 0.5) * 255, (1 / l * 0.5 + 0.5) * 255]; });
const grain = noise(256, 8, 5, 11), stone = noise(256, 32, 3, 23), pools = noise(256, 4, 4, 57);
const T = {
  plasterN: normalTex(grain, 256, 5), roughR: dataTex(256, (x, y) => [0, 175 + grain[y * 256 + x] * 80, 0]),
  roadN: normalTex(stone, 256, 5), roadC: dataTex(256, (x, y) => { const v = 120 + stone[y * 256 + x] * 120; return [v, v, v * 1.02]; }, true),
  roadR: dataTex(256, (x, y) => [0, 130 + stone[y * 256 + x] * 120, 0]), pool: dataTex(256, (x, y) => { const v = pools[y * 256 + x] * 255; return [v, v, v]; }),
  clothN: normalTex(Float32Array.from({ length: 4096 }, (_, i) => 0.5 + 0.25 * Math.sin(((i % 64) / 64) * Math.PI * 16) + 0.25 * Math.sin((((i / 64) | 0) / 64) * Math.PI * 16)), 64, 1.4),
};
const MAT = new MeshStandardMaterial({ vertexColors: true, side: DoubleSide, normalMap: T.plasterN, normalScale: new Vector2(0.55, 0.55), roughnessMap: T.roughR, roughness: 0.95, metalness: 0 });
const GLOW = new MeshBasicMaterial({ vertexColors: true, fog: false }); GLOW.color.setScalar(3.2); // brighter than white, so bloom picks it up
/** Subsurface scattering for thin things (cloth, leaves, skin): light from behind bleeds through in the material's own colour. */
function soft(opts) {
  const m = new MeshStandardMaterial({ roughness: 0.85, side: DoubleSide, ...opts });
  m.onBeforeCompile = (sh) => { sh.fragmentShader = sh.fragmentShader.replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
    vec3 sssV = normalize(vViewPosition), sssL, sssSum = vec3(0.0); float sssD, sssA;
    #if NUM_POINT_LIGHTS > 0
      #pragma unroll_loop_start
      for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
        sssL = pointLights[ i ].position + vViewPosition; sssD = length( sssL ); sssL /= sssD;
        sssA = pow( clamp( dot( sssV, -normalize( sssL + normal * 0.35 ) ), 0.0, 1.0 ), 2.0 ) + 0.22 * clamp( 0.6 - dot( normal, sssL ), 0.0, 1.0 );
        sssSum += pointLights[ i ].color * sssA / ( 1.0 + sssD * sssD );
      }
      #pragma unroll_loop_end
    #endif
    reflectedLight.directDiffuse += diffuseColor.rgb * sssSum * 0.42;`); };
  return m;
}
const CLOTH = soft({ vertexColors: true, normalMap: T.clothN, normalScale: new Vector2(0.5, 0.5) });

function sign(text, { bg, fg, w, h, font, size = 0.56, icon }) {
  const k = 160, cv = document.createElement('canvas');
  cv.width = Math.round(w * k); cv.height = Math.round(h * k);
  const x = cv.getContext('2d');
  x.fillStyle = bg; x.fillRect(0, 0, cv.width, cv.height);
  x.fillStyle = fg; x.textAlign = 'center'; x.textBaseline = 'middle';
  x.font = `800 ${Math.round(cv.height * size)}px ${font || '"Plus Jakarta Sans", sans-serif'}`;
  x.fillText(text, cv.width / 2, cv.height * 0.53, cv.width * 0.92);
  if (icon) { x.fillStyle = icon; x.fillRect(cv.width * 0.36, cv.height * 0.86, cv.width * 0.28, cv.height * 0.05); }
  const t = new CanvasTexture(cv); t.colorSpace = SRGBColorSpace; t.anisotropy = 8;
  return new Mesh(new PlaneGeometry(w, h), new MeshBasicMaterial({ map: t }));
}
const lit = (m, k = 1.25) => { m.material.color.setScalar(k); return m; };

/** Open-fronted shell: floors, back and side walls, roof with a parapet. */
function shell(k, w, d, floors, fh, wall, slab) {
  for (let f = 0; f <= floors; f++) k.box(f === 0 || f === floors ? slab : C.floor, w + 0.16, 0.14, d + 0.16, 0, f * fh, 0);
  k.box(wall, w, floors * fh, 0.12, 0, 0, -d / 2);
  k.box(wall, 0.12, floors * fh, d, -w / 2, 0, 0).box(wall, 0.12, floors * fh, d, w / 2, 0, 0);
  const top = floors * fh + 0.14;
  k.box(slab, w + 0.16, 0.26, 0.1, 0, top, -d / 2).box(slab, 0.1, 0.26, d, -w / 2 - 0.03, top, 0).box(slab, 0.1, 0.26, d, w / 2 + 0.03, top, 0);
}
function tank(k, x, y, z) { k.add(ROD, C.black, x, y + 0.42, z, 0, 0, 0, 0.36, 0.62, 0.36); k.add(ROD, C.black, x, y + 0.76, z, 0, 0, 0, 0.16, 0.1, 0.16); }

// ── the four businesses ────────────────────────────────────────────────────
function dorm() {
  const g = new Group(), k = new Kit(), fh = 1.62, w = 4.9, d = 2.7, blankets = [];
  shell(k, w, d, 4, fh, 0xf2fbfa, C.teal);
  for (let f = 0; f < 4; f++) {
    const y = f * fh + 0.14;
    for (let b = 0; b < 3; b++) {
      const x = -1.55 + b * 1.55;
      for (const px of [-0.55, 0.55]) for (const pz of [-0.72, 0.5]) k.box(C.tealD, 0.07, 1.22, 0.07, x + px, y, pz);
      for (let t = 0; t < 2; t++) {
        const by = y + 0.2 + t * 0.62;
        k.box(C.wood, 1.14, 0.06, 1.28, x, by, -0.11).box(0xffffff, 1.06, 0.1, 1.2, x, by + 0.06, -0.11).box(0xdfe9f5, 0.8, 0.09, 0.28, x, by + 0.16, -0.52);
        blankets.push([x, by + 0.2, 0.12]);
      }
      for (let r = 0; r < 4; r++) k.box(C.tealD, 0.24, 0.035, 0.035, x + 0.42, y + 0.24 + r * 0.2, 0.55);
    }
    k.box(C.glass, 0.7, 0.55, 0.04, -0.78, y + 0.75, -d / 2 + 0.08).box(C.glass, 0.7, 0.55, 0.04, 0.78, y + 0.75, -d / 2 + 0.08);
  }
  tank(k, 1.7, 4 * fh + 0.14, -0.7);
  g.add(k.mesh());
  const gl = new Kit(); for (let f = 0; f < 4; f++) for (const x of [-0.78, 0.78]) gl.box(0xdff6ff, 0.9, 0.035, 0.07, x, (f + 1) * fh - 0.07, 0.3); g.add(gl.mesh(GLOW));
  const s = sign('DormBook', { bg: '#0f7f86', fg: '#ffffff', w: 3.5, h: 0.84 }); s.position.set(-0.35, 4 * fh + 0.72, d / 2 - 0.1); g.add(lit(s));
  g.add(new Kit().box(C.tealD, 3.6, 0.94, 0.08, -0.35, 4 * fh + 0.25, d / 2 - 0.17).mesh());
  // blankets = guests. A bed fills or empties every second or so.
  const inst = new InstancedMesh(BOX, soft({}), blankets.length); inst.castShadow = true;
  const state = blankets.map((_, i) => ({ v: i % 5 === 3 || i % 7 === 6 ? 0 : 1, to: i % 5 === 3 || i % 7 === 6 ? 0 : 1 })), M = new Matrix4(), tones = [0x18a3a0, 0x0f7f86, 0x5cc4bd, 0xf2b65a];
  const put = (i) => { const [x, y, z] = blankets[i], v = Math.max(0.001, state[i].v); M.compose(new Vector3(x, y, z), new Quaternion(), new Vector3(1.08 * v, 0.13 * v, 0.86 * v)); inst.setMatrixAt(i, M); };
  blankets.forEach((_, i) => { put(i); inst.setColorAt(i, new Color(tones[(i * 7) % 4])); });
  g.add(inst);
  let next = 1.2, seed = 5;
  return { group: g, w, h: 4 * fh + 1, tick(t, dt) {
    if (t > next) { next = t + 1.1; seed = (seed * 11 + 7) % 24; state[seed].to = state[seed].to ? 0 : 1; }
    let dirty = false;
    state.forEach((s2, i) => { if (Math.abs(s2.v - s2.to) > 0.002) { s2.v += (s2.to - s2.v) * Math.min(1, dt * 6); put(i); dirty = true; } });
    if (dirty) inst.instanceMatrix.needsUpdate = true;
  } };
}

function pg() {
  const g = new Group(), k = new Kit(), fh = 1.62, w = 4.7, d = 2.7, lamps = [];
  shell(k, w, d, 3, fh, C.wall, C.black);
  for (let f = 0; f < 3; f++) {
    const y = f * fh + 0.14;
    k.box(0xe9ebf0, 0.1, fh - 0.14, d, 0, y, 0);
    for (const s of [-1, 1]) {
      const x = s * 1.18;
      k.box(C.black, 1.0, 0.24, 1.5, x - s * 0.42, y, -0.38).box(0xffffff, 0.94, 0.14, 1.44, x - s * 0.42, y + 0.24, -0.38);
      k.box((f + (s > 0)) % 2 ? C.red : 0x3b4150, 0.98, 0.1, 0.9, x - s * 0.42, y + 0.34, -0.08).box(0xe7ebf3, 0.7, 0.1, 0.3, x - s * 0.42, y + 0.36, -0.86);
      k.box(C.wood, 0.42, 1.15, 0.5, x + s * 0.82, y, -1.0).box(C.wood, 0.5, 0.05, 0.62, x + s * 0.78, y + 0.55, 0.35).box(C.black, 0.05, 0.55, 0.05, x + s * 0.6, y, 0.6);
      k.box(C.glass, 0.6, 0.55, 0.04, x - s * 0.4, y + 0.78, -d / 2 + 0.08);
      const lamp = new Mesh(BALL, new MeshBasicMaterial({ color: 0xffd98a })); lamp.scale.setScalar(0.09); lamp.position.set(x, y + 1.3, 0.1); g.add(lamp); lamps.push(lamp);
    }
    if (f) { // balcony
      k.box(C.floor, w, 0.1, 0.6, 0, f * fh + 0.02, d / 2 + 0.3).box(C.red, w, 0.06, 0.06, 0, f * fh + 0.62, d / 2 + 0.56);
      for (let i = 0; i <= 14; i++) k.box(C.black, 0.03, 0.52, 0.03, -w / 2 + (i * w) / 14, f * fh + 0.12, d / 2 + 0.56);
    }
  }
  tank(k, -1.5, 3 * fh + 0.14, -0.7);
  // washing line on the roof
  k.rod(C.steel, 0.03, 0.9, 0.4, 3 * fh + 0.6, -0.9).rod(C.steel, 0.03, 0.9, 2, 3 * fh + 0.6, -0.9).box(C.steel, 1.6, 0.02, 0.02, 1.2, 3 * fh + 1.02, -0.9);
  g.add(k.mesh());
  const cloth = [0xd9002a, 0xffffff, 0x3f6fd8].map((c, i) => { const m = new Mesh(new PlaneGeometry(0.36, 0.5), soft({ color: c })); m.geometry.translate(0, -0.25, 0); m.position.set(0.75 + i * 0.46, 3 * fh + 1.02, -0.9); m.castShadow = true; g.add(m); return m; });
  const s = sign('आपका PG', { bg: '#14161a', fg: '#ffffff', w: 2.9, h: 0.86, font: '"Baloo PG", "Plus Jakarta Sans", sans-serif', size: 0.6, icon: '#d9002a' }); s.position.set(-0.2, 3 * fh + 0.72, d / 2 - 0.1); g.add(lit(s));
  g.add(new Kit().box(C.black, 3, 0.96, 0.08, -0.2, 3 * fh + 0.24, d / 2 - 0.17).mesh());
  return { group: g, w, h: 3 * fh + 1, tick(t) {
    cloth.forEach((m, i) => { m.rotation.x = Math.sin(t * 1.7 + i) * 0.22; });
    lamps.forEach((l, i) => { l.material.color.setHex(0xffd08a).multiplyScalar(Math.sin(t * 0.5 + i * 2.1) > -0.35 ? 3.4 : 0.35); });
  } };
}

function shop() {
  const g = new Group(), k = new Kit(), fh = 2.0, w = 5.1, d = 2.7;
  shell(k, w, d, 2, fh, C.cream, C.indigo);
  // ground floor: rails of clothes, counter, till
  for (const [x, z] of [[-1.6, -0.7], [-0.2, -0.7]]) {
    k.rod(C.steel, 0.03, 1.2, x - 0.55, 0.74, z).rod(C.steel, 0.03, 1.2, x + 0.55, 0.74, z).box(C.steel, 1.16, 0.04, 0.04, x, 1.32, z);
  }
  k.box(C.indigo, 1.5, 0.8, 0.5, 1.45, 0.14, 0.55).box(C.wood, 1.6, 0.06, 0.6, 1.45, 0.94, 0.55).box(C.black, 0.42, 0.32, 0.05, 1.25, 1.06, 0.5).box(C.black, 0.12, 0.1, 0.12, 1.25, 1.0, 0.5).box(0xffffff, 0.26, 0.16, 0.26, 1.85, 1.0, 0.55);
  // shelves of folded cloth upstairs + saree rolls
  for (let r = 0; r < 3; r++) { k.box(C.wood, 4.6, 0.05, 0.6, 0, fh + 0.3 + r * 0.52, -0.95);
    for (let i = 0; i < 11; i++) k.box([0xe0457b, 0xf2a93b, 0x2b3a8c, 0x3fa58a, 0x8d4bb5, 0xd9432f, 0x4f8fd9][(i * 3 + r * 2) % 7], 0.34, 0.2 + ((i + r) % 3) * 0.06, 0.46, -2.05 + i * 0.41, fh + 0.35 + r * 0.52, -0.95); }
  // two mannequins
  [[1.0, 0xd9432f], [1.8, 0x2b3a8c]].forEach(([x, c]) => { k.rod(C.steel, 0.03, 0.6, x, fh + 0.42, 0.7).add(new ConeGeometry(1, 1, 14), c, x, fh + 0.92, 0.7, 0, 0, 0, 0.3, 0.75, 0.22).box(c, 0.38, 0.36, 0.2, x, fh + 1.05, 0.7).ball(C.wood, 0.12, x, fh + 1.58, 0.7); });
  g.add(k.mesh());
  // striped awning and clothes: thin cloth, so the shop lights glow through
  for (let i = 0; i < 10; i++) k.add(BOX, i % 2 ? 0xffffff : C.indigo, -w / 2 + (i + 0.5) * (w / 10), fh - 0.1, d / 2 + 0.42, 0.42, 0, 0, w / 10, 0.05, 1.0);
  for (const [x, z] of [[-1.6, -0.7], [-0.2, -0.7]]) [0xe0457b, 0xf2a93b, 0x2b3a8c, 0x3fa58a, 0x8d4bb5, 0xf4f0e6, 0xd9432f].forEach((c, i) => k.box(c, 0.1, 0.72, 0.46, x - 0.45 + i * 0.15, 0.58, z));
  [0xe0457b, 0xf2a93b, 0x3fa58a, 0x8d4bb5, 0x4f8fd9].forEach((c, i) => k.rod(c, 0.13, 1.3, -1.9 + i * 0.32, fh + 0.8, 0.7));
  g.add(k.mesh(CLOTH));
  const gl = new Kit(); for (const x of [-1.5, 0, 1.5]) gl.box(0xffe2b0, 0.8, 0.035, 0.08, x, fh - 0.05, 0.1).box(0xffe2b0, 0.8, 0.035, 0.08, x, 2 * fh - 0.05, 0.1); g.add(gl.mesh(GLOW));
  const s = sign('Retail Book', { bg: '#2b3a8c', fg: '#ffffff', w: 3.7, h: 0.8 }); s.position.set(0, 2 * fh + 0.66, d / 2 - 0.1); g.add(lit(s));
  g.add(new Kit().box(0x1d2864, 3.8, 0.9, 0.08, 0, 2 * fh + 0.21, d / 2 - 0.17).mesh());
  // a bill rises from the printer
  const cv = document.createElement('canvas'); cv.width = 96; cv.height = 150; const x = cv.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, 96, 150); x.fillStyle = '#2b3a8c'; x.fillRect(14, 14, 68, 12); x.fillStyle = '#9fb0cc'; for (let i = 0; i < 5; i++) { x.fillRect(14, 42 + i * 14, 40, 5); x.fillRect(66, 42 + i * 14, 16, 5); } x.fillStyle = '#0f2148'; x.fillRect(14, 122, 68, 10);
  const tx = new CanvasTexture(cv); tx.colorSpace = SRGBColorSpace;
  const bill = new Mesh(new PlaneGeometry(0.42, 0.66), new MeshBasicMaterial({ map: tx, side: DoubleSide, transparent: true })); g.add(bill);
  return { group: g, w, h: 2 * fh + 1, tick(t) {
    const p = (t % 4) / 4; bill.position.set(1.85, 1.1 + p * 1.6, 0.75 + p * 1.1); bill.rotation.set(-0.1, Math.sin(p * 6) * 0.35, Math.sin(p * 8) * 0.08); bill.scale.setScalar(Math.min(1, p * 5)); bill.material.opacity = p > 0.8 ? (1 - p) * 5 : 1;
  } };
}

function cafe() {
  const g = new Group(), k = new Kit(), fh = 2.3, w = 4.4, d = 2.7;
  shell(k, w, d, 1, fh, 0xfff4ea, C.orange);
  k.box(C.wood, 2.6, 0.85, 0.55, 0.5, 0.14, -0.2).box(0xffffff, 2.7, 0.06, 0.65, 0.5, 0.99, -0.2).box(C.steel, 0.5, 0.42, 0.4, 1.2, 1.05, -0.25).box(C.black, 0.34, 0.26, 0.05, 0.1, 1.12, -0.1);
  k.box(C.wood, 3.8, 0.05, 0.3, 0, 1.75, -1.12);
  for (let i = 0; i < 8; i++) k.rod([0xffffff, C.orange, C.yellow][i % 3], 0.09, 0.2, -1.6 + i * 0.45, 1.88, -1.1);
  for (const x of [-1.5, -0.7]) k.rod(C.black, 0.03, 0.5, x, 0.4, 0.75).rod(C.orange, 0.2, 0.07, x, 0.68, 0.75);
  // scaffolding: still being built
  for (const x of [-2.45, 2.45]) for (const z of [0.2, 1.65]) k.rod(C.steel, 0.04, 3.1, x, 1.55, z);
  k.box(C.steel, 0.05, 0.05, 1.5, -2.45, 3.0, 0.92).box(C.steel, 0.05, 0.05, 1.5, 2.45, 3.0, 0.92).box(C.wood, 4.95, 0.06, 0.34, 0, 2.3, 1.62);
  g.add(k.mesh()); g.add(new Kit().ball(0xffb066, 0.11, -1.1, 1.0, 0.1).ball(0xffb066, 0.11, 0.2, 1.0, 0.1).ball(0xffb066, 0.11, 1.4, 1.0, 0.1).mesh(GLOW));
  const s = sign('FBOS', { bg: '#e06a1c', fg: '#ffffff', w: 2.2, h: 0.78 }); s.position.set(0, fh + 0.78, d / 2 - 0.1); g.add(lit(s));
  g.add(new Kit().box(0x9c430b, 2.3, 0.88, 0.08, 0, fh + 0.34, d / 2 - 0.17).mesh());
  const sk = new Kit(); for (let i = 0; i < 15; i++) sk.box(i % 2 ? 0xb9c3d6 : 0xd3dbe9, 4.2, 0.14, 0.06, 0, -(i + 1) * 0.14, 0);
  const shutter = sk.mesh(); shutter.position.set(0, fh, d / 2 + 0.02); g.add(shutter);
  const board = sign('Coming soon', { bg: '#ffffff', fg: '#b04a0c', w: 1.7, h: 0.5, size: 0.5 }); g.add(board);
  return { group: g, w, h: fh + 1.6, tick(t) { const open = 0.5 + Math.sin(t * 0.7) * 0.1; shutter.scale.y = open; board.position.set(0, fh - 2.1 * open + 0.42, d / 2 + 0.09); } };
}

function person(shirt, trousers) {
  const g = new Group(), cap = (r, l, c) => { const m = new Mesh(new CapsuleGeometry(r, l, 4, 10), new MeshStandardMaterial({ color: c, roughness: 0.8 })); m.castShadow = true; return m; };
  const body = cap(0.13, 0.28, shirt); body.position.y = 0.66; const head = new Mesh(BALL, soft({ color: C.skin })); head.scale.setScalar(0.115); head.position.y = 1.06; head.castShadow = true;
  const hair = new Mesh(BALL, new MeshStandardMaterial({ color: C.black, roughness: 0.5 })); hair.scale.set(0.12, 0.09, 0.12); hair.position.set(0, 1.11, -0.02);
  const legs = [-0.06, 0.06].map((x) => { const p = new Group(), l = cap(0.055, 0.34, trousers); l.position.y = -0.22; p.position.set(x, 0.46, 0); p.add(l); g.add(p); return p; });
  g.add(body, head, hair);
  return { g, walk(t) { legs[0].rotation.x = Math.sin(t * 7) * 0.55; legs[1].rotation.x = -legs[0].rotation.x; g.position.y = Math.abs(Math.sin(t * 7)) * 0.03; } };
}
function rickshaw() {
  const g = new Group(), k = new Kit();
  k.box(C.green, 1.5, 0.5, 0.9, 0, 0.26, 0).box(C.yellow, 1.35, 0.1, 0.94, -0.05, 1.3, 0).box(C.yellow, 0.1, 0.56, 0.9, -0.7, 0.76, 0).box(C.glass, 0.06, 0.5, 0.8, 0.58, 0.78, 0).box(C.green, 0.4, 0.34, 0.6, 0.88, 0.24, 0).box(C.black, 0.5, 0.3, 0.76, -0.4, 0.7, 0);
  for (const z of [-0.42, 0.42]) k.rod(C.black, 0.035, 0.56, 0.58, 1.03, z);
  g.add(k.mesh()); g.add(new Kit().ball(0xfff3c4, 0.09, 1.09, 0.5, 0).ball(0xff3020, 0.05, -0.76, 0.5, 0.36).ball(0xff3020, 0.05, -0.76, 0.5, -0.36).mesh(GLOW));
  const wheels = [[0.86, 0], [-0.45, 0.44], [-0.45, -0.44]].map(([x, z]) => { const p = new Group(), m = new Kit().rod(C.black, 0.2, 0.12, 0, 0, 0, Math.PI / 2).box(C.steel, 0.2, 0.05, 0.14, 0, -0.025, 0).mesh(); p.add(m); p.position.set(x, 0.2, z); g.add(p); return p; });
  return { g, roll(a) { wheels.forEach((w) => { w.rotation.z = a; }); } };
}
function scooter() {
  const k = new Kit(); k.box(0xe0457b, 0.62, 0.14, 0.24, -0.05, 0.22, 0).box(0xe0457b, 0.12, 0.5, 0.26, 0.32, 0.24, 0).box(C.black, 0.44, 0.08, 0.22, -0.18, 0.5, 0).box(0xe0457b, 0.4, 0.2, 0.2, -0.2, 0.32, 0).rod(C.black, 0.025, 0.42, 0.34, 0.84, 0, Math.PI / 2)
    .rod(C.black, 0.15, 0.09, 0.4, 0.15, 0, Math.PI / 2).rod(C.black, 0.15, 0.09, -0.36, 0.15, 0, Math.PI / 2).box(0x2b3a8c, 0.26, 0.46, 0.32, -0.12, 0.58, 0).ball(0xffffff, 0.15, -0.1, 1.18, 0).box(0x2b3a8c, 0.4, 0.09, 0.4, 0.1, 0.84, 0);
  const g = new Group(); g.add(k.mesh()); g.add(new Kit().ball(0xfff3c4, 0.06, 0.4, 0.62, 0).ball(0xff3020, 0.04, -0.42, 0.42, 0).mesh(GLOW)); return g;
}

// ── the page-facing API ────────────────────────────────────────────────────
export async function startStreet(canvas, { onPick, onReady, onLost, still = false } = {}) {
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: 'low-power', failIfMajorPerformanceCaveat: !still });
  await Promise.all([document.fonts.load('800 40px "Plus Jakarta Sans"'), document.fonts.load('800 40px "Baloo PG"', 'आपका')]).catch(() => {});
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = PCFShadowMap;
  renderer.toneMapping = NeutralToneMapping; renderer.toneMappingExposure = 1.02; // keeps the brand colours true
  const lite = !still && (window.innerWidth <= 820 || (navigator.hardwareConcurrency || 8) <= 4);
  let ratio = Math.min(window.devicePixelRatio || 1, still ? 2 : lite ? 1.25 : 1.5);

  const scene = new Scene(); scene.fog = new Fog(0x8d8dba, 38, 90);
  // dusk sky, also used as the light that every surface reflects
  const sky = new Mesh(new SphereGeometry(90, 32, 20), new ShaderMaterial({ side: BackSide, depthWrite: false, vertexShader: 'varying vec3 d; void main(){ d = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `varying vec3 d; void main(){ float h = d.y; vec3 c = mix(vec3(0.94, 0.42, 0.27), vec3(0.36, 0.27, 0.52), smoothstep(-0.04, 0.10, h)); c = mix(c, vec3(0.055, 0.105, 0.29), smoothstep(0.02, 0.19, h)); c = mix(c, vec3(0.006, 0.022, 0.09), smoothstep(0.2, 0.6, h)); gl_FragColor = vec4(c, 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` }));
  // HDR light map: the dusk sky plus light panels many times brighter than white (sunset, shop fronts, moon),
  // baked once into the image that lights every surface. It replaces three live lamps, which is much cheaper.
  const pm = new PMREMGenerator(renderer), probe = new Scene(), panel = (c, k, w, h, x, y, z) => { const m = new Mesh(new PlaneGeometry(w, h), new MeshBasicMaterial({ color: new Color(c).multiplyScalar(k), side: DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); probe.add(m); };
  probe.add(sky); panel(0xff8a4c, 9, 26, 7, -34, 5, -22); panel(0xffc27a, 7, 14, 5, 6, 7, 26); panel(0xffc27a, 6, 10, 4, -20, 9, 20); panel(0x9fc0ff, 5, 9, 9, 24, 30, 10);
  scene.environment = pm.fromScene(probe, 0.04, 0.1, 200).texture; scene.environmentIntensity = 0.62; pm.dispose(); scene.add(sky);

  scene.add(new HemisphereLight(0x8fa6e8, 0x4a4058, 0.75));
  const sun = new DirectionalLight(0xffb48a, 1.5); sun.position.set(-13, 12, 13); sun.castShadow = true;
  sun.shadow.mapSize.set(lite ? 1024 : 2048, 1024); Object.assign(sun.shadow.camera, { left: -19, right: 19, top: 12, bottom: -10, near: 1, far: 50 }); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.03;
  scene.add(sun);

  const city = new Group(); scene.add(city);
  const G = new Kit();
  G.box(0x6c7597, 120, 0.1, 60, 0, -0.2, -12).box(0xa7aec6, 120, 0.12, 2.1, 0, -0.1, 2.3).box(0xa7aec6, 120, 0.12, 60, 0, -0.1, 37.8);
  for (let i = -30; i < 30; i++) G.box(C.dash, 0.9, 0.02, 0.1, i * 2, -0.065, 5.6);

  // wet road: stone texture and grain, with a live mirror image of the street on top
  const uvScale = (g, u, v) => { const a = g.attributes.uv; for (let i = 0; i < a.count; i++) a.setXY(i, a.getX(i) * u, a.getY(i) * v); return g; };
  const road = new Mesh(uvScale(new PlaneGeometry(120, 4.4), 60, 2.2), new MeshStandardMaterial({ color: 0x4b5573, map: T.roadC, normalMap: T.roadN, normalScale: new Vector2(0.9, 0.9), roughnessMap: T.roadR, roughness: 0.8 }));
  road.rotation.x = -Math.PI / 2; road.position.set(0, -0.06, 5.6); road.receiveShadow = true; city.add(road);
  const mirror = new Reflector(new PlaneGeometry(120, 4.4), { textureWidth: lite ? 512 : 1024, textureHeight: lite ? 256 : 512, clipBias: 0.003, multisample: 0, shader: { name: 'WetRoad',
    uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, tN: { value: null }, tP: { value: null } },
    vertexShader: 'uniform mat4 textureMatrix; varying vec4 vUv; varying vec3 vW; void main(){ vUv = textureMatrix * vec4(position, 1.0); vW = (modelMatrix * vec4(position, 1.0)).xyz; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform sampler2D tDiffuse, tN, tP; varying vec4 vUv; varying vec3 vW;
      void main(){ vec2 n = texture2D(tN, vW.xz * 0.45).xy * 2.0 - 1.0; float wet = smoothstep(0.44, 0.58, texture2D(tP, vW.xz * vec2(0.05, 0.11)).r); float rough = mix(0.035, 0.004, wet); vec2 uv = vUv.xy / vUv.w + n * rough;
        vec3 c = vec3(0.0); for (int i = 0; i < 5; i++) c += min(texture2D(tDiffuse, uv + vec2(0.0, (float(i) - 2.0) * mix(0.016, 0.0015, wet))).rgb, vec3(4.0)); c *= 0.2;
        vec3 V = normalize(cameraPosition - vW); float f = 0.05 + 0.95 * pow(1.0 - clamp(V.y, 0.0, 1.0), 3.0);
        gl_FragColor = vec4(c, clamp(mix(0.42, 1.15, wet) * f + 0.06, 0.0, 0.92));
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` } });
  mirror.material.uniforms.tN.value = T.roadN; mirror.material.uniforms.tP.value = T.pool; mirror.material.transparent = true; mirror.material.depthWrite = false;
  mirror.rotation.x = -Math.PI / 2; mirror.position.set(0, -0.052, 5.6); city.add(mirror);

  // procedural instances: a skyline with lit windows, trees made of leaves, a string of bulbs
  const M4 = new Matrix4(), Q = new Quaternion(), E = new Euler(), rand = rng(77);
  const far = new Group(), stars = new Group(); city.add(far); scene.add(stars); // these slide slower than the street: parallax
  const inst = (geo, mat, list, shadow, to = city) => { const m = new InstancedMesh(geo, mat, list.length); list.forEach(([x, y, z, sx, sy, sz, c, ry = 0, rx = 0], i) => { m.setMatrixAt(i, M4.compose(new Vector3(x, y, z), Q.setFromEuler(E.set(rx, ry, 0)), new Vector3(sx, sy, sz))); m.setColorAt(i, new Color(c)); }); m.castShadow = !!shadow; to.add(m); return m; };
  const towers = [], panes = [];
  for (let i = 0; i < 26; i++) {
    const h = 3.4 + ((i * 37) % 11) * 0.62, x = -34 + i * 2.75, z = -9 - ((i * 13) % 5); towers.push([x, h / 2 - 0.1, z, 2.5, h, 2.5, [0x5d6796, 0x6a72a3, 0x535d8b][i % 3]]);
    for (let r = 0; r < Math.floor(h / 0.62) - 1; r++) for (let c = 0; c < 4; c++) if (rand() > 0.52) panes.push([x - 0.84 + c * 0.56, 0.7 + r * 0.62, z + 1.27, 0.26, 0.32, 1, rand() > 0.25 ? 0xffc27a : 0xbfe3ff]);
  }
  inst(BOX, new MeshStandardMaterial({ normalMap: T.plasterN, roughness: 0.9 }), towers, false, far);
  const paneMat = new MeshBasicMaterial(); paneMat.color.setScalar(0.95); inst(new PlaneGeometry(1, 1), paneMat, panes, false, far);
  const starMat = new MeshBasicMaterial({ fog: false }); inst(new PlaneGeometry(1, 1), starMat, Array.from({ length: 110 }, () => { const q = 0.05 + rand() * 0.1; return [-52 + rand() * 104, 15 + rand() * 24, -46, q, q, 1, rand() > 0.5 ? 0xffffff : 0xb9ccff]; }), false, stars);
  const leaves = [];
  [[-14.6, 2.3, 1], [-6.05, 2.6, 0.9], [6.05, 2.6, 0.95], [12.9, 1.6, 1.1], [-17, 0, 1.4], [15.4, -1, 1.5], [-9.4, 9.6, 1], [3, 9.9, 1.1], [10, 9.6, 0.9]].forEach(([x, z, k]) => {
    G.rod(C.trunk, 0.07 * k, 1.1 * k, x, 0.5 * k, z);
    for (let i = 0; i < (lite ? 90 : 170); i++) { const u = rand() * 2 - 1, a = rand() * 6.283, q = Math.sqrt(1 - u * u), rad = (0.62 + rand() * 0.38) * 0.66 * k; leaves.push([x + q * Math.cos(a) * rad, 1.45 * k + u * rad * 1.1, z + q * Math.sin(a) * rad, 0.15 * k, 0.05 * k, 0.1 * k, [0x3f9b57, 0x58b16b, 0x2f8450, 0x7cc06a][(rand() * 4) | 0], rand() * 6, rand() * 6]); }
  });
  inst(new IcosahedronGeometry(1, 0), soft({}), leaves, true).layers.set(1); // layer 1 is left out of the road mirror
  const lampX = [-12.1, 0, 12.0], glow = new Kit(), bulbs = [];
  lampX.forEach((x) => { G.rod(C.black, 0.05, 3.6, x, 1.8, 3.1).box(C.black, 0.05, 0.05, 0.8, x, 3.6, 3.45).box(C.black, 0.24, 0.06, 0.4, x, 3.57, 3.75); glow.box(0xffd9a0, 0.18, 0.05, 0.32, x, 3.52, 3.75); });
  let prev = null;
  for (let i = 0; i <= 48; i++) { const seg = (i / 24) % 1, x = -12.1 + (i / 48) * 24.1, y = 3.55 - 3 * seg * (1 - seg); if (prev) G.add(BOX, C.black, (x + prev[0]) / 2, (y + prev[1]) / 2, 3.1, 0, 0, Math.atan2(y - prev[1], x - prev[0]), Math.hypot(x - prev[0], y - prev[1]), 0.018, 0.018); prev = [x, y]; if (seg > 0.01) bulbs.push([x, y - 0.07, 3.1, 0.055, 0.07, 0.055, [0xffc56e, 0xffe3b0][i % 2]]); }
  city.add(G.mesh()); city.add(glow.mesh(GLOW));
  const bulbMat = new MeshBasicMaterial(); bulbMat.color.setScalar(3); inst(BALL, bulbMat, bulbs);

  // volumetric light: soft cones with drifting dust under each lamp
  const beam = new ShaderMaterial({ transparent: true, depthWrite: false, blending: AdditiveBlending, uniforms: { time: { value: 0 }, tP: { value: T.pool } },
    vertexShader: 'varying vec3 vN, vV, vP; varying float h; void main(){ vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz; vN = normalize(mat3(modelMatrix) * normal); vV = cameraPosition - w.xyz; h = uv.y; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: 'uniform float time; uniform sampler2D tP; varying vec3 vN, vV, vP; varying float h; void main(){ float rim = pow(clamp(abs(dot(normalize(vN), normalize(vV))), 0.0, 1.0), 2.4); float dust = 0.55 + 0.9 * texture2D(tP, vP.xy * vec2(0.14, 0.1) + vec2(time * 0.012, time * 0.006)).r; gl_FragColor = vec4(vec3(1.0, 0.72, 0.42) * rim * pow(h, 1.5) * dust * 0.62, 1.0); }' });
  const spot = new PlaneGeometry(6, 5), poolMat = new ShaderMaterial({ transparent: true, depthWrite: false, blending: AdditiveBlending, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }', fragmentShader: 'varying vec2 vUv; void main(){ float d = 1.0 - clamp(length(vUv - 0.5) * 2.0, 0.0, 1.0); gl_FragColor = vec4(vec3(1.0, 0.66, 0.34) * d * d * 0.5, 1.0); }' });
  const cone = new ConeGeometry(1.5, 3.55, 40, 1, true); lampX.forEach((x) => { const m = new Mesh(cone, beam); m.position.set(x, 1.75, 3.75); m.renderOrder = 3; m.layers.set(1); city.add(m); const pool = new Mesh(spot, poolMat); pool.rotation.x = -Math.PI / 2; pool.position.set(x, 0.035, 3.4); pool.renderOrder = 2; pool.layers.set(1); city.add(pool); });

  const kinds = { fbos: [cafe, -9.05], retail: [shop, -3.05], pg: [pg, 3.05], dorm: [dorm, 9.05] };
  const blocks = {}, hits = [];
  for (const [id, [make, x]] of Object.entries(kinds)) {
    const b = make(); b.id = id; b.x = x; b.lift = 0; b.group.position.set(x, 0, -0.2); city.add(b.group); blocks[id] = b;
    const inner = new PointLight({ fbos: 0xffb070, retail: 0xffdcae, pg: 0xffd6a0, dorm: 0xd8f4ff }[id], { fbos: 7, retail: 11, pg: 13, dorm: 11 }[id], 10, 1.6); inner.position.set(x, b.h * 0.5, 2.7); city.add(inner);
    const h = new Mesh(new BoxGeometry(b.w + 0.4, b.h + 0.6, 3.4), new MeshBasicMaterial({ visible: false })); h.position.set(x, b.h / 2, 0); h.userData.id = id; city.add(h); hits.push(h);
  }
  const people = [[0xf2b65a, 0x3d4b66, 1, -13, 2.0], [0x18a3a0, 0x14161a, -1, 6, 2.6], [0xd9002a, 0x3d4b66, 1, 1, 2.3], [0xffffff, 0x2b3a8c, -1, 13, 1.9]].map(([a, b, dir, x0, z]) => { const p = person(a, b); p.g.rotation.y = dir * Math.PI / 2; p.g.position.z = z; city.add(p.g); return { ...p, dir, x0, z }; });
  const auto = rickshaw(); auto.g.position.z = 4.6; city.add(auto.g);
  const scoot = scooter(); scoot.position.z = 6.7; scoot.rotation.y = Math.PI; city.add(scoot);

  // camera: an overview plus one close-up per building
  const cam = new PerspectiveCamera(28, 1, 0.5, 260), pos = new Vector3(), look = new Vector3(), toPos = new Vector3(), toLook = new Vector3(), ptr = new Vector2(), sway = new Vector2();
  // picture: scene, then bloom from anything brighter than white, tone mapping, colour grade
  const composer = new EffectComposer(renderer, new WebGLRenderTarget(4, 4, { type: HalfFloatType, samples: lite ? 2 : 4 }));
  composer.addPass(new RenderPass(scene, cam));
  const bloom = new UnrealBloomPass(new Vector2(256, 256), 0.26, 0.5, 1.05); composer.addPass(bloom); composer.addPass(new OutputPass());
  composer.addPass(new ShaderPass({ uniforms: { tDiffuse: { value: null } }, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: `uniform sampler2D tDiffuse; varying vec2 vUv;
      void main(){ vec3 c = texture2D(tDiffuse, vUv).rgb; float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = mix(vec3(l), c, 1.12); c = mix(c, c * c * (3.0 - 2.0 * c), 0.28);
        c += mix(vec3(-0.004, 0.004, 0.022), vec3(0.018, 0.006, -0.012), smoothstep(0.1, 0.8, l));
        c += (fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) / 200.0; gl_FragColor = vec4(c, 1.0); }` }));
  let view = null, W = 1, H = 1, film = true, count = 0;
  const fit = () => { renderer.setPixelRatio(ratio); renderer.setSize(W, H, false); composer.setPixelRatio(ratio); composer.setSize(W, H); bloom.setSize(W * ratio * 0.5, H * ratio * 0.5); };
  const order = [null, 'dorm', 'pg', 'retail', 'fbos'];
  /** Where the camera stands and looks for one stop, for the current screen shape. */
  function shot(id) {
    const a = W / H, wide = a > 1.35, tall = a < 0.95;
    if (!id) {
      if (wide) return [new Vector3(-7.5, 6.6, Math.max(23, 45 / Math.pow(a, 0.72)) + 4), new Vector3(-0.4, 5.1, 0)];
      if (tall) { const d = 19 / a; return [new Vector3(3.6, 6.4, d), new Vector3(6.4, d * 0.125, 0)]; }
      return [new Vector3(1.4, 6.4, 33), new Vector3(5.2, 4.6, 0)];
    }
    const b = blocks[id];
    if (tall) { const d = Math.max(14.6, b.h * 2.3) / a; return [new Vector3(b.x - 3.4, b.h * 0.42 + 2.6, d), new Vector3(b.x, d * 0.128, 0)]; }
    const off = wide && W > 820 ? -3.6 : 0;
    return [new Vector3(b.x - 4.2 + off * 0.6, b.h * 0.5 + 2.6, (wide ? 13.5 : 12.5) + b.h * (wide ? 0.75 : 0.95)), new Vector3(b.x + off, b.h * (wide ? 0.62 : 0.56), 0)];
  }
  let shots = [], trip = 0;
  function aim(jump) {
    shots = order.map(shot);
    if (view) { const [p, l] = shot(view); toPos.copy(p); toLook.copy(l); }
    else { // travel along the stops: rest at each one, then ease to the next with a small pull-back
      const x = Math.min(order.length - 1.0001, Math.max(0, trip * (order.length - 1))), i = x | 0, f = Math.min(1, Math.max(0, (x - i - 0.22) / 0.56)), e = f * f * (3 - 2 * f);
      toPos.lerpVectors(shots[i][0], shots[i + 1][0], e); toLook.lerpVectors(shots[i][1], shots[i + 1][1], e); toPos.z += Math.sin(Math.PI * e) * 2.2;
    }
    if (jump) { pos.copy(toPos); look.copy(toLook); }
  }
  function resize() {
    const r = canvas.getBoundingClientRect(); if (!r.width || !r.height) return;
    W = r.width; H = r.height; fit(); cam.aspect = W / H; cam.updateProjectionMatrix(); aim(true); if (!running) draw(0);
  }

  renderer.shadowMap.autoUpdate = false; cam.layers.enable(1);
  const reflect = mirror.onBeforeRender; mirror.onBeforeRender = function (...a) { if (still || count % (lite ? 3 : 2) === 0 || count < 3) reflect.apply(mirror, a); };
  let t = 4, last = 0, raf = 0, running = false, slow = 0, dead = false, hover = null;
  function draw(dt) {
    t += dt;
    for (const b of Object.values(blocks)) { b.tick(t, dt); const goal = b.id === hover ? 0.16 : 0; b.lift += (goal - b.lift) * Math.min(1, dt * 9); b.group.position.y = b.lift; }
    for (const p of people) { const x = p.x0 + p.dir * t * 0.55; p.g.position.x = ((((x + 17) % 34) + 34) % 34) - 17; p.walk(t + p.x0); }
    const ax = ((t * 2.4 + 12) % 46) - 23; auto.g.position.x = ax; auto.roll(-ax / 0.2); auto.g.position.y = -0.06 + Math.sin(t * 14) * 0.008;
    scoot.position.x = 23 - ((t * 3.6 + 6) % 46); scoot.position.y = -0.06;
    const e = 1 - Math.exp(-dt * 7);
    pos.lerp(toPos, e); look.lerp(toLook, e); sway.lerp(ptr, 1 - Math.exp(-dt * 4));
    cam.position.set(pos.x + sway.x * 1.5 + Math.sin(t * 0.16) * 0.35, pos.y - sway.y * 0.7, pos.z); cam.lookAt(look.x, look.y, look.z); far.position.x = look.x * 0.16 + sway.x * 0.5; stars.position.x = look.x * 0.6 + sway.x;
    beam.uniforms.time.value = t;
    count++; renderer.shadowMap.needsUpdate = still || count % (lite ? 4 : 2) === 0; // shadows and mirror do not need every frame
    if (film) composer.render(dt); else renderer.render(scene, cam);
  }
  const steps = [() => { ratio = Math.min(ratio, 1.25); fit(); }, () => { mirror.visible = false; }, () => { ratio = 1; fit(); }, () => { film = false; }, () => { sun.castShadow = false; }];
  function frame(now) {
    raf = requestAnimationFrame(frame);
    const dt = last ? (now - last) / 1000 : 0; last = now;
    // Slow device? Give up one effect at a time until it runs smoothly: sharpness, mirror, bloom, shadows.
    if (!still && count > 12 && dt > 0.026) { if ((slow += dt > 0.2 ? 8 : dt > 0.045 ? 2 : 1) > 20) { slow = 0; const step = steps.shift(); if (step) step(); } } else if (slow > 0) slow -= 0.34;
    draw(Math.min(dt, 0.05));
  }
  const api = {
    play() { if (!running && !dead) { running = true; last = 0; raf = requestAnimationFrame(frame); } },
    pause() { running = false; cancelAnimationFrame(raf); },
    /** 0 = whole street, 1 = last building. Driven by the page's scroll position. */
    travel(v) { trip = v; aim(false); if (!running && !dead) { aim(true); draw(0); } },
    snap(id, time) { view = blocks[id] ? id : null; t = time || t; aim(true); draw(0); draw(0); },
    stats: () => ({ calls: renderer.info.render.calls, tris: renderer.info.render.triangles }),
  };
  const ray = new Raycaster(), nd = new Vector2();
  const pick = (e) => { const r = canvas.getBoundingClientRect(); nd.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); ray.setFromCamera(nd, cam); const h = ray.intersectObjects(hits, false)[0]; return h ? h.object.userData.id : null; };
  canvas.addEventListener('pointermove', (e) => { if (e.pointerType !== 'mouse') return; const r = canvas.getBoundingClientRect(); ptr.set(((e.clientX - r.left) / r.width) * 2 - 1, ((e.clientY - r.top) / r.height) * 2 - 1); hover = pick(e); canvas.style.cursor = hover ? 'pointer' : ''; });
  canvas.addEventListener('pointerleave', () => { ptr.set(0, 0); hover = null; });
  canvas.addEventListener('click', (e) => { const id = pick(e); if (id && onPick) onPick(id); });
  canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); api.pause(); dead = true; if (onLost) onLost(); });
  canvas.addEventListener('webglcontextrestored', () => { dead = false; api.play(); if (onReady) onReady(); });
  if ('ResizeObserver' in window) new ResizeObserver(resize).observe(canvas); else window.addEventListener('resize', resize);
  resize(); aim(true);
  await renderer.compileAsync(scene, cam).catch(() => {}); // prepare everything first, so the first moving frame is smooth
  draw(0);
  if (onReady) onReady();
  return api;
}
