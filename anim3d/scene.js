// Scène 3D « couple sur le canapé » (style simple : sphères, cylindres, couleurs plates)
// API : window.setup(opts) puis window.draw(state) -> rend une image.
const W = 1080, H = 1920;
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H); renderer.setPixelRatio(1);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);
const C = (h) => new THREE.Color(h);
const mat = (h) => new THREE.MeshStandardMaterial({ color: C(h), roughness: 0.95, metalness: 0 });
const BLACK = mat('#1c1c1c');

const hemi = new THREE.HemisphereLight(0xfff4ea, 0x8a7a80, 1.55); scene.add(hemi);
const sun = new THREE.DirectionalLight(0xffffff, 1.35);
sun.position.set(2.5, 6, 6); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048); sun.shadow.radius = 6;
Object.assign(sun.shadow.camera, { left: -6, right: 6, top: 6, bottom: -3, near: 1, far: 30 });
sun.shadow.bias = -0.0008;
scene.add(sun);

function box(w, h, d, m, x = 0, y = 0, z = 0, r = 0) {
  const g = r > 0 ? roundedBox(w, h, d, r) : new THREE.BoxGeometry(w, h, d);
  const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; return o;
}
function roundedBox(w, h, d, r) {
  const s = new THREE.Shape(); const x = -w / 2, y = -h / 2;
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r);
  s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r);
  s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  const g = new THREE.ExtrudeGeometry(s, { depth: d - 2 * r, bevelEnabled: true, bevelThickness: r, bevelSize: r * 0.6, bevelSegments: 5, curveSegments: 8 });
  g.translate(0, 0, -(d - 2 * r) / 2); return g;
}
function cyl(rt, rb, h, m, seg = 32) { const o = new THREE.Mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m); o.castShadow = o.receiveShadow = true; return o; }
function sph(r, m, seg = 48) { const o = new THREE.Mesh(new THREE.SphereGeometry(r, seg, seg / 2 | 0), m); o.castShadow = o.receiveShadow = true; return o; }

// ---------- décor ----------
const room = new THREE.Group(); scene.add(room);
const wall = box(14, 8, 0.1, mat('#d99878'), 0, 3, -1.6); room.add(wall);
const floor = box(14, 0.1, 10, mat('#7c6a77'), 0, -0.05, 2); room.add(floor);
function frame(w, h, inner, x, y) {
  const g = new THREE.Group();
  g.add(box(w, h, 0.06, mat('#efe6d6'), 0, 0, 0));
  g.add(box(w * 0.8, h * 0.84, 0.07, mat(inner), 0, 0, 0.01));
  g.position.set(x, y, -1.52); return g;
}
room.add(frame(1.25, 1.55, '#3f7f88', -0.95, 3.25));
room.add(frame(0.85, 0.85, '#e8c341', 0.6, 2.75));
// canapé : dossier crème, coussins jaunes
const couch = new THREE.Group(); room.add(couch);
couch.add(box(3.6, 1.15, 0.35, mat('#ece4d3'), 0, 0.9, -1.15, 0.12));
couch.add(box(3.6, 0.45, 1.1, mat('#ece4d3'), 0, 0.22, -0.6, 0.08));
couch.add(box(3.3, 0.32, 0.95, mat('#e8c446'), 0, 0.58, -0.52, 0.12));
couch.add(box(0.35, 0.8, 1.1, mat('#ece4d3'), -1.95, 0.45, -0.6, 0.12));
couch.add(box(0.35, 0.8, 1.1, mat('#ece4d3'), 1.95, 0.45, -0.6, 0.12));
// table basse + tasse
const table = new THREE.Group(); room.add(table);
table.add(box(2.4, 0.1, 0.8, mat('#6e4a3b'), 0, 0.5, 0.75, 0.03));
for (const [x, z] of [[-1.05, 0.45], [1.05, 0.45], [-1.05, 1.05], [1.05, 1.05]]) table.add(box(0.1, 0.5, 0.1, mat('#5b3c30'), x, 0.25, z));
const mug = cyl(0.11, 0.11, 0.22, mat('#f3f1ec')); mug.position.set(-0.6, 0.66, 0.75); table.add(mug);
// couverture (pliée)
const blanket = box(0.9, 0.12, 0.7, mat('#f2c94c'), 0, 0.8, -0.45, 0.05); room.add(blanket);

