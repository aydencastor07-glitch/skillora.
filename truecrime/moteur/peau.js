// Personnages plus réalistes : maillage lissé (silhouette ronde au lieu de facettes), peau vivante (pores, lumière qui diffuse sous la peau,
// brillance grasse, peau mouillée), yeux humides et injectés de sang, cils et sourcils poil par poil.
import * as THREE from 'three';
import { parPartie } from './moody_acteurs.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const nom = m => (Array.isArray(m.material) ? m.material[0] : m.material).name;

// ---------- lissage : chaque triangle est coupé en 4, les nouveaux points sont poussés sur la surface courbe donnée par les normales ----------
function couper(S, rond) { // S : { n, at: {nom:{a,t}}, mo: [[a]] } non indexé, 3 sommets par triangle
  const nt = S.n / 3, N = nt * 12, out = { n: N, at: {}, mo: null, si: new Uint16Array(N * 4), sw: new Float32Array(N * 4) };
  const PAT = [[0, 3, 5], [3, 1, 4], [5, 4, 2], [3, 4, 5]], ED = [[0, 1], [1, 2], [2, 0]];
  const lin = (a, t) => { const o = new Float32Array(N * t), v = new Float32Array(6 * t); for (let f = 0; f < nt; f++) { for (let c = 0; c < 3; c++) for (let k = 0; k < t; k++) v[c * t + k] = a[(f * 3 + c) * t + k]; for (let e = 0; e < 3; e++) for (let k = 0; k < t; k++) v[(3 + e) * t + k] = (v[ED[e][0] * t + k] + v[ED[e][1] * t + k]) / 2; for (let q = 0; q < 4; q++) for (let c = 0; c < 3; c++) for (let k = 0; k < t; k++) o[(f * 12 + q * 3 + c) * t + k] = v[PAT[q][c] * t + k]; } return o; };
  for (const k in S.at) out.at[k] = { a: lin(S.at[k].a, S.at[k].t), t: S.at[k].t };
  out.mo = S.mo.map(a => lin(a, 3));
  // position : projection sur les plans tangents
  const P = S.at.position.a, M = S.at.normal.a, op = out.at.position.a, on = out.at.normal.a, w = new Float32Array(18), nn = new Float32Array(18);
  for (let f = 0; f < nt; f++) { const b = f * 9; for (let i = 0; i < 9; i++) { w[i] = P[b + i]; nn[i] = M[b + i]; }
    for (let e = 0; e < 3; e++) { const i = ED[e][0] * 3, j = ED[e][1] * 3, o = 9 + e * 3; const mx = (w[i] + w[j]) / 2, my = (w[i + 1] + w[j + 1]) / 2, mz = (w[i + 2] + w[j + 2]) / 2; const d1 = (mx - w[i]) * nn[i] + (my - w[i + 1]) * nn[i + 1] + (mz - w[i + 2]) * nn[i + 2], d2 = (mx - w[j]) * nn[j] + (my - w[j + 1]) * nn[j + 1] + (mz - w[j + 2]) * nn[j + 2]; const dn = nn[i] * nn[j] + nn[i + 1] * nn[j + 1] + nn[i + 2] * nn[j + 2], k = dn < 0.1 ? 0 : rond;
      for (let c = 0; c < 3; c++) w[o + c] = [mx, my, mz][c] - k * (d1 * nn[i + c] + d2 * nn[j + c]) / 2; let l = 0; for (let c = 0; c < 3; c++) { nn[o + c] = nn[i + c] + nn[j + c]; l += nn[o + c] ** 2; } l = Math.sqrt(l) || 1; for (let c = 0; c < 3; c++) nn[o + c] /= l; }
    for (let q = 0; q < 4; q++) for (let c = 0; c < 3; c++) for (let k = 0; k < 3; k++) { const o = (f * 12 + q * 3 + c) * 3 + k; op[o] = w[PAT[q][c] * 3 + k]; on[o] = nn[PAT[q][c] * 3 + k]; } }
  // os : les 4 plus fortes influences
  const T = new Map(); for (let f = 0; f < nt; f++) { const J = [], W = []; for (let c = 0; c < 3; c++) { J.push([0, 1, 2, 3].map(k => S.si[(f * 3 + c) * 4 + k])); W.push([0, 1, 2, 3].map(k => S.sw[(f * 3 + c) * 4 + k])); }
    for (const [i, j] of ED) { T.clear(); for (const c of [i, j]) for (let k = 0; k < 4; k++) if (W[c][k] > 0) T.set(J[c][k], (T.get(J[c][k]) || 0) + W[c][k] / 2); const L = [...T].sort((a, b) => b[1] - a[1]).slice(0, 4); let s = 0; for (const x of L) s += x[1]; while (L.length < 4) L.push([0, 0]); J.push(L.map(x => x[0])); W.push(L.map(x => x[1] / (s || 1))); }
    for (let q = 0; q < 4; q++) for (let c = 0; c < 3; c++) for (let k = 0; k < 4; k++) { const o = (f * 12 + q * 3 + c) * 4 + k; out.si[o] = J[PAT[q][c]][k]; out.sw[o] = W[PAT[q][c]][k]; } }
  return out;
}
export function lisser(h, partie, niveaux = 1, rond = 0.7) {
  for (const m of h.meshes) { if (!nom(m).includes(partie) || !m.visible) continue; const g = m.geometry, I = g.index.array, n = I.length; if (!n) continue;
    const de = (at, t) => { const o = new Float32Array(n * t); for (let i = 0; i < n; i++) for (let k = 0; k < t; k++) o[i * t + k] = at.getComponent(I[i], k); return o; };
    let S = { n, at: {}, mo: (g.morphAttributes.position || []).map(a => de(a, 3)), si: Uint16Array.from(de(g.attributes.skinIndex, 4)), sw: de(g.attributes.skinWeight, 4) };
    for (const [k, a] of Object.entries(g.attributes)) if (!/^skin/.test(k)) S.at[k] = { a: de(a, a.itemSize), t: a.itemSize };
    for (let i = 0; i < niveaux; i++) S = couper(S, rond);
    // fusion des sommets identiques (moins de calcul au rendu)
    const cle = new Map(), idx = new Uint32Array(S.n), gar = []; const p = S.at.position.a, q = S.at.normal.a, u = S.at.uv.a; for (let i = 0; i < S.n; i++) { const c = `${Math.round(p[i * 3] * 2e3)},${Math.round(p[i * 3 + 1] * 2e3)},${Math.round(p[i * 3 + 2] * 2e3)},${Math.round(u[i * 2] * 8e3)},${Math.round(u[i * 2 + 1] * 8e3)},${Math.round(q[i * 3] * 20)},${Math.round(q[i * 3 + 1] * 20)},${Math.round(q[i * 3 + 2] * 20)}`; let k = cle.get(c); if (k === undefined) { k = gar.length; cle.set(c, k); gar.push(i); } idx[i] = k; }
    const G = new THREE.BufferGeometry(), pr = (a, t, C = Float32Array) => { const o = new C(gar.length * t); gar.forEach((i, j) => { for (let k = 0; k < t; k++) o[j * t + k] = a[i * t + k]; }); return new THREE.BufferAttribute(o, t); };
    for (const k in S.at) G.setAttribute(k, pr(S.at[k].a, S.at[k].t)); G.setAttribute('skinIndex', pr(S.si, 4, Uint16Array)); G.setAttribute('skinWeight', pr(S.sw, 4));
    if (S.mo.length) { G.morphAttributes.position = S.mo.map(a => pr(a, 3)); G.morphTargetsRelative = g.morphTargetsRelative; }
    G.setIndex(new THREE.BufferAttribute(idx, 1)); m.geometry = G; if (m.isSkinnedMesh) { m.boundingBox = m.boundingSphere = null; } }
}

