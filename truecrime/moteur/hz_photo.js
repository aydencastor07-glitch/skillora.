// Histozy : matières photo (CC0, img/hz), ciel et lumière réels, usure des objets, arbres photo toujours tournés vers la caméra.
import * as THREE from 'three';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { fbm } from './moody_acteurs.js';
const D = './img/hz/', tl = new THREE.TextureLoader(); export const PH = {};
const tex = (n, srgb = true, r = 0) => tl.loadAsync(D + n).then(t => { if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (r) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; });
export async function photos(renderer) {
  const N = { ciel: ['ciel.jpg'], herbe: ['herbe.jpg', true, 1], herbeN: ['herbe_n.jpg', false, 1], terre: ['terre.jpg', true, 1], terreN: ['terre_n.jpg', false, 1], ecorce: ['ecorce.jpg', true, 1], rocheN: ['roche_n.jpg', false, 1], tissuN: ['tissu_n.jpg', false, 1], foret: ['foret.webp', true, 1], a0: ['arbre1.webp'], a1: ['arbre2.webp'], a2: ['arbre3.webp'], a3: ['arbre4.webp'] };
  await Promise.all(Object.entries(N).map(async ([k, a]) => { PH[k] = await tex(...a); })); const [lac, coul] = await Promise.all(['lac.hdr', 'couloir.hdr'].map(n => new HDRLoader().loadAsync(D + n)));
  // direction du soleil dans la photo
  { const d = lac.image.data, w = lac.image.width, h = lac.image.height; let m = 0, mi = 0; const un = lac.type === THREE.HalfFloatType ? THREE.DataUtils.fromHalfFloat : x => x; for (let y = 0; y < h / 2; y += 2) for (let x = 0; x < w; x += 2) { const i = (y * w + x) * 4, l = un(d[i]) + un(d[i + 1]) + un(d[i + 2]); if (l > m) { m = l; mi = i / 4; } } PH.su = (mi % w) / w; PH.sv = Math.floor(mi / w) / h; PH.rot = 0; }
  const pm = new THREE.PMREMGenerator(renderer);
  // éclairage : la photo du ciel au-dessus, la route et l'herbe en dessous (la photo d'origine a de la neige)
  { const s = new THREE.Scene(); lac.mapping = THREE.EquirectangularReflectionMapping; s.background = lac; s.backgroundRotation.set(0, ROT, 0); const g = new THREE.Mesh(new THREE.SphereGeometry(40, 40, 20, 0, 6.2832, Math.PI / 2 + 0.01, Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#3a3a33', side: THREE.BackSide })); s.add(g); PH.env = pm.fromScene(s, 0, 0.1, 100).texture; }
  coul.mapping = THREE.EquirectangularReflectionMapping; PH.envInt = pm.fromEquirectangular(coul).texture;
  // fond : la photo 6K du ciel, placée au-dessus de l'horizon
  const c = document.createElement('canvas'), I = PH.ciel.image; c.width = I.width; c.height = I.width / 2; const g = c.getContext('2d'); g.fillStyle = '#7b8a90'; g.fillRect(0, 0, c.width, c.height); g.drawImage(I, 0, 0); PH.fond = new THREE.CanvasTexture(c); PH.fond.colorSpace = THREE.SRGBColorSpace; PH.fond.mapping = THREE.EquirectangularReflectionMapping; PH.fond.generateMipmaps = false; PH.fond.minFilter = THREE.LinearFilter; return PH;
}
export const ROT = 1.42;                        // orientation du ciel (soleil à gauche-devant de la route)
export const SOLEIL = (() => { const a = (0.578 - 0.5) * 2 * Math.PI, el = 0.42; const x = Math.cos(a) * Math.cos(el), z = Math.sin(a) * Math.cos(el), r = ROT; return new THREE.Vector3(x * Math.cos(r) + z * Math.sin(r), Math.sin(el), -x * Math.sin(r) + z * Math.cos(r)).normalize(); })();

// ---------- usure : grain, micro-rayures, saleté en bas, variations de brillance ----------
const BRUIT = `varying vec3 vUs; varying float vUy; float hu(vec3 p){ p = fract(p * .3183 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float nu(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(mix(hu(i), hu(i + vec3(1,0,0)), f.x), mix(hu(i + vec3(0,1,0)), hu(i + vec3(1,1,0)), f.x), f.y), mix(mix(hu(i + vec3(0,0,1)), hu(i + vec3(1,0,1)), f.x), mix(hu(i + vec3(0,1,1)), hu(i + vec3(1,1,1)), f.x), f.y), f.z); }`;
export function usure(m, o = {}) {
  if (!m || m.userData.use || !m.isMeshStandardMaterial || m.transparent || (m.emissiveIntensity > 1 && m.emissive && m.emissive.getHex())) return m; m.userData.use = 1; const { ech = 6, sale = 0.5, bas = 0.5, grain = 1, haut = 0.9 } = o, av = m.onBeforeCompile, ck = m.customProgramCacheKey ? m.customProgramCacheKey() : '';
  m.onBeforeCompile = (q, r) => { if (av) av.call(m, q, r); q.vertexShader = q.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vUs; varying float vUy;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvUs = position; vUy = (modelMatrix * vec4(position, 1.)).y;');
    const F = v => v.toFixed(3); q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\n' + BRUIT)
      .replace('#include <color_fragment>', `#include <color_fragment>\nfloat u1 = nu(vUs * ${F(ech)}) * .6 + nu(vUs * ${F(ech * 3.1)}) * .4, uf = 1. - smoothstep(.25, .9, length(fwidth(vUs * ${F(ech * 34)}))), u2 = nu(vUs * ${F(ech * 34)}), uray = smoothstep(.80, .9, nu(vec3(vUs.x * ${F(ech * 1.2)}, vUs.y * ${F(ech * 40)}, vUs.z * ${F(ech * 1.2)}))) * uf;
        float uboue = clamp((1. - smoothstep(0., ${F(haut)}, vUy)) * ${F(bas)} * (.35 + 1.1 * u1), 0., .85) + smoothstep(.62, .95, u1) * ${F(sale * 0.3)}; diffuseColor.rgb *= 1. - ${F(sale * 0.22)} * (1. - u1); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.105, .088, .066) * (.7 + .6 * u2), clamp(uboue, 0., .8)); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * 1.25 + .012, uray * ${F(0.25 * sale)});`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\nroughnessFactor = clamp(roughnessFactor + (u1 - .45) * ${F(0.34 * sale)} + uboue * .55 + uray * .12, .05, 1.);`)
      .replace('#include <clearcoat_normal_fragment_begin>', `{ float hu2 = (u2 * uf + u1 * .6) * ${F(0.0011 * grain)}; vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition), R1 = cross(sy, normal), R2 = cross(normal, sx); float de = dot(sx, R1); vec3 gr = sign(de) * (dFdx(hu2) * R1 + dFdy(hu2) * R2); normal = normalize(abs(de) * normal - gr); }\n#include <clearcoat_normal_fragment_begin>`);
    if (m.isMeshPhysicalMaterial) q.fragmentShader = q.fragmentShader.replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\n#ifdef USE_CLEARCOAT\nmaterial.clearcoat *= 1. - clamp(uboue * 1.3, 0., .9); material.clearcoatRoughness = clamp(material.clearcoatRoughness + u1 * .09 + uray * .2, .03, 1.);\n#endif'); };
  m.customProgramCacheKey = () => ck + 'us' + [ech, sale, bas, grain, haut].join(); return m;
}
export const user = (O, o) => O.traverse(q => { if (q.isMesh) for (const m of Array.isArray(q.material) ? q.material : [q.material]) usure(m, o); });

// ---------- arbres photo ----------
export function arbres(G, points, map, larg) { // points : [x, y, z, hauteur, teinte]
  const g = new THREE.PlaneGeometry(1, 1); g.translate(0, 0.5, 0); const m = new THREE.MeshBasicMaterial({ map, alphaTest: 0.3, side: THREE.DoubleSide }); m.onBeforeCompile = q => {  q.vertexShader = q.vertexShader.replace('#include <project_vertex>', `vec3 ce = (modelMatrix * instanceMatrix * vec4(0., 0., 0., 1.)).xyz, dv = cameraPosition - ce; dv.y = 0.; dv = normalize(dv); vec3 dr = vec3(dv.z, 0., -dv.x); vec3 wp = ce + dr * position.x * length(instanceMatrix[0].xyz) * sign(instanceMatrix[2].z) + vec3(0., 1., 0.) * position.y * length(instanceMatrix[1].xyz); vec4 mvPosition = viewMatrix * vec4(wp, 1.); gl_Position = projectionMatrix * mvPosition;`); };
  const im = new THREE.InstancedMesh(g, m, points.length), M = new THREE.Matrix4(), c = new THREE.Color(); points.forEach((p, i) => { M.makeScale(p[3] * larg, p[3], i % 2 ? 1 : -1); M.setPosition(p[0], p[1], p[2]); im.setMatrixAt(i, M); im.setColorAt(i, Array.isArray(p[4]) ? c.setRGB(...p[4]) : c.setRGB(p[4], p[4], p[4] * 0.96)); }); im.frustumCulled = false; G.add(im); return im;
}