// ---------- personnages ----------
function makeChar(o) {
  const g = new THREE.Group();
  const skin = mat(o.skin), top = mat(o.top);
  const body = new THREE.Group(); g.add(body);
  const torso = cyl(0.36, 0.38, 0.75, top); torso.position.y = 0.95; body.add(torso);
  const collar = cyl(0.2, 0.24, 0.12, top); collar.position.y = 1.36; body.add(collar);
  if (o.strings) for (const x of [-0.06, 0.06]) { const s = box(0.025, 0.2, 0.02, mat('#f4efe6'), x, 1.15, 0.37); body.add(s); }
  const legs = new THREE.Group(); body.add(legs);
  for (const x of [-0.15, 0.15]) {
    const th = cyl(0.13, 0.13, 0.55, mat(o.pants)); th.rotation.x = Math.PI / 2; th.position.set(x, 0.66, 0.25); legs.add(th);
    const sh = cyl(0.12, 0.12, 0.5, mat(o.pants)); sh.position.set(x, 0.4, 0.52); legs.add(sh);
    legs.add(box(0.22, 0.12, 0.3, mat(o.shoes || '#f2f2f2'), x, 0.12, 0.58, 0.04));
  }
  // bras (pivot à l'épaule)
  const arms = [];
  for (const s of [-1, 1]) {
    const piv = new THREE.Group(); piv.position.set(s * 0.43, 1.25, 0); body.add(piv);
    const a = cyl(0.1, 0.1, 0.62, top); a.position.y = -0.3; piv.add(a);
    const hnd = sph(0.1, skin); hnd.position.y = -0.64; piv.add(hnd);
    piv.rotation.z = s * 0.12; arms.push(piv);
    if (s === 1 || o.phoneLeft) {
      const ph = new THREE.Group(); ph.position.set(0, -0.7, 0.06); ph.rotation.x = Math.PI / 2; ph.visible = false;
      ph.add(box(0.2, 0.36, 0.03, mat('#17171c'), 0, 0, 0, 0.012));
      const scr = box(0.18, 0.32, 0.005, new THREE.MeshBasicMaterial({ color: 0x8fb4ff }), 0, 0, 0.018); ph.add(scr);
      piv.add(ph); piv.userData.phone = ph;
    }
  }
  // tête (pivot au cou)
  const neck = new THREE.Group(); neck.position.y = 1.4; body.add(neck);
  const head = new THREE.Group(); head.position.y = 0.42; neck.add(head);
  head.add(sph(0.44, skin));
  const hairM = mat(o.hair);
  // casque de cheveux : demi-sphère arrière + dessus
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.47, 48, 24, 0, Math.PI * 2, 0, Math.PI * 0.52), hairM);
  cap.rotation.x = -0.55; cap.castShadow = true; head.add(cap);
  if (o.long) { const back = new THREE.Mesh(new THREE.SphereGeometry(0.47, 40, 20), hairM); back.scale.set(1.0, 1.25, 0.6); back.position.set(0, -0.2, -0.2); head.add(back); }
  if (o.bun) { const b = sph(0.17, hairM); b.position.set(0, 0.47, -0.12); head.add(b); }
  if (o.cut === 'fade') {
    // coupe homme : côtés très courts (dégradé) + volume coiffé sur le dessus, un peu relevé devant
    cap.visible = false;
    const side = new THREE.Mesh(new THREE.SphereGeometry(0.452, 48, 24, 0, Math.PI * 2, 0, Math.PI * 0.5), mat(o.hairSide || o.hair));
    side.rotation.x = -0.62; side.castShadow = true; head.add(side);
    const top = sph(0.36, hairM); top.scale.set(1.02, 0.42, 1.0); top.position.set(0, 0.33, 0.02); top.rotation.x = -0.25; head.add(top);
    const quiff = sph(0.2, hairM); quiff.scale.set(1.5, 0.75, 0.9); quiff.position.set(0.02, 0.39, 0.22); quiff.rotation.z = -0.15; head.add(quiff);
  }
  if (o.beard) {
    const bd = new THREE.Mesh(new THREE.SphereGeometry(0.449, 48, 24, Math.PI * 0.12, Math.PI * 0.76, Math.PI * 0.63, Math.PI * 0.27), mat(o.beard));
    head.add(bd);
  }
  if (o.stripe) { const st = cyl(0.372, 0.375, 0.07, mat(o.stripe)); st.position.y = 1.06; body.add(st); }
  if (o.fringe) { const f = new THREE.Mesh(new THREE.SphereGeometry(0.465, 48, 24, 0, Math.PI * 2, 0, Math.PI * 0.3), hairM); f.rotation.x = 0.25; head.add(f); }
  // visage
  const face = new THREE.Group(); head.add(face);
  const eyes = [], brows = [], lids = [];
  for (const s of [-1, 1]) {
    const e = sph(0.055, BLACK, 24); e.scale.set(1, 1.25, 0.5); e.position.set(s * 0.15, 0.03, 0.42); face.add(e); eyes.push(e);
    const l = box(0.12, 0.022, 0.02, BLACK, s * 0.15, 0.02, 0.435); l.visible = false; face.add(l); lids.push(l);
    const b = box(0.15, 0.035, 0.03, BLACK, s * 0.15, 0.17, 0.41); face.add(b); brows.push(b);
  }
  const mouth = new THREE.Group(); mouth.position.set(0, -0.16, o.beard ? 0.452 : 0.425); face.add(mouth);
  const mL = box(0.09, 0.022, 0.02, BLACK, -0.04, 0, 0), mR = box(0.09, 0.022, 0.02, BLACK, 0.04, 0, 0); mouth.add(mL, mR);
  const mO = new THREE.Mesh(new THREE.TorusGeometry(0.035, 0.014, 8, 24), BLACK); mO.visible = false; mouth.add(mO);
  const faceless = !!o.faceless; face.visible = !faceless;
  g.userData = { body, legs, arms, neck, head, eyes, brows, lids, mL, mR, mO, face };
  return g;
}
// expressions : brow (angle +colère / -triste), browY, mouth: line|smile|frown|o|smirk, eyes: open|closed|half
function setFace(ch, e) {
  const u = ch.userData; e = Object.assign({ brow: 0, browY: 0, mouth: 'line', eyes: 'open' }, e);
  u.brows.forEach((b, i) => { const s = i ? 1 : -1; b.rotation.z = s * e.brow; b.position.y = 0.17 + e.browY - (e.brow > 0 ? 0.015 : 0); });
  const closed = e.eyes === 'closed';
  u.eyes.forEach(x => { x.visible = !closed; x.scale.y = e.eyes === 'half' ? 0.6 : 1.25; });
  u.lids.forEach(x => x.visible = closed);
  const talking = (e.open || 0) > 0.12;
  u.mO.visible = e.mouth === 'o' || talking; u.mL.visible = u.mR.visible = !u.mO.visible;
  u.mO.scale.set(talking ? 1.25 : 1, talking ? 0.5 + 1.6 * e.open : 1, 1);
  const a = { line: 0, smile: -0.35, frown: 0.35, smirk: -0.2 }[e.mouth] || 0;
  u.mL.rotation.z = a; u.mR.rotation.z = -a;
  u.mL.position.y = u.mR.position.y = 0;
  if (e.mouth === 'smirk') { u.mL.rotation.z = 0; u.mR.rotation.z = 0.3; }
}
const her = makeChar({ skin: '#f0c7ae', hair: '#5a3b2b', top: '#d8407e', pants: '#3a3550', long: true, bun: true });
const HIM_STYLES = {
  v1: { skin: '#e3ad86', hair: '#5f4030', top: '#6fae7f', pants: '#4b4b55', strings: true, fringe: true },
  v2: { skin: '#e3ad86', hair: '#2b211c', hairSide: '#3a2d26', top: '#2f3d63', stripe: '#e9e4da', pants: '#9aa0a8', cut: 'fade' },
};
const him = makeChar(HIM_STYLES[window.HIM_STYLE || 'v1']);
const friend = makeChar({ skin: '#d9a27e', hair: '#2a1d17', top: '#4cc3d9', pants: '#2f3550', long: true });
scene.add(friend);
const other = makeChar({ skin: '#f3cfb7', hair: '#ecd27a', top: '#6fa6df', pants: '#33406a', long: true, bun: true, faceless: true });
scene.add(her, him, other);

