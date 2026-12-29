// Noyau de rendu 3D commun (extrait de la v5) : HDR, occlusion ambiante, profondeur de champ, halo, étalonnage, lumières, aides de mise en scène.
import * as THREE from 'three';
export const V = (x, y, z) => new THREE.Vector3(x, y, z);
export const etat = { D: 1 };
export const W = 1080, H = 1920, PI = Math.PI, sin = Math.sin, cos = Math.cos, abs = Math.abs;
export const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), L = (a, b, t) => a + (b - a) * t, seg = (t, a, b) => clamp((t - a) / (b - a)), E = (t, a = 0, b = 1) => { const u = seg(t, a, b); return u * u * (3 - 2 * u); };
export const LV = (a, b, t) => a.clone().lerp(b, t);

// ======================================================================
// RENDU : HDR + occlusion ambiante + profondeur de champ + halo + étalonnage
// ======================================================================
export const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.toneMapping = THREE.NoToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
const NP = { value: 0.03 };
export const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(38, W / H, 0.03, 400);
export const RT = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }); RT.depthTexture = new THREE.DepthTexture(W, H, THREE.UnsignedIntType);
export const petite = (d) => new THREE.WebGLRenderTarget(W / d, H / d, { type: THREE.HalfFloatType, depthBuffer: false }), AO1 = petite(2), AO2 = petite(2), B1 = petite(6), B2 = petite(6);
export const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)), sq = new THREE.Scene(), cq = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); quad.frustumCulled = false; sq.add(quad);
export const vs = 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy, 0., 1.); }';
export const commun = 'varying vec2 u; uniform sampler2D tC, tD, tA, tB; uniform float np, fp, asp, thf; float zv(vec2 p){ float d = texture2D(tD, p).x; return np * fp / (fp - d * (fp - np)); } float ha(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); } bool mauvais(vec3 c){ return any(isnan(c)) || !(c.x > -1. && c.y > -1. && c.z > -1.); } bool mauvais(float c){ return isnan(c) || !(c > -1.); }';   // mauvais : pixel invalide (NaN), sinon le flou l'étale en tache blanche
export const passe = (f, un = {}) => new THREE.ShaderMaterial({ vertexShader: vs, fragmentShader: commun + f, uniforms: Object.assign({ tC: { value: null }, tD: { value: RT.depthTexture }, tA: { value: null }, tB: { value: null }, np: NP, fp: { value: 400 }, asp: { value: W / H }, thf: { value: 0.3 } }, un), depthTest: false, depthWrite: false });
export const pAO = passe(`uniform float ray; vec3 pos(vec2 p){ float z = zv(p); return vec3((p * 2. - 1.) * vec2(thf * asp, thf) * z, -z); }
void main(){ vec3 P = pos(u); if (-P.z > 60.) { gl_FragColor = vec4(1.); return; } vec2 e = vec2(1.5 / 540., 1.5 / 960.); vec3 a = pos(u + vec2(e.x, 0.)) - P, a2 = P - pos(u - vec2(e.x, 0.)), b = pos(u + vec2(0., e.y)) - P, b2 = P - pos(u - vec2(0., e.y)); vec3 N = normalize(cross(abs(a.z) < abs(a2.z) ? a : a2, abs(b.z) < abs(b2.z) ? b : b2));
 float R = ray * (1. + -P.z * .05), o = 0., r0 = ha(gl_FragCoord.xy) * 6.283; float px = min(R / (-P.z * thf * 2.), .12); for (int i = 0; i < 12; i++) { float k = (float(i) + .6) / 12., t = r0 + float(i) * 2.4; vec2 q = u + vec2(cos(t) / asp, sin(t)) * px * k; vec3 v = pos(q) - P; float d = length(v); o += max(0., dot(v / (d + 1e-4), N) - .12) * smoothstep(R * 1.8, R * .3, d); } gl_FragColor = vec4(vec3(clamp(1. - o / 12. * 1.9, 0., 1.)), 1.); }`, { ray: { value: 0.35 } });