// ---------- la peau ----------
const COMMUN = `float ppPeau = 0., ppOeil = 0.; uniform float uMou, uRouge, uCorps, uPore; uniform vec2 uYeux;
float phu(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float pnu(vec2 x){ vec2 i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(mix(phu(i), phu(i + vec2(1., 0.)), f.x), mix(phu(i + vec2(0., 1.)), phu(i + vec2(1., 1.)), f.x), f.y); }
float pore(vec2 x){ vec2 i = floor(x), f = fract(x); float d = 1.; for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++) { vec2 g = vec2(float(a), float(b)), o = vec2(phu(i + g), phu(i + g + 17.3)); d = min(d, length(g + o - f)); } return smoothstep(.0, .42, d); }
`;
let DIR = THREE.ShaderChunk.lights_physical_pars_fragment.replace('vec3 irradiance = dotNL * directLight.color;', `vec3 irradiance = dotNL * directLight.color;
	float ndlB = dot( geometryNormal, directLight.direction ); vec3 wB = vec3( .30, .12, .07 ) * ppPeau; vec3 irrB = clamp( ( vec3( ndlB ) + wB ) / ( ( 1. + wB ) * ( 1. + wB * .35 ) ), 0., 1. ) * directLight.color;`)
  .replace('reflectedLight.directDiffuse += irradiance * diffuseBRDF', 'reflectedLight.directDiffuse += mix( irradiance, irrB, ppPeau ) * diffuseBRDF');