const lerp = (a, b, t) => a + (b - a) * t;
function place(ch, p) {
  p = Object.assign({ x: 0, y: 0, z: 0, ry: 0, tilt: 0, nod: 0, turn: 0, lean: 0, armL: 0.12, armR: 0.12, armLx: 0, armRx: 0, sit: true, show: true }, p);
  ch.visible = p.show; ch.position.set(p.x, p.y, p.z); ch.rotation.y = p.ry;
  const u = ch.userData;
  u.body.rotation.z = p.lean;
  u.neck.rotation.set(p.nod, p.turn, p.tilt);
  u.arms[0].rotation.z = -p.armL; u.arms[1].rotation.z = p.armR;
  u.arms[0].rotation.x = p.armLx; u.arms[1].rotation.x = p.armRx;
  if (u.arms[1].userData.phone) u.arms[1].userData.phone.visible = !!p.phone;
  // assis : jambes pliées ; debout : jambes droites
  u.legs.visible = !p.sit;
  u.legs.children.forEach((m, i) => {
    const k = i % 3; const x = (i < 3 ? -0.15 : 0.15);
    if (p.sit) {
      if (k === 0) { m.rotation.x = Math.PI / 2; m.position.set(x, 0.66, 0.25); }
      if (k === 1) { m.position.set(x, 0.4, 0.52); }
      if (k === 2) { m.position.set(x, 0.12, 0.58); }
    } else {
      if (k === 0) { m.rotation.x = 0; m.position.set(x, 0.4, 0); }
      if (k === 1) { m.position.set(x, 0.0, 0); }
      if (k === 2) { m.position.set(x, -0.3, 0.05); }
    }
  });
}

// ---------- V3 : beau gosse, potes avec sodas, foule de clones, sol neutre, socle ----------
const solVide = box(60, 0.1, 60, mat('#e9efe9'), 0, -0.05, 0); solVide.visible = false; scene.add(solVide);
const socle = cyl(0.8, 0.85, 0.12, mat('#f6f6f3'), 64); socle.position.y = 0.06; socle.visible = false; scene.add(socle);
function tenir(ch, col) {
  const c = cyl(0.09, 0.07, 0.26, mat(col)); c.position.set(0, -0.72, 0.12); ch.userData.arms[1].add(c);
  const l = cyl(0.093, 0.093, 0.07, mat('#ffffff')); l.position.set(0, -0.7, 0.12); ch.userData.arms[1].add(l);
}
const beau = makeChar({ skin: '#d7a07a', hair: '#1e1714', hairSide: '#2a201b', top: '#f4f4f4', pants: '#3b4252', cut: 'fade' });
beau.userData.head.add(box(0.52, 0.2, 0.34, mat('#d7a07a'), 0, -0.29, 0.1, 0.07));   // mâchoire carrée
scene.add(beau);
const potes = [
  makeChar({ skin: '#f1c7a8', hair: '#c46a2b', top: '#e8dcc4', pants: '#556070', fringe: true }),
  makeChar({ skin: '#a8714f', hair: '#1b1410', top: '#5b8fd6', pants: '#3a3f4a', fringe: true }),
  makeChar({ skin: '#f3d0b4', hair: '#8a6a4a', top: '#9aa3ad', pants: '#4a4a52', fringe: true }),
];
potes.forEach(p => { tenir(p, '#d94141'); scene.add(p); });
let foule = null;
function creerFoule() {
  foule = new THREE.Group(); scene.add(foule);
  const modele = makeChar(HIM_STYLES[window.HIM_STYLE || 'v1']); place(modele, { sit: false }); setFace(modele, { mouth: 'smile' });
  modele.traverse(o => { if (o.isMesh) o.castShadow = false; });
  for (let r = 0; r < 12; r++) for (let c = -7; c <= 7; c++) {
    const x = c * 1.1 + (r % 2) * 0.55, z = 5 - r * 1.0;
    if (Math.hypot(x, z) < 1.35) continue;                 // place au centre pour elle
    const k = modele.clone(true); k.position.set(x + Math.sin(r * 7 + c) * 0.08, 0.35, z); k.rotation.y = Math.atan2(-x, -z) * 0.75;
    k.userData = { ph: r * 1.7 + c * 0.9 }; foule.add(k);
  }
}
window.foulePositions = function () {       // positions écran des bulles « Abendessen? » au-dessus des têtes
  if (!foule || !foule.visible) return [];
  const v = new THREE.Vector3(), out = [];
  foule.children.forEach((k, i) => {
    v.set(k.position.x, k.position.y + 2.72, k.position.z); const d = v.distanceTo(camera.position); v.project(camera);
    if (v.z < 1 && v.x > -1.1 && v.x < 1.1 && v.y > -1.1 && v.y < 1.1) out.push({ x: (v.x + 1) / 2 * W, y: (1 - v.y) / 2 * H, d, i });
  });
  return out.sort((a, b) => b.d - a.d);
};