export const pFl = passe(`uniform vec2 dir; void main(){ float z = zv(u), s = 0., w = 0.; for (int i = -3; i <= 3; i++) for (int j = -1; j <= 1; j++) { vec2 q = u + (dir * float(i) + dir.yx * float(j)) * 1.; float g = exp(-abs(zv(q) - z) / (.03 * z)), a = texture2D(tA, q).r; if (mauvais(a)) continue; s += a * g; w += g; } gl_FragColor = vec4(vec3(w > 0. ? s / w : 1.), 1.); }`, { dir: { value: new THREE.Vector2(1 / 540, 0) } });
export const pBr = passe(`uniform vec2 dir; uniform float ini; void main(){ vec3 s = vec3(0.); float w = 0.; for (int i = -7; i <= 7; i++) { float g = exp(-float(i * i) / 18.); vec3 c = texture2D(tC, u + dir * float(i)).rgb; if (mauvais(c)) continue; c = min(c, vec3(12.)); if (ini > .5) c = max(c - 1.05, 0.); s += c * g; w += g; } gl_FragColor = vec4(w > 0. ? s / w : vec3(0.), 1.); }`, { dir: { value: new THREE.Vector2() }, ini: { value: 0 } });
export const pFin = passe(`uniform float cmax, foc, ouv, exp_, gr, cctv, vig, halo, sat, tps, nett; uniform vec3 tO, tL; uniform vec2 zc; uniform float zz;
 float coc(float z){ return clamp(ouv * abs(z - foc) / z, 0., cmax); }
 vec3 aces(vec3 x){ return clamp((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0., 1.); }
 float bruit(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33 + fract(tps * 7.13) * 40.); return fract((q.x + q.y) * q.z); }
 void main(){ vec2 p = u; if (cctv > .5) { p = zc + (p - .5) / zz; vec2 c = p - .5; p = .5 + c * (1. + .18 * dot(c, c)); vec2 R = vec2(360., 640.) * 1.0; vec2 q = (floor((u) * R) + .5) / R; q = zc + (q - .5) / zz; c = q - .5; p = .5 + c * (1. + .18 * dot(c, c)); p.x += .0016 * sin(u.y * 700. + tps * 40.) * step(.985, bruit(vec2(floor(u.y * 90.), 3.))); }
  float z = zv(p), r = coc(z); vec3 c = texture2D(tC, p).rgb; if (mauvais(c)) { c = vec3(0.); float n = 0.; for (int i = -2; i <= 2; i++) for (int j = -2; j <= 2; j++) { vec3 e = texture2D(tC, p + vec2(float(i) / 1080., float(j) / 1920.)).rgb; if (!mauvais(e)) { c += min(e, vec3(2.6)); n += 1.; } } c /= max(n, 1.); } c *= mix(1., texture2D(tA, p).r, .92); 
  if (ouv > 0.) { float w = 1.; float r0 = ha(gl_FragCoord.xy) * 6.283; float rm = max(r, .0045 * step(.0001, ouv)); for (int i = 0; i < 26; i++) { float k = sqrt((float(i) + .5) / 26.), t = r0 + float(i) * 2.399963; vec2 q = p + vec2(cos(t) / asp, sin(t)) * k * max(r, .008) * asp; float zq = zv(q), rq = coc(zq); float g = zq < z - .02 * z ? smoothstep(k * .008 - .001, k * .008 + .001, rq) * step(.0008, rq) : smoothstep(0., 1., min(r, rq * 1.6 + .0001) / (k * max(r, .008)) - .02); g *= step(.0006, max(r, rq)); vec3 s = texture2D(tC, q).rgb; if (mauvais(s)) continue; s = min(s, vec3(2.6)) * mix(1., texture2D(tA, q).r, .92); c += s * g; w += g; } c /= w; }
  c += texture2D(tB, p).rgb * halo; c *= exp_; c = aces(c); c = pow(c, vec3(1. / 2.2)); float l = dot(c, vec3(.3, .59, .11)); c = mix(vec3(l), c, sat); c = mix(c * tO, c * tL, smoothstep(.1, .8, l)); c = mix(c, c * c * (3. - 2. * c), nett);
  vec2 d = u - .5; float v = 1. - vig * smoothstep(.25, .85, length(d * vec2(1., .92))); 
  if (cctv > .5) { l = dot(c, vec3(.3, .59, .11)); l = pow(l, .85) * 1.02 + .02; l += (bruit(floor(u * vec2(360., 640.))) - .5) * .17; l *= .88 + .12 * sin(u.y * 640. * 3.1416); l += .06 * smoothstep(.03, 0., abs(fract(u.y + tps * .23) - .5)); c = vec3(l) * vec3(.93, 1., .96); }
  c *= v; c += (bruit(gl_FragCoord.xy) - .5) * gr; gl_FragColor = vec4(c, 1.); }`, { cmax: { value: 0.016 }, foc: { value: 3 }, ouv: { value: 0 }, exp_: { value: 1 }, gr: { value: 0.05 }, cctv: { value: 0 }, vig: { value: 0.5 }, halo: { value: 0.35 }, sat: { value: 1 }, tps: { value: 0 }, nett: { value: 0.35 }, tO: { value: new THREE.Color(1, 1, 1) }, tL: { value: new THREE.Color(1, 1, 1) }, zc: { value: new THREE.Vector2(0.5, 0.5) }, zz: { value: 1 } });