export function peau(h, o = {}) { // renvoie les réglages vivants : mou (mouillé 0..1), rouge (yeux et peau irrités 0..1)
  const U = { uMou: { value: 0 }, uRouge: { value: 0 }, uYeux: { value: new THREE.Vector2(o.ex ?? 0.072, o.ey ?? 0.712) }, uPore: { value: o.pore ?? 1 }, uIris: { value: new THREE.Color(...(o.iris || [0.1, 0.1, 0.1])) }, uIris2: { value: new THREE.Color(...(o.iris2 || [0.2, 0.12, 0.05])) }, uReflet: { value: new THREE.Color(1.0, 0.62, 0.30) }, uPup: { value: 0.37 } };
  for (const partie of o.tete ? ['head'] : ['head', 'body']) parPartie(h, partie, m => { if (m.userData.peau) return; m.userData.peau = 1; const tete = partie === 'head'; m.roughness = tete ? 0.74 : (o.tissu ?? 0.92); m.envMapIntensity = tete ? 0.85 : 0.55; if (m.normalScale) m.normalScale.setScalar(tete ? 0.85 : 1.15);
    const av = m.onBeforeCompile;
    m.onBeforeCompile = (q, r) => { if (av) av.call(m, q, r); Object.assign(q.uniforms, U, { uCorps: { value: tete ? 0 : 1 } });
      q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\n' + COMMUN).replace('#include <lights_physical_pars_fragment>', DIR)
        .replace('#include <color_fragment>', `#include <color_fragment>
          vec2 pU = vMapUv; float bouche = uCorps < .5 && pU.x < .165 && pU.y < .4 ? 1. : 0.; vec2 dO = pU - vec2(.2625, .0675); float rO = length(dO);
          if (uCorps < .5) { vec2 qL = (vec2(abs(pU.x - .5), pU.y) - vec2(uYeux.x - .002, .7155)) / vec2(.040, .0185); float kL = 1. - smoothstep(.72, 1.08, length(qL)); if (kL > 0.) { vec3 lid = texture2D(map, vec2(pU.x, .7355)).rgb * .5 + texture2D(map, vec2(pU.x, .690)).rgb * .5; lid *= vec3(.90, .80, .78) * (.80 + .20 * smoothstep(-.9, .4, -qL.y)); diffuseColor.rgb = mix(diffuseColor.rgb, lid, kL); } }
          ppOeil = uCorps < .5 && rO < .062 ? 1. : 0.; ppPeau = (1. - ppOeil) * (1. - bouche) * smoothstep(.018, .075, diffuseColor.r - diffuseColor.b);
          float pA = abs(pU.x - .5), pN = pnu(pU * 60.) * .6 + pnu(pU * 190.) * .4, fin = 1. - smoothstep(.12, .6, length(fwidth(pU)) * 640.);
          if (ppPeau > 0.) { float po = pore(pU * vec2(560., 560.)); diffuseColor.rgb *= 1. + ppPeau * ((pN - .5) * vec3(.05, .13, .13) - (1. - po) * .16 * fin * uPore);
            float ye = uCorps < .5 ? exp(-pow(length((vec2(pA, pU.y) - uYeux) / vec2(.050, .030)), 2.)) : 0., jo = uCorps < .5 ? exp(-pow(length((vec2(pA, pU.y) - vec2(.095, .655)) / vec2(.07, .06)), 2.)) : 0., nez = uCorps < .5 ? exp(-pow(length((pU - vec2(.5, .635)) / vec2(.03, .035)), 2.)) : 0.;
            float ro = clamp(ye * 1.15 + jo * .75 + nez * .7 + (uCorps < .5 ? smoothstep(.45, .8, pnu(pU * 22.)) * .55 : 0.), 0., 1.) * uRouge; diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(1.06, .50, .50), ro * .72 * ppPeau); }
          if (ppOeil > 0.) { diffuseColor.rgb *= mix(vec3(1.), vec3(.60, .55, .54), smoothstep(.017, .046, rO)); float vei = smoothstep(.62, .9, pnu(vec2(atan(dO.y, dO.x) * 9., rO * 60.)) * .7 + pnu(dO * 420.) * .3); float bl = smoothstep(.0205, .027, rO); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(1.05, .40, .36), bl * clamp(uRouge * (.55 + vei * .6) + vei * .16, 0., .95)); diffuseColor.rgb *= 1. - .5 * smoothstep(.0035, .0, abs(rO - .0195)); }`)
        .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
          if (ppPeau > 0.) { float zoneT = uCorps < .5 ? exp(-pow(pA / .05, 2.)) * smoothstep(.55, .68, pU.y) : 0., lev = uCorps < .5 ? exp(-pow(length((vec2(pA, pU.y) - vec2(0., .592)) / vec2(.045, .013)), 4.)) : 0.; float rp = .54 - .10 * zoneT - .17 * lev + (pN - .5) * .16; rp = mix(rp, .17 + .10 * pN, uMou * (.55 + .45 * smoothstep(.35, .6, pnu(pU * vec2(46., 18.))))); roughnessFactor = mix(roughnessFactor, rp, ppPeau); }
          if (ppOeil > 0.) roughnessFactor = .06; if (bouche > .5) roughnessFactor = .62;`)
        .replace('#include <clearcoat_normal_fragment_begin>', `if (ppPeau > .02) { float hp = (pore(pU * 560.) * .55 + pnu(pU * 1100.) * .25 + pnu(pU * 260.) * .5) * .00016 * fin * uPore; hp += uMou * .00030 * smoothstep(.55, .8, pnu(pU * vec2(90., 60.))) * fin; vec3 sx = dFdx(-vViewPosition), sy = dFdy(-vViewPosition), R1 = cross(sy, normal), R2 = cross(normal, sx); float de = dot(sx, R1); vec3 gr = sign(de) * (dFdx(hp) * R1 + dFdy(hp) * R2); normal = normalize(abs(de) * normal - gr * ppPeau); }
          if (ppOeil > 0.) normal = normalize(vNormal * (gl_FrontFacing ? 1. : -1.));\n#include <clearcoat_normal_fragment_begin>`); };
    // œil refait (option iris) : fibres, cerne sombre, pupille, blanc nuancé et veiné, ombre de la paupière, cornée bombée et reflet vivant dans le regard
    if (o.iris && tete) { const av2 = m.onBeforeCompile; m.onBeforeCompile = (q, r) => { av2.call(m, q, r); q.fragmentShader = q.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uIris, uIris2, uReflet; uniform float uPup;')
      .replace('#include <roughnessmap_fragment>', `if (ppOeil > 0.) { float oR = rO / .0205, oA = atan(dO.y, dO.x); vec2 oD = dO / max(rO, 1e-5); float px = fwidth(oR);
          float f1 = pnu(oD * 11. + oR * .7 + 40.), f2 = pnu(oD * 27. + oR * 1.6 + 90.), f3 = pnu(oD * 5. + vec2(oR * 5., 12.)); float fib = .32 + .75 * f1 + .55 * f2 * (1. - .4 * oR);
          vec3 iC = mix(uIris2, uIris, smoothstep(uPup + .02, uPup + .30 + .16 * (f3 - .5), oR)) * fib; iC *= mix(1., 1.35, smoothstep(.45, .75, oR) * (1. - smoothstep(.75, .92, oR))); iC *= 1. - .82 * smoothstep(.76, 1.0, oR); iC *= 1. - .35 * smoothstep(uPup + .10, uPup, oR);
          iC *= .72 + .62 * smoothstep(-.8, .9, dO.y / .0205);
          vec3 oI = mix(vec3(.0035), iC, smoothstep(uPup - .03 - px, uPup + .03 + px, oR));
          float ve = smoothstep(.60, .92, pnu(vec2(oA * 7., oR * 2.6)) * .65 + pnu(dO * 520.) * .35) * smoothstep(1.15, 2.2, oR);
          vec3 oB = mix(vec3(.58, .53, .49), vec3(.42, .27, .23), smoothstep(1.4, 2.9, abs(dO.x) / .0205)); oB *= .93 + .12 * pnu(dO * 260.); oB = mix(oB, vec3(.42, .10, .07), ve * (.22 + .55 * uRouge)); oB = mix(oB, oB * vec3(1., .72, .68), .55 * uRouge);
          diffuseColor.rgb = mix(oI, oB, smoothstep(.93 - px, 1.09 + px, oR)); diffuseColor.rgb *= 1. - .62 * smoothstep(-.15, -1.15, dO.y / .0205) - .22 * smoothstep(.75, 1.4, dO.y / .0205); }
        #include <roughnessmap_fragment>`)
      .replace('#include <clearcoat_normal_fragment_begin>', `#include <clearcoat_normal_fragment_begin>
          vec3 refO = vec3(0.); if (ppOeil > 0.) { float oR = rO / .0205; vec3 vN = normalize(vNormal * (gl_FrontFacing ? 1. : -1.)), dX = dFdx(-vViewPosition), dY = dFdy(-vViewPosition); vec2 uX = dFdx(dO), uY = dFdy(dO); float dt = uX.x * uY.y - uX.y * uY.x; vec3 gT = vec3(0.); if (abs(dt) > 1e-14) { vec3 Tu = (dX * uY.y - dY * uX.y) / dt, Tv = (dY * uX.x - dX * uY.x) / dt; gT = normalize(Tu) * dO.x + normalize(Tv) * dO.y; }
          vec3 cN = normalize(vN + gT * 17. * (1. - smoothstep(.85, 1.25, oR)) + (vec3(pnu(dO * 900.), pnu(dO * 900. + 9.), 0.) - .5) * .02); normal = cN; vec3 rf = reflect(-normalize(vViewPosition), cN); vec3 L1 = normalize(vec3(-.40, .36, .84)), L2 = normalize(vec3(.62, .10, .78)); vec2 b1 = vec2(rf.x - L1.x, rf.y - L1.y); float w1 = (1. - smoothstep(.10, .15, abs(b1.x))) * (1. - smoothstep(.13, .19, abs(b1.y))), w2 = 1. - smoothstep(.03, .10, length(vec2(rf.x - L2.x, rf.y - L2.y))); refO = uReflet * (w1 * .85 + w2 * .30) * (1. - .75 * smoothstep(1.0, 1.4, oR)); refO += uReflet * .035 * pow(1. - clamp(dot(cN, normalize(vViewPosition)), 0., 1.), 2.); }`)
      .replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += refO;'); }; }
    m.customProgramCacheKey = () => 'peau' + partie + (av ? 'b' : '') + (o.iris && tete ? 'oeil' : ''); m.needsUpdate = true; });
  return U;
}