// ---------- V4 : porte d'entrée, lumière du porche (fenêtre), interrupteur, clés, horloge 3:00, bol de céréales, châle ----------
const decorV4 = new THREE.Group(); decorV4.visible = false; room.add(decorV4);
const DX = 2.85;                                                      // centre de la porte
decorV4.add(box(1.2, 2.95, 0.08, mat('#f1e8d8'), DX, 1.47, -1.53));   // chambranle
const nuitDehors = box(0.98, 2.75, 0.02, new THREE.MeshBasicMaterial({ color: 0x0f1630 }), DX, 1.38, -1.48); decorV4.add(nuitDehors);
const charniere = new THREE.Group(); charniere.position.set(DX - 0.49, 0, -1.45); decorV4.add(charniere);
const porte = box(0.98, 2.75, 0.07, mat('#7b4b34'), 0.49, 1.38, 0); charniere.add(porte);
const poignee = sph(0.05, mat('#d9b44a')); poignee.position.set(0.86, 1.05, 0.07); charniere.add(poignee);
for (const y of [0.65, 1.95]) charniere.add(box(0.7, 0.85, 0.02, mat('#6c4130'), 0.49, y, 0.045));
// fenêtre étroite à droite de la porte = lumière du porche (orange allumée, bleu nuit éteinte)
decorV4.add(box(0.62, 1.55, 0.08, mat('#f1e8d8'), DX + 1.3, 1.45, -1.53));
const vitreMat = new THREE.MeshBasicMaterial({ color: 0xf7b24a });
const vitre = box(0.48, 1.4, 0.02, vitreMat, DX + 1.3, 1.45, -1.48); decorV4.add(vitre);
const lueur = new THREE.PointLight(0xffa640, 0, 4.5, 1.6); lueur.position.set(DX + 1.3, 1.6, -0.9); decorV4.add(lueur);
// interrupteur
decorV4.add(box(0.14, 0.22, 0.03, mat('#f7f4ee'), DX + 0.72, 1.3, -1.53));
const bouton = box(0.05, 0.09, 0.04, mat('#d9d3c8'), DX + 0.72, 1.3, -1.5); decorV4.add(bouton);
// crochet + clés
decorV4.add(box(0.36, 0.06, 0.05, mat('#6e4a3b'), DX - 0.85, 1.72, -1.52));
const cles = new THREE.Group(); scene.add(cles); cles.visible = false; cles.scale.setScalar(1.7);
{ const or = mat('#e2c04f'); const an = new THREE.Mesh(new THREE.TorusGeometry(0.045, 0.012, 8, 20), or); cles.add(an);
  const k1 = box(0.035, 0.16, 0.015, or, -0.02, -0.11, 0, 0.005); k1.rotation.z = 0.25; cles.add(k1);
  const k2 = box(0.035, 0.14, 0.015, mat('#c9ccd2'), 0.03, -0.1, 0, 0.005); k2.rotation.z = -0.3; cles.add(k2); }
// horloge (3:00)
const horloge = new THREE.Group(); horloge.position.set(-2.55, 2.95, -1.5); decorV4.add(horloge);
{ const f = cyl(0.36, 0.36, 0.06, mat('#fbfaf6'), 48); f.rotation.x = Math.PI / 2; horloge.add(f);
  const r = new THREE.Mesh(new THREE.TorusGeometry(0.36, 0.035, 10, 48), mat('#2b2b2b')); horloge.add(r);
  for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; const m = box(0.025, i % 3 ? 0.04 : 0.08, 0.01, BLACK, Math.sin(a) * 0.29, Math.cos(a) * 0.29, 0.035); m.rotation.z = -a; horloge.add(m); }
  horloge.add(box(0.025, 0.26, 0.012, BLACK, 0, 0.12, 0.045));                 // minutes -> 12
  const hh = box(0.2, 0.035, 0.012, BLACK, 0.09, 0, 0.05); horloge.add(hh);      // heures -> 3
  { const ax = cyl(0.03, 0.03, 0.02, BLACK); ax.rotation.x = Math.PI / 2; ax.position.z = 0.05; horloge.add(ax); } }
// bol de céréales
const bol = new THREE.Group(); scene.add(bol); bol.visible = false;
{ const b = new THREE.Mesh(new THREE.SphereGeometry(0.19, 32, 16, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), mat('#5d8fd8')); b.material.side = THREE.DoubleSide; b.castShadow = true; bol.add(b);
  const lait = cyl(0.175, 0.175, 0.01, mat('#f6f1e6')); lait.position.y = -0.03; bol.add(lait);
  for (let i = 0; i < 9; i++) { const c = sph(0.035, mat('#e8a93c'), 12); c.position.set(Math.cos(i * 2.4) * 0.11 * (i % 3 ? 1 : 0.4), -0.01, Math.sin(i * 2.4) * 0.11 * (i % 3 ? 1 : 0.4)); bol.add(c); }
  const cu = box(0.03, 0.3, 0.015, mat('#cfd3d8'), 0.08, 0.08, 0, 0.007); cu.rotation.z = -0.5; bol.add(cu); }