// ---------- flou de mouvement (désactivé par défaut) : vitesse de chaque pixel recalculée depuis la profondeur ;
// les objets mobiles sont déclarés par une boîte (matrice actuelle inverse + matrice précédente) pour rester nets quand la caméra les suit.
export const flou = { on: false, force: 1, vp: new THREE.Matrix4(), objets: [] };       // objets : { inv, prev, min, max }
let RTv = null, RTm = null; const NB = 10;
const pVel = passe(`uniform mat4 cw, vp, inv[${NB}], prv[${NB}]; uniform vec3 mn[${NB}], mx[${NB}]; uniform int nb; void main(){ float z = zv(u); vec4 w = cw * vec4((u * 2. - 1.) * vec2(thf * asp, thf) * z, -z, 1.); vec4 a = w; float id = 0.; if (z < 120. && w.y > .012) { for (int i = 0; i < ${NB}; i++) { if (i >= nb) break; vec3 l = (inv[i] * w).xyz; if (all(greaterThan(l, mn[i])) && all(lessThan(l, mx[i]))) { a = prv[i] * vec4(l, 1.); id = float(i + 1); break; } } } vec4 c = vp * a; vec2 p = c.w > .01 ? c.xy / c.w * .5 + .5 : u; gl_FragColor = vec4(u - p, id, 1.); }`, { cw: { value: new THREE.Matrix4() }, vp: { value: new THREE.Matrix4() }, inv: { value: Array.from({ length: NB }, () => new THREE.Matrix4()) }, prv: { value: Array.from({ length: NB }, () => new THREE.Matrix4()) }, mn: { value: Array.from({ length: NB }, () => new THREE.Vector3()) }, mx: { value: Array.from({ length: NB }, () => new THREE.Vector3()) }, nb: { value: 0 } });
const pFlou = passe(`uniform float force; void main(){ vec3 m = texture2D(tA, u).xyz; vec2 v = m.xy * force; float l = length(v * vec2(asp, 1.)); if (l > .11) v *= .11 / l; vec3 c = texture2D(tC, u).rgb; if (l < .0006) { gl_FragColor = vec4(c, 1.); return; } c = min(c, vec3(8.)); float w = 1., j = ha(gl_FragCoord.xy); for (int i = 0; i < 13; i++) { float k = (float(i) + j) / 13. - .5; vec2 q = u + v * k; if (q.x < 0. || q.y < 0. || q.x > 1. || q.y > 1.) continue; if (abs(texture2D(tA, q).z - m.z) > .5) continue; c += min(texture2D(tC, q).rgb, vec3(8.)); w += 1.; } gl_FragColor = vec4(c / w, 1.); }`, { force: { value: 1 } });
function flouter() {
  if (!RTv) { RTv = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, depthBuffer: false, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); RTm = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, depthBuffer: false }); }
  const U = pVel.uniforms, O = flou.objets.slice(0, NB); U.cw.value.copy(camera.matrixWorld); U.vp.value.copy(flou.vp); U.nb.value = O.length; O.forEach((o, i) => { U.inv.value[i].copy(o.inv); U.prv.value[i].copy(o.prev); U.mn.value[i].copy(o.min); U.mx.value[i].copy(o.max); });
  tirer(pVel, RTv); pFlou.uniforms.tA.value = RTv.texture; pFlou.uniforms.tC.value = RT.texture; pFlou.uniforms.force.value = flou.force; tirer(pFlou, RTm); return RTm.texture;
}
export function tirer(m, cible) { quad.material = m; renderer.setRenderTarget(cible); renderer.render(sq, cq); }
export function image(t) { NP.value = camera.near;
  const th = Math.tan(camera.fov * PI / 360); for (const p of [pAO, pFl, pBr, pFin, pVel, pFlou]) { p.uniforms.thf.value = th; }
  renderer.setRenderTarget(RT); renderer.render(scene, camera); const coul = flou.on ? flouter() : RT.texture;
  tirer(pAO, AO1); pFl.uniforms.tA.value = AO1.texture; pFl.uniforms.dir.value.set(1 / 540, 0); tirer(pFl, AO2); pFl.uniforms.tA.value = AO2.texture; pFl.uniforms.dir.value.set(0, 1 / 960); tirer(pFl, AO1);
  pBr.uniforms.tC.value = coul; pBr.uniforms.ini.value = 1; pBr.uniforms.dir.value.set(2.2 / 180, 0); tirer(pBr, B1); pBr.uniforms.tC.value = B1.texture; pBr.uniforms.ini.value = 0; pBr.uniforms.dir.value.set(0, 2.2 / 320); tirer(pBr, B2);
  const f = pFin.uniforms; f.tC.value = coul; f.tA.value = AO1.texture; f.tB.value = B2.texture; f.tps.value = t; tirer(pFin, null);
}