// châle (la couverture jaune autour d'elle)
const chale = new THREE.Group(); her.userData.body.add(chale); chale.visible = false;
{ const m = mat('#f2c94c'); const c = cyl(0.44, 0.52, 0.62, m); c.position.y = 0.93; chale.add(c);
  const col = new THREE.Mesh(new THREE.TorusGeometry(0.33, 0.07, 12, 32), m); col.rotation.x = Math.PI / 2; col.position.y = 1.25; chale.add(col);
  const pan = box(0.9, 0.12, 0.75, m, 0, 0.72, 0.28, 0.05); chale.add(pan); }
function drawV4(s) {
  const on = !!s.v4 && !s.vide && !s.dream; decorV4.visible = on;
  if (!on) { cles.visible = false; bol.visible = false; chale.visible = false; lueur.intensity = 0; return; }
  const l = s.licht ?? 1; vitreMat.color.set(C('#1d2846').lerp(C('#f7b24a'), l)); lueur.intensity = 2.2 * l;
  bouton.rotation.x = l > 0.5 ? -0.3 : 0.3;
  charniere.rotation.y = (s.porte || 0) * 1.5;
  const k = Object.assign({ x: DX - 0.85, y: 1.6, z: -1.46, show: true }, s.cles || {}); cles.visible = k.show; cles.position.set(k.x, k.y, k.z);
  const b = Object.assign({ x: 0.5, y: 0.95, z: -0.05, show: true }, s.bol || {}); bol.visible = b.show; bol.position.set(b.x, b.y, b.z);
  chale.visible = !!(s.her && s.her.chale);
}

// ---------- V5 : camping de nuit (herbe, feu de camp, 2 tentes, ordinateur, sapins, étoiles, pluie, sac de couchage) ----------
const camp = new THREE.Group(); camp.visible = false; scene.add(camp);
camp.add(box(60, 0.1, 60, mat('#2f4a32'), 0, -0.05, 0));
// rondin où ils sont assis
{ const r = cyl(0.27, 0.27, 2.6, mat('#6b4a33')); r.rotation.z = Math.PI / 2; r.position.set(0, 0.33, -0.5); camp.add(r);
  for (const x of [-1.3, 1.3]) { const b = cyl(0.27, 0.27, 0.02, mat('#c9a27a')); b.rotation.z = Math.PI / 2; b.position.set(x, 0.33, -0.5); camp.add(b); } }
// feu de camp
const feu = new THREE.Group(); feu.position.set(1.9, 0, 0.9); camp.add(feu);
for (let i = 0; i < 6; i++) { const p = sph(0.13, mat('#8d8d8d'), 16); const a = i / 6 * Math.PI * 2; p.position.set(Math.cos(a) * 0.48, 0.06, Math.sin(a) * 0.48); feu.add(p); }
for (const a of [0.4, -0.4, 1.57]) { const b = cyl(0.07, 0.07, 0.8, mat('#5a3a26')); b.rotation.z = Math.PI / 2; b.rotation.y = a; b.position.y = 0.1; feu.add(b); }
const flammes = [];
for (const [c, r, h, y] of [['#ff6a1a', 0.3, 0.8, 0.45], ['#ffb12a', 0.2, 0.6, 0.38], ['#fff07a', 0.11, 0.38, 0.3]]) {
  const f = new THREE.Mesh(new THREE.ConeGeometry(r, h, 16), new THREE.MeshBasicMaterial({ color: C(c), transparent: true, opacity: 0.92 })); f.position.y = y; feu.add(f); flammes.push(f); }
const lumFeu = new THREE.PointLight(0xff8a3a, 3.2, 9, 1.4); lumFeu.position.set(1.9, 0.9, 0.9); camp.add(lumFeu);
// ordinateur posé sur une caisse devant eux (écran tourné vers eux)
{ const c = box(0.9, 0.5, 0.6, mat('#8a6a48'), 0, 0.25, 0.75); camp.add(c);
  camp.add(box(0.6, 0.03, 0.42, mat('#c9ccd2'), 0, 0.52, 0.75));
  const e = box(0.6, 0.4, 0.03, mat('#c9ccd2'), 0, 0.73, 0.56); e.rotation.x = -0.25; camp.add(e);
  const ecr = box(0.54, 0.34, 0.01, new THREE.MeshBasicMaterial({ color: 0x9ec3ff }), 0, 0.73, 0.54); ecr.rotation.x = -0.25; camp.add(ecr); }
const lumEcran = new THREE.PointLight(0x9ec3ff, 1.2, 2.5, 1.5); lumEcran.position.set(0, 0.9, 0.35); camp.add(lumEcran);
// tentes : prisme triangulaire + porte sombre
function tente(col, x, z, ry) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.rotation.y = ry; camp.add(g);
  const t = new THREE.Mesh(new THREE.CylinderGeometry(1.35, 1.35, 2.4, 3, 1), mat(col));
  t.rotation.set(0, 0, 0); t.geometry.rotateX(Math.PI / 2); t.geometry.rotateZ(Math.PI); t.position.y = 0.675; t.castShadow = t.receiveShadow = true; g.add(t);
  const porte = new THREE.Mesh(new THREE.CircleGeometry(0.62, 3), mat('#1a1410')); porte.rotation.z = Math.PI / 2; porte.position.set(0, 0.58, 1.21); g.add(porte);
  g.userData.porte = porte; return g;
}
const tenteElle = tente('#e8743b', -2.7, -2.6, 0.35), tenteLui = tente('#3f7fd1', 3.0, -2.7, -0.35);
// sapins + étoiles
for (const [x, z, k] of [[-5, -6, 1.2], [-2, -8, 1.5], [1.5, -7.5, 1.3], [5, -6.5, 1.4], [7, -4, 1.1], [-7, -3.5, 1.2], [8.5, -8, 1.6], [-8.5, -8.5, 1.5]]) {
  const tr = cyl(0.15 * k, 0.18 * k, 0.8 * k, mat('#4a3324')); tr.position.set(x, 0.4 * k, z); camp.add(tr);
  for (let i = 0; i < 3; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry((1.1 - i * 0.25) * k, 1.4 * k, 20), mat('#1f3d2a')); c.position.set(x, (1.2 + i * 0.7) * k, z); c.castShadow = true; camp.add(c); } }
{ const n = 260, pos = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const a = Math.random() * Math.PI * 2, e = 0.12 + Math.random() * 1.2; pos.set([Math.cos(a) * 40 * Math.cos(e), 40 * Math.sin(e), Math.sin(a) * 40 * Math.cos(e) - 10], i * 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  camp.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: 0.12 }))); }
// pluie
const pluie = new THREE.Group(); pluie.visible = false; scene.add(pluie);
{ const n = 900, pos = new Float32Array(n * 6); for (let i = 0; i < n; i++) { const x = (Math.random() - 0.5) * 14, y = Math.random() * 8, z = (Math.random() - 0.5) * 12 - 1; pos.set([x, y, z, x - 0.02, y - 0.35, z], i * 6); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const l = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0xb8d4ff, transparent: true, opacity: 0.55 })); pluie.add(l); }
// sac de couchage roulé
const sac = new THREE.Group(); sac.visible = false; scene.add(sac);
{ const c = cyl(0.22, 0.22, 0.75, mat('#5d9b4f')); c.rotation.z = Math.PI / 2; sac.add(c);
  for (const x of [-0.2, 0.2]) { const b = cyl(0.225, 0.225, 0.05, mat('#2b2b2b')); b.rotation.z = Math.PI / 2; b.position.x = x; sac.add(b); } }
function drawV5(s) {
  const on = !!s.camp && !s.dream && !s.vide; camp.visible = on;
  if (s.camp) { hemi.intensity = s.dream ? 1.55 : 0.75; hemi.color.set(s.dream ? 0xfff4ea : 0x9fb3ff); sun.intensity = s.dream ? 1.35 : 0.35; }
  else { hemi.intensity = 1.55; hemi.color.set(0xfff4ea); sun.intensity = 1.35; }
  if (!on) { pluie.visible = false; sac.visible = false; return; }
  scene.background = C(s.regen ? '#121a2c' : '#0f1a33');
  const t = s.t || 0;
  flammes.forEach((f, i) => { const k = 1 + 0.18 * Math.sin(t * (9 + i * 3)) + 0.08 * Math.sin(t * 23 + i); f.scale.set(1 + 0.08 * Math.sin(t * 11 + i), k, 1); f.rotation.y = t * (1 + i); });
  lumFeu.intensity = (s.regen ? 1.6 : 3.2) * (1 + 0.15 * Math.sin(t * 13) + 0.1 * Math.sin(t * 29));
  flammes.forEach(f => f.visible = !s.feuEteint);
  pluie.visible = !!s.regen; if (s.regen) pluie.position.y = -((t * 9) % 4);
  tenteLui.userData.porte.material.color.set(s.tenteLumiere ? '#ffcf7a' : '#1a1410');
  const b = Object.assign({ x: 0, y: 0, z: 0, show: false, ry: 0 }, s.sac || {}); sac.visible = b.show; sac.position.set(b.x, b.y, b.z); sac.rotation.y = b.ry;
}

// ---------- V6 : chambre de nuit (lit, lampe de chevet, fenêtre + lune) ; imaginaire : elle en ver, villa-carton, oiseau ----------
const chambre = new THREE.Group(); chambre.visible = false; scene.add(chambre);
chambre.add(box(14, 8, 0.1, mat('#5b6b9a'), 0, 3, -1.6));            // mur bleu nuit
chambre.add(box(14, 0.1, 10, mat('#4a4058'), 0, -0.05, 2));          // sol
{ const f = new THREE.Group(); f.position.set(2.5, 2.6, -1.52); chambre.add(f);
  f.add(box(1.5, 1.7, 0.06, mat('#e8e2d6'))); f.add(box(1.3, 1.5, 0.07, new THREE.MeshBasicMaterial({ color: 0x182447 }), 0, 0, 0.01));
  const lune = new THREE.Mesh(new THREE.CircleGeometry(0.2, 32), new THREE.MeshBasicMaterial({ color: 0xfff3c4 })); lune.position.set(0.3, 0.35, 0.06); f.add(lune);
  f.add(box(0.05, 1.5, 0.08, mat('#e8e2d6'), 0, 0, 0.02)); f.add(box(1.3, 0.05, 0.08, mat('#e8e2d6'), 0, 0, 0.02)); }