// ---------- lumières : toujours les mêmes, déplacées de scène en scène ----------
export const soleil = new THREE.DirectionalLight('#fff', 0); soleil.castShadow = true; soleil.shadow.mapSize.set(3072, 3072); soleil.shadow.bias = -0.0005; soleil.shadow.normalBias = 0.055; soleil.shadow.radius = 2; scene.add(soleil, soleil.target);
export const hemi = new THREE.HemisphereLight('#fff', '#444', 0.3); scene.add(hemi);
export const spot = new THREE.SpotLight('#fff', 0, 14, 0.7, 0.6, 1.6); spot.castShadow = true; spot.shadow.mapSize.set(1536, 1536); spot.shadow.bias = -0.0006; spot.shadow.normalBias = 0.012; spot.shadow.camera.near = 0.08; spot.shadow.radius = 3; scene.add(spot, spot.target);
export const PT = [0, 1, 2, 3].map(() => { const p = new THREE.PointLight('#fff', 0, 12, 1.7); scene.add(p); return p; });
export const pt = (i, c, k, x, y, z, d = 12) => { PT[i].color.set(c); PT[i].intensity = k; PT[i].position.set(x, y, z); PT[i].distance = d; };
export const sp = (c, k, a, b, ang = 0.7, pen = 0.6, d = 16) => { spot.color.set(c); spot.intensity = k; spot.position.copy(a); spot.target.position.copy(b); spot.target.updateMatrixWorld(); spot.angle = ang; spot.penumbra = pen; spot.distance = d; };
export const so = (c, k, dir, cen, r = 16) => { soleil.color.set(c); soleil.intensity = k; soleil.position.copy(cen).addScaledVector(dir.clone().normalize(), 45); soleil.target.position.copy(cen); soleil.target.updateMatrixWorld(); const s = soleil.shadow.camera; if (s.right !== r) { Object.assign(s, { left: -r, right: r, top: r, bottom: -r, near: 5, far: 95 }); s.updateProjectionMatrix(); } };
export const he = (a, b, k) => { hemi.color.set(a); hemi.groundColor.set(b); hemi.intensity = k; };
export const grade = (o) => { const f = pFin.uniforms; f.exp_.value = o.e ?? 1; f.sat.value = o.s ?? 1; f.vig.value = o.v ?? 0.45; f.halo.value = o.h ?? 0.35; f.gr.value = o.g ?? 0.04; f.nett.value = o.n ?? 0.35; f.tO.value.setRGB(...(o.o || [1, 1, 1])); f.tL.value.setRGB(...(o.l || [1, 1, 1])); };