// lit
{ chambre.add(box(3.0, 1.5, 0.2, mat('#7a5136'), 0, 0.75, -1.4, 0.06));       // tête de lit
  chambre.add(box(3.0, 0.4, 2.6, mat('#7a5136'), 0, 0.2, -0.15, 0.05));        // cadre
  chambre.add(box(2.85, 0.32, 2.5, mat('#f4f1ea'), 0, 0.55, -0.15, 0.08));     // matelas
  for (const x of [-0.7, 0.7]) chambre.add(box(1.0, 0.25, 0.5, mat('#ffffff'), x, 0.82, -1.05, 0.1)); }
const couette = box(2.9, 0.22, 1.7, mat('#7fa7d9'), 0, 0.78, 0.35, 0.1); chambre.add(couette);
// table de nuit + lampe
{ chambre.add(box(0.7, 0.7, 0.6, mat('#8a6446'), -2.0, 0.35, -1.05, 0.04)); chambre.add(cyl(0.08, 0.12, 0.4, mat('#d9c7a5')).translateX(-2.0).translateY(0.9).translateZ(-1.05)); }
const abatJour = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.3, 0.32, 24, 1, true), new THREE.MeshStandardMaterial({ color: 0xf3e3c0, side: THREE.DoubleSide, emissive: 0x000000 }));
abatJour.position.set(-2.0, 1.25, -1.05); chambre.add(abatJour);
const lampe = new THREE.PointLight(0xffd59a, 0, 6, 1.4); lampe.position.set(-1.9, 1.35, -0.7); chambre.add(lampe);
// elle en ver (imaginaire)
const ver = new THREE.Group(); ver.visible = false; scene.add(ver);
{ const rose = mat('#f29bb8');
  for (let i = 0; i < 6; i++) { const b = sph(0.34 - i * 0.03, rose); b.position.set(0.42 * i + 0.1, 0.32 - i * 0.02, 0); b.scale.set(1, 0.9, 0.9); ver.add(b); }
  const tete = new THREE.Group(); tete.position.set(-0.3, 0.75, 0); ver.add(tete); ver.userData.tete = tete;
  tete.add(sph(0.44, rose)); const bun = sph(0.16, mat('#5a3b2b')); bun.position.set(0, 0.45, -0.08); tete.add(bun);
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.46, 40, 20, 0, Math.PI * 2, 0, Math.PI * 0.42), mat('#5a3b2b')); cap.rotation.x = -0.6; tete.add(cap);
  for (const sx of [-1, 1]) { const e = sph(0.055, BLACK, 20); e.scale.set(1, 1.25, 0.5); e.position.set(sx * 0.15, 0.03, 0.42); tete.add(e);
    const br = box(0.14, 0.03, 0.03, BLACK, sx * 0.15, 0.17, 0.41); br.rotation.z = -sx * 0.25; tete.add(br); }
  const bo = new THREE.Mesh(new THREE.TorusGeometry(0.035, 0.013, 8, 20), BLACK); bo.position.set(0, -0.15, 0.43); tete.add(bo);
  const terre = new THREE.Mesh(new THREE.SphereGeometry(0.45, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), mat('#5b3a22')); terre.position.set(-0.6, 0, 0.75); terre.scale.set(1, 0.6, 1); ver.add(terre); ver.userData.terre = terre; }
// villa en carton (imaginaire) : carton ouvert, petit lit, piscine, télé, nom sur la porte
const villa = new THREE.Group(); villa.visible = false; scene.add(villa);
{ const k = mat('#c8935a'), kd = mat('#b07c45');
  villa.add(box(2.4, 0.06, 1.6, kd, 0, 0.03, 0)); villa.add(box(2.4, 0.9, 0.06, k, 0, 0.45, -0.8)); villa.add(box(0.06, 0.9, 1.6, k, -1.2, 0.45, 0)); villa.add(box(0.06, 0.9, 1.6, k, 1.2, 0.45, 0));
  villa.add(box(0.85, 0.9, 0.06, k, -0.78, 0.45, 0.8)); villa.add(box(0.85, 0.9, 0.06, k, 0.78, 0.45, 0.8));
  const porte = box(0.7, 0.75, 0.03, mat('#8a5a2e'), 0, 0.38, 0.82); villa.add(porte);
  const cv = document.createElement('canvas'); cv.width = 256; cv.height = 96; const g = cv.getContext('2d'); g.fillStyle = '#fff6e0'; g.fillRect(0, 0, 256, 96); g.fillStyle = '#c2185b'; g.font = 'bold 64px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText((window.UI && window.UI.name ? window.UI.name : 'Lena').replace(/^./, c => c.toUpperCase()) + ' ♥', 128, 50);
  const nom = new THREE.Mesh(new THREE.PlaneGeometry(0.62, 0.23), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(cv) })); nom.position.set(0, 0.58, 0.84); villa.add(nom);
  villa.add(box(0.6, 0.08, 0.38, mat('#ffffff'), -0.65, 0.1, -0.35, 0.02)); villa.add(box(0.6, 0.06, 0.26, mat('#e86a8f'), -0.65, 0.15, -0.3, 0.02));
  villa.add(box(0.7, 0.07, 0.5, mat('#e8e8e8'), 0.55, 0.06, -0.25)); villa.add(box(0.62, 0.02, 0.42, new THREE.MeshBasicMaterial({ color: 0x4fc3f7 }), 0.55, 0.1, -0.25));
  villa.add(box(0.36, 0.25, 0.05, mat('#222222'), 0.6, 0.45, -0.74)); villa.add(box(0.3, 0.19, 0.01, new THREE.MeshBasicMaterial({ color: 0x7fd3ff }), 0.6, 0.45, -0.71)); }