export const FULL = { pelvis: 1, spineAbs: 1, legs: 1, arms: 1, root: 1, headAbs: 0.5 };
// attente : appui de face, respiration et léger report de poids ; bras détendus le long du corps
export const IDLE = (t, ph = 0) => [{ clip: 'idle', mode: 'abs', t: 2.5 + 0.55 * sin(t * 0.8 + ph * 2.1), k: 1, w: { legs: 1, arms: 0, spineAbs: 0.4, pelvis: 0.35, root: 1 } }];
export const REPOS = (t, ph = 0) => { const s = sin(t * 1.7 + ph), c = cos(t * 1.1 + ph); return { lX: 0.17 + 0.035 * s, rX: 0.15 - 0.03 * c, lZ: 0.13 + 0.015 * c, rZ: -0.13 + 0.015 * s, lEl: -0.2 - 0.04 * s, rEl: -0.23 + 0.04 * c, lWrX: -0.05, rWrX: -0.05, lCurl: 0.45, rCurl: 0.45 }; };
// marche : jambes et bassin en capture de mouvement ; bras balancés en opposition, poignets souples (les bras captés restaient pliés devant)
export const CYCLE = { slowwalk: 1.1 * 1.3333, walk2: 1.41 * 1.0667 };
export const MARCHE = (d, clip = 'slowwalk') => { const v = { slowwalk: 1.1, walk2: 1.41 }[clip], c = { slowwalk: 1.3333, walk2: 1.0667 }[clip]; return [{ clip, mode: 'abs', t: ((d / v) % c + c) % c, k: 1, w: { ...FULL, arms: 0 } }]; };
export function BRAS(d, clip = 'slowwalk', amp = null) { const f = (d / CYCLE[clip] - (clip === 'walk2' ? 0.3 : 0.24)) * 2 * PI, A = amp ?? (clip === 'walk2' ? 0.46 : 0.36), o = {}; for (const [s, q, e] of [['r', -1, 1], ['l', 1, -1]]) { const x = q * cos(f), av = Math.max(0, -x), x2 = q * cos(f - 0.45); o[s + 'X'] = 0.17 + A * x; o[s + 'Z'] = -e * (0.1 + 0.02 * abs(x)); o[s + 'El'] = -(0.16 + A * 0.5 * Math.max(0, -x2)); o[s + 'WrX'] = -0.06 + 0.1 * x2; o[s + 'Curl'] = 0.42 + 0.08 * av; } return o; }
export const yaw = d => Math.atan2(d.x, d.z);
export function J(a, pos, ry, t, p = {}, f = {}, look = null) { a.visible = true; a.root.position.copy(pos); a.root.rotation.set(0, ry, 0); a.root.updateMatrixWorld(true); a.poser({ mo: IDLE(t, a.h.o.seed), ...REPOS(t, a.h.o.seed), ...p }, f, look, t); }
// marche de A à B sur [t0,t1] ; à l'arrivée, attente vivante
export function va(a, P0, P1, k, t0, t1, t, o = {}) { const d = P1.clone().sub(P0), D = d.length(), u = seg(k, t0, t1), pos = LV(P0, P1, u); const ry = o.ry ?? yaw(d), m = u > 0 && u < 1; J(a, pos, ry, t, { ...(m ? { mo: MARCHE(D * u + (o.ph || 0), o.clip), ...BRAS(D * u + (o.ph || 0), o.clip) } : {}), ...(o.p || {}) }, o.f || {}, o.look || null); return pos; }
export function cam(p, c, fov = 38, ouv = 0, foc = null) { camera.position.copy(p); camera.up.set(0, 1, 0); camera.lookAt(c); camera.fov = fov; pFin.uniforms.ouv.value = ouv; pFin.uniforms.foc.value = foc ?? p.distanceTo(c); }
export const plans = (k, c) => { let i = 0; while (i + 1 < c.length && k >= c[i + 1] - 1e-6) i++; return [i, k - c[i], (c[i + 1] ?? etat.D) - c[i]]; };
export const secoue = (t, a) => { camera.position.x += a * sin(t * 43); camera.position.y += a * cos(t * 37); };
export const parle = (t, ph = 0) => clamp(0.12 + 0.5 * abs(sin(t * 10.5 + ph)) * (0.6 + 0.4 * sin(t * 3.7 + ph)));


// ---------- gestes ----------
export function local(pos, ry) { const f = V(sin(ry), 0, cos(ry)), g = V(cos(ry), 0, -sin(ry)); return (x, y, z) => pos.clone().addScaledVector(g, x).addScaledVector(f, z).add(V(0, y, 0)); }
export const dl = (ry) => (x, y, z) => V(x * cos(ry) + z * sin(ry), y, -x * sin(ry) + z * cos(ry));
export function leve(pos, ry, u, t) { const P = local(pos, ry), D2 = dl(ry), tr = 0.012 * sin(t * 15); const m = s => ({ p: P(s * L(0.2, 0.34, u) + tr, L(1.05, 1.62, u), L(0.3, 0.22, u)), f: LV(D2(0, -0.3, 1), D2(s * 0.12, 1, 0.05), u), n: LV(D2(-s, 0, 0), D2(0, 0.05, 1), u), doigts: [0.12, 0.1, 0.12, 0.18], ecart: 0.13 * u, pouce: [0.35, 0.08], coude: D2(s * 0.7, -1, -0.1) }); return { lMain: m(1), rMain: m(-1) }; }
export function dos(pos, ry) { const P = local(pos, ry), D2 = dl(ry); const m = s => ({ p: P(s * 0.085, 0.93, -0.215), f: D2(-s * 0.35, -0.95, -0.12), n: D2(s * 0.1, -0.05, -1), doigts: [0.45, 0.5, 0.55, 0.6], pouce: [0.3, 0.2], coude: D2(s * 1, -0.2, -0.9) }); return { lMain: m(1), rMain: m(-1) }; }