// oiseau (imaginaire)
const oiseau = new THREE.Group(); oiseau.visible = false; scene.add(oiseau);
{ const m = mat('#3c3c46'); const c = sph(0.55, m); c.scale.set(1, 0.9, 1.1); oiseau.add(c);
  const t = sph(0.33, m); t.position.set(0, 0.55, 0.35); oiseau.add(t);
  const bec = new THREE.Mesh(new THREE.ConeGeometry(0.1, 0.32, 16), mat('#f2a33a')); bec.rotation.x = Math.PI / 2; bec.position.set(0, 0.55, 0.75); oiseau.add(bec);
  for (const sx of [-1, 1]) { const e = sph(0.07, mat('#ffffff'), 16); e.position.set(sx * 0.13, 0.66, 0.62); oiseau.add(e); const p = sph(0.035, BLACK, 12); p.position.set(sx * 0.13, 0.66, 0.68); oiseau.add(p);
    const br = box(0.16, 0.04, 0.03, BLACK, sx * 0.12, 0.8, 0.62); br.rotation.z = sx * 0.4; oiseau.add(br);
    const aile = sph(0.35, m); aile.scale.set(0.3, 0.8, 1); aile.position.set(sx * 0.55, 0.05, 0); oiseau.add(aile); oiseau.userData['aile' + sx] = aile;
    const p2 = cyl(0.03, 0.03, 0.45, mat('#f2a33a')); p2.position.set(sx * 0.2, -0.65, 0); oiseau.add(p2); } }
function drawV6(s) {
  const on = !!s.chambre && !s.dream && !s.vide && !s.camp; chambre.visible = on;
  if (on) { scene.background = C('#26304f'); const l = s.lampe ?? 0; lampe.intensity = 2.6 * l; abatJour.material.emissive.set(l > 0.5 ? 0xffc870 : 0x000000);
    hemi.intensity = 0.7 + 0.85 * l; sun.intensity = 0.35 + 0.8 * l; couette.visible = s.couette !== false; }
  const pos = (o, q) => { const v = Object.assign({ x: 0, y: 0, z: 0, ry: 0, k: 1, show: false }, q || {}); o.visible = v.show; o.position.set(v.x, v.y, v.z); o.rotation.y = v.ry; o.scale.setScalar(v.k); return v; };
  const vv = pos(ver, s.ver); ver.userData.terre.visible = !!vv.terre; if (vv.show) { const t = s.t || 0; ver.children.forEach((b, i) => { if (i < 6) b.position.y = 0.32 - i * 0.02 + 0.05 * Math.sin(t * 6 - i * 0.9); }); ver.userData.tete.rotation.z = 0.12 * Math.sin((s.t || 0) * 3); }
  pos(villa, s.villa);
  const ov = pos(oiseau, s.oiseau); if (ov.show) { const t = s.t || 0; oiseau.userData['aile-1'].rotation.z = 0.6 * Math.sin(t * 18); oiseau.userData['aile1'].rotation.z = -0.6 * Math.sin(t * 18); oiseau.position.y = ov.y + 0.15 * Math.sin(t * 5); }
}
const BG = { room: '#d99878', dream: '#8e6aa8' };
window.draw = function (s) {
  // s: {cam:{x,y,z,tx,ty,tz,fov}, her:{...pose, face}, him:{...}, other:{...}, dream:bool, blanket:{x,y,z,show,ry,draped}}
  const dream = !!s.dream;
  const vide = s.vide || null;
  room.visible = !dream && !vide && !s.camp && !s.chambre; scene.background = C(vide ? vide.bg : dream ? BG.dream : BG.room);
  solVide.visible = !!vide; if (vide) solVide.material.color.set(vide.sol || '#e9efe9');
  socle.visible = !!s.socle;
  if (s.foule && !foule) creerFoule();
  if (foule) { foule.visible = !!s.foule; if (s.foule) foule.children.forEach(k => { k.position.y = 0.35 + 0.025 * Math.abs(Math.sin((s.t || 0) * 3 + k.userData.ph)); }); }
  place(beau, Object.assign({ show: false }, s.beau || {})); setFace(beau, (s.beau || {}).face || {});
  potes.forEach((p, i) => { const q = s['p' + i]; place(p, Object.assign({ show: false }, q || {})); setFace(p, (q || {}).face || {}); });
  place(her, s.her || {}); setFace(her, (s.her || {}).face || {});
  place(him, s.him || {}); setFace(him, (s.him || {}).face || {});
  place(other, Object.assign({ show: false }, s.other || {}));
  place(friend, Object.assign({ show: false }, s.friend || {})); setFace(friend, (s.friend || {}).face || {});
  const b = Object.assign({ x: 0, y: 0.8, z: -0.45, ry: 0, show: true, sx: 1, sy: 1, sz: 1 }, s.blanket || {});
  blanket.visible = b.show && !dream; blanket.position.set(b.x, b.y, b.z); blanket.rotation.y = b.ry; blanket.scale.set(b.sx, b.sy, b.sz);
  drawV4(s); drawV5(s); drawV6(s);
  const c = s.cam; camera.fov = c.fov || 30; camera.updateProjectionMatrix();
  camera.position.set(c.x, c.y, c.z); camera.lookAt(c.tx, c.ty, c.tz);
  renderer.render(scene, camera);
  return true;
};
// position à l'écran (pixels 1080x1920) du centre de la tête d'un personnage, pour le flou / zoom de la photo
window.headScreen = function (who) {
  const ch = { her, him, friend, other, beau }[who]; const v = new THREE.Vector3();
  ch.userData.head.getWorldPosition(v); v.project(camera);
  return { x: (v.x + 1) / 2 * W, y: (1 - v.y) / 2 * H };
};
window.ready = true;
