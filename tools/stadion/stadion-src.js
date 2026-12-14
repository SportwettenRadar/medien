/* Sportwetten Radar · 3D-Stadion der Startseite
   Quelle für stadion.js (Homepage). Bauen: tools/stadion/build.sh
   Die Szene läuft nur im oberen Szenen-Block (#szenen). Danach pausiert sie.
   Ohne WebGL, bei „Bewegung reduzieren“ oder „Daten sparen“ bleibt die Seite statisch (html.st-static). */
import * as THREE from 'three';
import {EffectComposer} from 'three/examples/jsm/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/examples/jsm/postprocessing/RenderPass.js';
import {UnrealBloomPass} from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/examples/jsm/postprocessing/OutputPass.js';

const doc = document.documentElement;
const REC = /[?&]rec\b/.test(location.search);      // Aufnahme/Prüfung: Bild für Bild steuerbar
const POSTER = /[?&]poster\b/.test(location.search); // Standbilder ohne Text
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const seg = (p, a, b) => ease(cl((p - a) / (b - a)));
const $ = id => document.getElementById(id);

function staticMode(reason) {
  doc.classList.add('st-static');
  doc.classList.remove('st-ready');
  if (window.console && reason) console.info('Stadion statisch:', reason);
}

function start() {
  const box = $('szenen'), cv = $('stadion');
  if (!box || !cv || doc.classList.contains('st-static')) return;
  const mq = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const save = navigator.connection && navigator.connection.saveData;
  if (!REC && (mq || save)) return staticMode(mq ? 'reduced-motion' : 'save-data');

  let R;
  try {
    R = new THREE.WebGLRenderer({canvas: cv, antialias: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: REC});
    if (!R.getContext()) throw new Error('kein Kontext');
  } catch (e) { return staticMode('kein WebGL'); }

  const small = Math.min(innerWidth, innerHeight) < 600 || (matchMedia('(pointer:coarse)').matches && innerWidth < 1100);
  let DPR = REC ? 1 : Math.min(devicePixelRatio || 1, small ? 1.25 : 1.5);
  const DPR_MIN = small ? .7 : .85;
  R.setPixelRatio(DPR);
  R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = .95;
  const AC = new THREE.Color('#2ee6a6'), BL = new THREE.Color('#4fc3f7');
  const S = new THREE.Scene(); S.background = new THREE.Color('#050d13'); S.fog = new THREE.FogExp2('#06111a', .0019);
  const C = new THREE.PerspectiveCamera(40, 1, .5, 2000);

  /* ---------- Rasen ---------- */
  const PL = 105, PW = 68;
  function tex(fn, w = 2100, h = 1360) { const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h); return c; }
  const pt = new THREE.CanvasTexture(tex((g, w, h) => {
    for (let i = 0; i < 14; i++) { g.fillStyle = i % 2 ? '#0b2b22' : '#0e3329'; g.fillRect(i * 150, 0, 150, h); }
    const id = g.getImageData(0, 0, w, h), d = id.data;
    for (let i = 0; i < d.length; i += 4) { const n = (Math.random() - .5) * 14; d[i] += n; d[i + 1] += n; d[i + 2] += n; }
    g.putImageData(id, 0, 0);
    const rg = g.createRadialGradient(w / 2, h / 2, 100, w / 2, h / 2, 1200); rg.addColorStop(0, 'rgba(255,255,255,.05)'); rg.addColorStop(1, 'rgba(0,0,0,.35)');
    g.fillStyle = rg; g.fillRect(0, 0, w, h);
  }, small ? 1050 : 2100, small ? 680 : 1360));
  pt.colorSpace = THREE.SRGBColorSpace; pt.anisotropy = 8;
  const pitch = new THREE.Mesh(new THREE.PlaneGeometry(PL + 8, PW + 8), new THREE.MeshStandardMaterial({map: pt, roughness: .92}));
  pitch.rotation.x = -Math.PI / 2; S.add(pitch);
  const lt = new THREE.CanvasTexture(tex((g) => {
    const s = 20, m = 680; g.strokeStyle = '#fff'; g.lineWidth = 5; g.fillStyle = '#fff';
    g.strokeRect(5, 5, 2090, 1350);
    g.beginPath(); g.moveTo(1050, 5); g.lineTo(1050, 1355); g.stroke();
    g.beginPath(); g.arc(1050, m, 9.15 * s, 0, 7); g.stroke(); g.beginPath(); g.arc(1050, m, 8, 0, 7); g.fill();
    for (const side of [0, 1]) {
      const x0 = side ? 2100 : 0, dir = side ? -1 : 1;
      g.strokeRect(side ? 2100 - 16.5 * s : 0, m - 20.16 * s, 16.5 * s, 40.32 * s);
      g.strokeRect(side ? 2100 - 5.5 * s : 0, m - 9.16 * s, 5.5 * s, 18.32 * s);
      g.beginPath(); g.arc(x0 + dir * 11 * s, m, 8, 0, 7); g.fill();
      g.beginPath(); g.arc(x0 + dir * 11 * s, m, 9.15 * s, side ? Math.PI - .93 : -.93, side ? Math.PI + .93 : .93); g.stroke();
    }
  }));
  lt.anisotropy = 8;
  const lineMat = new THREE.MeshBasicMaterial({map: lt, transparent: true, color: new THREE.Color(1.3, 1.5, 1.45), blending: THREE.AdditiveBlending, depthWrite: false, opacity: .62});
  const lines = new THREE.Mesh(new THREE.PlaneGeometry(PL, PW), lineMat); lines.rotation.x = -Math.PI / 2; lines.position.y = .03; S.add(lines);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(1400, 1400), new THREE.MeshStandardMaterial({color: '#060f15', roughness: 1}));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -.05; S.add(floor);

  /* ---------- Tore ---------- */
  function goal(x, d) {
    const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({color: '#e9f2f5', emissive: '#9fb4bd', emissiveIntensity: .4, roughness: .4});
    const post = h => new THREE.Mesh(new THREE.CylinderGeometry(.09, .09, h, 10), m);
    const p1 = post(2.44); p1.position.set(0, 1.22, -3.66); const p2 = p1.clone(); p2.position.z = 3.66;
    const cb = post(7.32); cb.rotation.x = Math.PI / 2; cb.position.y = 2.44; g.add(p1, p2, cb);
    const net = new THREE.LineSegments(new THREE.WireframeGeometry(new THREE.BoxGeometry(2, 2.44, 7.32, 6, 7, 20)), new THREE.LineBasicMaterial({color: '#9fb4bd', transparent: true, opacity: .18}));
    net.position.set(d, 1.22, 0); g.add(net); g.position.x = x; S.add(g);
  }
  goal(-PL / 2, -1); goal(PL / 2, 1);

  /* ---------- Tribünen ---------- */
  const MAXC = small ? 9000 : 22000;
  const crowd = new THREE.InstancedMesh(new THREE.BoxGeometry(.48, .72, .4), new THREE.MeshStandardMaterial({roughness: .85}), MAXC);
  const dummy = new THREE.Object3D(), col = new THREE.Color(); let ci = 0;
  const flashes = [], ledBands = [];
  const tierMat = new THREE.MeshStandardMaterial({color: '#0b1820', roughness: .9});
  const keep = small ? .45 : .88;
  function stand(cx, cz, len, rot) {
    const g = new THREE.Group(); g.position.set(cx, 0, cz); g.rotation.y = rot; S.add(g); g.updateMatrixWorld();
    for (let r = 0; r < 26; r++) {
      const y = 1.2 + r * 1.05, z = -r * 1.25;
      const step = new THREE.Mesh(new THREE.BoxGeometry(len, 1.05, 1.25), tierMat); step.position.set(0, y - .5, z); g.add(step);
      for (let x = -len / 2 + .6; x < len / 2; x += .75) {
        if (ci >= MAXC || Math.random() > keep) continue;
        dummy.position.set(x + (Math.random() - .5) * .15, y + .45, z); dummy.updateMatrix();
        crowd.setMatrixAt(ci, dummy.matrix.clone().premultiply(g.matrixWorld));
        const k = Math.random(); col.setHSL(.55 + Math.random() * .1, .2, .03 + Math.random() * .05);
        if (k < .16) col.setRGB(.02, .12, .09); if (k > .985) col.setRGB(.25, .28, .3);
        crowd.setColorAt(ci, col); if (Math.random() < .012) flashes.push(ci); ci++;
      }
    }
    const slab = new THREE.Mesh(new THREE.BoxGeometry(len + 6, .6, 16), new THREE.MeshStandardMaterial({color: '#0a141b', roughness: .8}));
    slab.position.set(0, 31.6, -14); g.add(slab);
  }
  stand(0, -(PW / 2 + 9), PL + 18, 0); stand(0, PW / 2 + 9, PL + 18, Math.PI); stand(-(PL / 2 + 11), 0, PW + 18, Math.PI / 2); stand(PL / 2 + 11, 0, PW + 18, -Math.PI / 2);
  // Bande und Dachkante als geschlossene Rechtecke: Ecken treffen sich exakt, nichts überlappt
  function rail(A, B, y, h, t, mat) {
    const parts = [[2 * A + t, t, 0, B], [2 * A + t, t, 0, -B], [t, 2 * B - t, A, 0], [t, 2 * B - t, -A, 0]];
    for (const [w, d, x, z] of parts) { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); S.add(m); if (h > .5) ledBands.push(m); }
  }
  const ledMat = new THREE.MeshBasicMaterial({color: new THREE.Color(.1, .42, .3)});
  rail(PL / 2 + 10, PW / 2 + 8, .55, .9, .12, ledMat);
  rail(PL / 2 + 12, PW / 2 + 10, 31, .35, .35, new THREE.MeshBasicMaterial({color: new THREE.Color(.22, .45, .55)}));
  crowd.count = ci; crowd.instanceMatrix.needsUpdate = true; crowd.instanceColor.needsUpdate = true; S.add(crowd);

  /* ---------- Flutlicht ---------- */
  const coneMat = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: {o: {value: .03}},
    vertexShader: 'varying float v;varying vec3 n;varying vec3 p;void main(){v=uv.y;n=normalize(normalMatrix*normal);vec4 mv=modelViewMatrix*vec4(position,1.);p=mv.xyz;gl_Position=projectionMatrix*mv;}',
    fragmentShader: 'uniform float o;varying float v;varying vec3 n;varying vec3 p;void main(){float f=pow(abs(dot(n,normalize(-p))),1.6);gl_FragColor=vec4(vec3(.75,.92,1.)*o*f*pow(v,1.8),1.);}'});
  for (const [x, z] of [[-70, -52], [70, -52], [-70, 52], [70, 52]]) {
    const t = new THREE.Group(); t.position.set(x, 0, z); S.add(t);
    const pole = new THREE.Mesh(new THREE.CylinderGeometry(.5, .9, 44, 8), new THREE.MeshStandardMaterial({color: '#0d1a22'})); pole.position.y = 22; t.add(pole);
    const head = new THREE.Group(); head.position.y = 46; t.add(head); head.lookAt(new THREE.Vector3(-x, -40, -z).normalize().multiplyScalar(10).add(new THREE.Vector3(0, 46, 0)));
    head.add(new THREE.Mesh(new THREE.BoxGeometry(9, 5, .5), new THREE.MeshStandardMaterial({color: '#0d1a22'})));
    const bm = new THREE.MeshBasicMaterial({color: new THREE.Color(3.6, 3.9, 4.2)}), bg = new THREE.PlaneGeometry(1.1, 1.1);
    for (let i = 0; i < 6; i++) for (let j = 0; j < 3; j++) { const b = new THREE.Mesh(bg, bm); b.position.set(-3.6 + i * 1.45, -1.45 + j * 1.45, .3); head.add(b); }
    const len = Math.hypot(x, z, 46) * 1.02;
    const cone = new THREE.Mesh(new THREE.CylinderGeometry(.8, 22, len, 40, 1, true), coneMat);
    const dir = new THREE.Vector3(-x * .55, -46, -z * .55).normalize();
    cone.position.copy(new THREE.Vector3(0, 46, 0).add(dir.clone().multiplyScalar(len / 2)));
    cone.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), dir); t.add(cone);
    const sp = new THREE.SpotLight('#dff3ff', 1800, 260, .42, .6, 1.6); sp.position.set(x, 46, z); sp.target.position.set(x * .35, 0, z * .35); S.add(sp, sp.target);
  }
  S.add(new THREE.HemisphereLight('#4fc3f7', '#03080b', .35));

  /* ---------- Staub im Licht ---------- */
  const dN = small ? 500 : 1400, dP = new Float32Array(dN * 3);
  for (let i = 0; i < dN; i++) { dP[i * 3] = (Math.random() - .5) * 150; dP[i * 3 + 1] = Math.random() * 40; dP[i * 3 + 2] = (Math.random() - .5) * 110; }
  const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(dP, 3));
  const dust = new THREE.Points(dg, new THREE.PointsMaterial({size: .16, color: '#bfe9ff', transparent: true, opacity: .16, blending: THREE.AdditiveBlending, depthWrite: false})); S.add(dust);

  /* ---------- Spieler-Tracking ---------- */
  const form = [[-50, 0], [-36, -22], [-38, -7], [-38, 7], [-36, 22], [-20, -14], [-22, 0], [-20, 14], [-6, -24], [-4, 0], [-6, 24],
    [50, 0], [38, -20], [40, -6], [40, 8], [38, 21], [26, -12], [24, 2], [27, 15], [14, -22], [16, 0], [14, 22]];
  const pillarMat = c => new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: {c: {value: c}, o: {value: 1}},
    vertexShader: 'varying float v;void main(){v=uv.y;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'uniform vec3 c;uniform float o;varying float v;void main(){gl_FragColor=vec4(c*pow(1.-v,1.5)*.45*o,1.);}'});
  const players = [];
  const ringG = new THREE.RingGeometry(.9, 1.15, 40), discG = new THREE.CircleGeometry(.9, 40), pilG = new THREE.CylinderGeometry(.28, .28, 4.2, 16, 1, true), headG = new THREE.SphereGeometry(.34, 20, 14);
  const pmats = {};
  for (const home of [true, false]) {
    const c = (home ? AC : BL).clone();
    pmats[home] = {
      ring: new THREE.MeshBasicMaterial({color: c.clone().multiplyScalar(1.3), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false}),
      disc: new THREE.MeshBasicMaterial({color: c, transparent: true, opacity: .1, blending: THREE.AdditiveBlending, depthWrite: false}),
      pil: pillarMat(c), head: new THREE.MeshBasicMaterial({color: c.clone().multiplyScalar(1.4), transparent: true})
    };
  }
  form.forEach(([x, z], i) => {
    const home = i < 11, M = pmats[home], g = new THREE.Group(); S.add(g);
    const ring = new THREE.Mesh(ringG, M.ring); ring.rotation.x = -Math.PI / 2; ring.position.y = .06;
    const disc = new THREE.Mesh(discG, M.disc); disc.rotation.x = -Math.PI / 2; disc.position.y = .05;
    const pil = new THREE.Mesh(pilG, M.pil); pil.position.y = 2.1;
    const hd = new THREE.Mesh(headG, M.head); hd.position.y = 4.4;
    g.add(ring, disc, pil, hd); players.push({g, x, z, ph: Math.random() * 9, home});
  });
  const bc = tex((g) => {
    g.fillStyle = '#f4f7f8'; g.fillRect(0, 0, 256, 128); g.fillStyle = '#1b2a33';
    for (let i = 0; i < 12; i++) { const x = (i % 6) * 44 + (i > 5 ? 22 : 0), y = i > 5 ? 92 : 36; g.beginPath(); for (let k = 0; k < 5; k++) { const a = k * 1.2566 - 1.57; g.lineTo(x + 12 * Math.cos(a), y + 12 * Math.sin(a)); } g.fill(); }
  }, 256, 128);
  const ball = new THREE.Mesh(new THREE.SphereGeometry(.42, 32, 20), new THREE.MeshStandardMaterial({map: new THREE.CanvasTexture(bc), roughness: .45, emissive: '#ffffff', emissiveIntensity: .25}));
  S.add(ball);

  /* ---------- Schussbahnen ---------- */
  const HOT = new THREE.Vector3(36, 0, -4);
  const arcs = [[24, -12], [16, 0], [27, 15], [20, -6]].map(([x, z], i) => {
    const a = new THREE.Vector3(x, .4, z), b = new THREE.Vector3(PL / 2, 1.2 + i * .4, -2 + i * 1.3), m = a.clone().lerp(b, .5); m.y = 5 + i * 1.5;
    const geo = new THREE.TubeGeometry(new THREE.QuadraticBezierCurve3(a, m, b), 80, .09, 8, false);
    const mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({color: (i === 3 ? AC : BL).clone().multiplyScalar(1.5), transparent: true, opacity: .85}));
    S.add(mesh); return {mesh, n: geo.index.count, d: i * .12};
  });

  /* ---------- Druck-Heatmap ---------- */
  const GX = 11, GZ = 7, heat = new THREE.InstancedMesh(new THREE.BoxGeometry(4.2, 1, 4.2), new THREE.MeshStandardMaterial({roughness: .55, metalness: .05, transparent: true, opacity: .92}), GX * GZ);
  const hv = [];
  for (let i = 0; i < GX; i++) for (let j = 0; j < GZ; j++) {
    const x = -PL / 2 + 6 + i * (PL - 12) / (GX - 1), z = -PW / 2 + 6 + j * (PW - 12) / (GZ - 1);
    const v = Math.exp(-((x - 30) ** 2 / 260 + (z + 3) ** 2 / 160)) + Math.exp(-((x - 8) ** 2 / 300 + (z - 14) ** 2 / 120)) * .45 + Math.random() * .03;
    hv.push([x, z, v]); heat.setColorAt(hv.length - 1, new THREE.Color('#1f6470').lerp(AC, Math.min(1, Math.max(0, (v - .3) * 1.5))).multiplyScalar(.6 + v * .4));
  }
  S.add(heat);

  /* ---------- Radar ---------- */
  const radarMat = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: {t: {value: 0}, o: {value: 0}},
    vertexShader: 'varying vec2 u;void main(){u=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'uniform float t;uniform float o;varying vec2 u;void main(){float r=length(u);if(r>1.)discard;float a=atan(u.y,u.x);float s=mod(a-t*1.8,6.2832);float sweep=exp(-s*2.6)*.45;float rings=smoothstep(.02,0.,abs(fract(r*4.)-.5)-.47)*.14;float edge=smoothstep(.015,0.,abs(r-.995))*.5;float ping=0.;for(int i=0;i<3;i++){float pr=fract(t*.45+float(i)/3.);ping+=smoothstep(.025,0.,abs(r-pr))*(1.-pr)*.6;}gl_FragColor=vec4(vec3(.18,.9,.65)*(sweep*(1.-r*.4)+rings+edge+ping)*o,1.);}'});
  const radar = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), radarMat); radar.rotation.x = -Math.PI / 2; radar.position.set(HOT.x, .08, HOT.z); S.add(radar);
  const beacon = new THREE.Mesh(new THREE.CylinderGeometry(.22, .22, 34, 16, 1, true), pillarMat(AC.clone().multiplyScalar(1.1))); beacon.position.set(HOT.x, 17, HOT.z); S.add(beacon);

  /* ---------- 3D-Trackrecord (echte Jahreskurve der Live-Wetten) ---------- */
  const series = (window.TRACKRECORD_TAGE || []).map(s => s.q);
  const J = (window.TRACKRECORD_JAHRE || []).slice().sort((a, b) => a.jahr - b.jahr).pop() || null;
  const BE = J && J.quote ? Math.round(1000 / Math.round(J.quote * 100) * 100) / 10 : null;
  const yOf = q => (q - 44) * 1.25, chart = new THREE.Group(); S.add(chart);
  let tube = null, tubeN = 0, area = null, areaN = 0, cCurve = null, head = null, halo = null;
  if (series.length > 3) {
    const pts = series.map((q, i) => new THREE.Vector3(-22 + i / (series.length - 1) * 60, yOf(q), -8));
    cCurve = new THREE.CatmullRomCurve3(pts, false, 'catmullrom', .2);
    const tg = new THREE.TubeGeometry(cCurve, 600, .2, 10, false); tubeN = tg.index.count;
    tube = new THREE.Mesh(tg, new THREE.MeshBasicMaterial({color: AC.clone().multiplyScalar(1.7)})); chart.add(tube);
    const ap = [], ai = [], vy = [], cp = cCurve.getPoints(600);
    cp.forEach((p, i) => { ap.push(p.x, p.y, p.z, p.x, 0, p.z); vy.push(1, 0); if (i) { const k = i * 2; ai.push(k - 2, k - 1, k, k - 1, k + 1, k); } });
    const ag = new THREE.BufferGeometry(); ag.setAttribute('position', new THREE.Float32BufferAttribute(ap, 3)); ag.setAttribute('h', new THREE.Float32BufferAttribute(vy, 1)); ag.setIndex(ai); areaN = ai.length;
    area = new THREE.Mesh(ag, new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, uniforms: {o: {value: 1}},
      vertexShader: 'attribute float h;varying float v;void main(){v=h;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader: 'uniform float o;varying float v;void main(){gl_FragColor=vec4(vec3(.18,.9,.65)*v*v*.3*o,1.);}'})); chart.add(area);
    if (BE) {
      const bl = new THREE.Mesh(new THREE.PlaneGeometry(64, .2), new THREE.MeshBasicMaterial({color: new THREE.Color(1.6, .45, .4), transparent: true, opacity: .8})); bl.position.set(8, yOf(BE), -8); chart.add(bl);
      const bs = new THREE.Mesh(new THREE.PlaneGeometry(64, 24), new THREE.MeshBasicMaterial({color: '#ef6a5c', transparent: true, opacity: .05, side: THREE.DoubleSide, depthWrite: false})); bs.rotation.x = -Math.PI / 2; bs.position.set(8, yOf(BE), -8); chart.add(bs);
    }
    for (let q = 45; q <= 65; q += 5) { const l = new THREE.Mesh(new THREE.PlaneGeometry(64, .05), new THREE.MeshBasicMaterial({color: '#9db4c4', transparent: true, opacity: .22})); l.position.set(8, yOf(q), -8.4); chart.add(l); }
    head = new THREE.Mesh(new THREE.SphereGeometry(.6, 24, 16), new THREE.MeshBasicMaterial({color: AC.clone().multiplyScalar(2.5)})); chart.add(head);
    halo = new THREE.Mesh(new THREE.RingGeometry(1.4, 1.7, 48), new THREE.MeshBasicMaterial({color: AC.clone().multiplyScalar(2), transparent: true, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, depthWrite: false})); chart.add(halo);
  }

  /* ---------- Nachbearbeitung ---------- */
  const comp = new EffectComposer(R); comp.addPass(new RenderPass(S, C));
  const bloom = new UnrealBloomPass(new THREE.Vector2(1, 1), .3, .35, .88); comp.addPass(bloom); comp.addPass(new OutputPass());
  { const bs = bloom.setSize.bind(bloom), q = REC ? 1 : (small ? .5 : .6); bloom.setSize = (w, h) => bs(Math.round(w * q), Math.round(h * q)); }

  /* ---------- Kamera ---------- */
  const V = (x, y, z) => new THREE.Vector3(x, y, z);
  let portrait = false;
  const KP = [[0, V(-40, 4.5, 30), V(12, 9, -12), 64], [.24, V(-92, 88, 0), V(14, 0, 0), 50], [.46, V(14, 16, 30), V(38, 1, -4), 56], [.68, V(4, 30, 40), V(8, 12, -8), 72], [.92, V(0, 190, 210), V(0, 0, 0), 52]];
  const KL = [[0, V(-46, 5.5, 30), V(14, 3, -6), 40], [.24, V(0, 96, 58), V(0, 0, 3), 40], [.46, V(16, 13, 24), V(40, 1, -6), 44], [.68, V(-22, 12, 36), V(-12, 10, -8), 46], [.92, V(0, 130, 150), V(0, 0, 0), 40]];
  function camAt(p, t) {
    const K = portrait ? KP : KL; let i = 0; while (i < K.length - 2 && p > K[i + 1][0]) i++;
    const a = K[i], b = K[i + 1], f = ease(cl((p - a[0]) / (b[0] - a[0])));
    const pos = a[1].clone().lerp(b[1], f), tg = a[2].clone().lerp(b[2], f), fov = a[3] + (b[3] - a[3]) * f;
    const hero = 1 - seg(p, 0, .2);
    pos.add(V(Math.sin(t * .13) * 6 * hero + Math.sin(t * .7) * .25, Math.sin(t * .5) * .3, Math.cos(t * .11) * 3 * hero));
    const orb = seg(p, .58, .7) * (1 - seg(p, .74, .86)); pos.x += Math.sin(t * .25) * 10 * orb;
    C.position.copy(pos); C.lookAt(tg); C.fov = fov; C.updateProjectionMatrix();
  }

  /* ---------- HTML-Ebenen ---------- */
  const L = [1, 2, 3, 4].map(i => $('sc' + i));
  const chips = ['c1', 'c2', 'c3'].map($), ph = $('ph'), m2 = $('m2'), idx = Array.prototype.slice.call(document.querySelectorAll('.sc-idx i')), shade = $('st-shade');
  const W$ = new WeakMap();
  function st(el, k, v) { let m = W$.get(el); if (!m) W$.set(el, m = {}); if (m[k] !== v) { m[k] = v; el.style[k] = v; } }
  function cls(el, c, on) { let m = W$.get(el); if (!m) W$.set(el, m = {}); const k = 'c:' + c; if (m[k] !== on) { m[k] = on; el.classList.toggle(c, on); } }
  function layer(el, p, inA, inB, outA, outB, dy) {
    if (!el) return;
    const i = seg(p, inA, inB), o = outA >= 1 ? 0 : seg(p, outA, outB), op = i * (1 - o);
    st(el, 'opacity', op.toFixed(2)); st(el, 'visibility', op < .01 ? 'hidden' : 'visible');
    if (op >= .01) st(el, 'transform', 'translate3d(0,' + ((1 - i) * dy - o * dy).toFixed(1) + 'px,0)');
    cls(el, 'is-on', op > .5);
  }
  const counts = Array.prototype.map.call(document.querySelectorAll('[data-count]'), e => ({e, to: parseFloat(e.getAttribute('data-count')), d: parseInt(e.getAttribute('data-dec') || '0', 10), v: null}));
  let lastAct = -1;
  let vw = innerWidth, vh = innerHeight;
  function ui(p, t) {
    const w = vw, h = vh;
    layer(L[0], p, -1, 0, .07, .15, -40);
    layer(L[1], p, .13, .21, .3, .36, 60);
    layer(L[2], p, .36, .44, .52, .58, 60);
    layer(L[3], p, .6, .68, 2, 2, 60);
    const cpos = portrait ? [[w * .5 - 130, h * .14], [w * .5 - 110, h * .27], [w * .5 - 140, h * .4]] : [[w * .56, h * .2], [w * .68, h * .42], [w * .55, h * .62]];
    chips.forEach((c, k) => {
      if (!c) return;
      const f = seg(p, .15 + k * .025, .23 + k * .025), o = seg(p, .29, .35), s = k % 2 ? 1 : -1;
      const co = f * (1 - o); st(c, 'opacity', co.toFixed(2)); if (co < .005) return;
      st(c, 'transform', 'translate3d(' + (cpos[k][0] + (1 - f) * s * w * .6).toFixed(1) + 'px,' + (cpos[k][1] + (1 - f) * 80 - o * 90 + Math.sin(t * .9 + k) * 5).toFixed(1) + 'px,0) perspective(900px) rotateY(' + ((1 - f) * -s * 35).toFixed(1) + 'deg) rotateZ(' + ((1 - f) * s * 14).toFixed(1) + 'deg)');
    });
    if (ph) {
      const f3 = seg(p, .37, .47), o3 = seg(p, .52, .58), pw = portrait ? 244 : 320, phh = portrait ? 504 : 660;
      const ksc = portrait ? .72 : Math.min(1, (h * .8) / phh, (w * .3) / pw);
      const px = portrait ? w / 2 - pw / 2 : (w < 1180 ? w * .76 : Math.max(w * .66, w - (pw * ksc) / 2 - w * .12)) - pw / 2, py = portrait ? h * .13 : h / 2 - phh / 2;
      const po = cl(f3 * 1.5) * (1 - o3); st(ph, 'opacity', po.toFixed(2));
      if (po > .005) st(ph, 'transform', 'translate3d(' + (px + (1 - f3) * w * .35).toFixed(1) + 'px,' + (py + (1 - f3) * h * .8 - o3 * h * .3 + Math.sin(t * .8) * 6).toFixed(1) + 'px,0) perspective(1600px) rotateX(' + ((1 - f3) * 50 + Math.sin(t * .6) * 2).toFixed(2) + 'deg) rotateY(' + ((1 - f3) * -55 - 14 + o3 * 30 + Math.sin(t * .5) * 3).toFixed(2) + 'deg) rotateZ(' + ((1 - f3) * 18 + 3).toFixed(2) + 'deg) scale(' + (ksc * (.7 + .3 * f3)).toFixed(3) + ')');
      if (m2) { const fm = seg(p, .45, .49); st(m2, 'transform', 'translateY(' + ((1 - fm) * 30).toFixed(1) + 'px) scale(' + (.9 + .1 * fm).toFixed(3) + ')'); st(m2, 'opacity', fm.toFixed(2)); }
    }
    const fq = seg(p, .59, .66);
    counts.forEach(c => {
      const v = (c.to * fq).toLocaleString('de-DE', {minimumFractionDigits: c.d, maximumFractionDigits: c.d});
      if (v !== c.v) { c.v = v; c.e.firstChild.nodeValue = v; }
    });
    const act = p < .12 ? 0 : p < .33 ? 1 : p < .55 ? 2 : 3;
    if (act !== lastAct) { lastAct = act; idx.forEach((e, k) => e.classList.toggle('on', k === act)); }
  }

  /* ---------- Bild ---------- */
  let fc = 0;
  function frame(t, p, pUi) {
    portrait = vw < 760 || vh > vw;
    camAt(p, t);
    const s2 = seg(p, .12, .24), s3 = seg(p, .34, .46), s4 = seg(p, .56, .66);
    players.forEach(P => { const k = t * .5 + P.ph; P.g.position.set(P.x + Math.sin(k) * 2.2 + (P.home ? 3 : -1) * s3, 0, P.z + Math.cos(k * .8) * 1.6); P.g.visible = s4 < .98; });
    for (const home of [true, false]) { const M = pmats[home]; M.ring.opacity = 1 - s4; M.disc.opacity = .1 * (1 - s4); M.pil.uniforms.o.value = 1 - s4; M.head.opacity = 1 - s4; }
    const bt = t * .9; ball.position.set(20 + Math.sin(bt) * 9 + s3 * 10, .42 + Math.abs(Math.sin(bt * 2.2)) * 1.8 * (1 - s3), -2 + Math.cos(bt * .8) * 6); ball.rotation.set(bt * 4, bt * 3, 0); ball.visible = s4 < .95;
    const hOn = s2 * (1 - seg(p, .36, .44));
    if (hOn > .001) {
      hv.forEach(([x, z, v], k) => { const hh = v < .3 ? .0001 : Math.max(.02, (1.2 + v * 7 + Math.sin(t * 1.2 + x * .15 + z * .2) * .3 * v) * hOn); dummy.position.set(x, hh / 2, z); const sx = hh < .01 ? 0 : .62 * cl(hOn * 1.4); dummy.scale.set(sx, hh, sx); dummy.updateMatrix(); heat.setMatrixAt(k, dummy.matrix); });
      heat.instanceMatrix.needsUpdate = true;
    }
    heat.visible = hOn > .01; heat.material.opacity = .92 * cl(hOn * 1.6);
    arcs.forEach(a => { const f = cl((seg(p, .16, .3) - a.d) / (1 - a.d)) * (1 - seg(p, .5, .58)); a.mesh.geometry.setDrawRange(0, Math.floor(a.n * f / 3) * 3); a.mesh.visible = f > .01; });
    radarMat.uniforms.t.value = t; radarMat.uniforms.o.value = seg(p, .3, .42) * (1 - seg(p, .56, .64));
    beacon.material.uniforms.o.value = seg(p, .36, .46) * (1 - seg(p, .54, .6)) * (.8 + .2 * Math.sin(t * 6));
    const grow = seg(p, .55, .68), cOn = 1 - seg(p, .84, .92);
    chart.visible = !!tube && grow > .001 && cOn > .001;
    if (tube) {
      chart.position.y = (1 - grow) * -6; chart.scale.y = Math.max(.001, grow);
      const g2 = cl(grow * 1.08);
      tube.geometry.setDrawRange(0, Math.floor(tubeN * g2 / 3) * 3);
      area.material.uniforms.o.value = grow * cOn; area.geometry.setDrawRange(0, Math.floor(areaN * g2 / 3) * 3);
      const hp = cCurve.getPointAt(cl(g2, 0, .9999)); head.position.copy(hp); halo.position.copy(hp); halo.lookAt(C.position); halo.scale.setScalar(1 + Math.sin(t * 3) * .15);
    }
    lineMat.opacity = .62 * (1 - s4 * .65); pitch.material.color.setScalar(1 - s4 * .55);
    ledMat.color.setRGB(.1, .42 + .04 * Math.sin(t * 1.5), .3);
    if ((++fc & 3) === 0) { for (let k = 0; k < flashes.length; k++) { const on = Math.sin(t * 7 + k * 13.7) > .985; col.setScalar(on ? 3 : .12); crowd.setColorAt(flashes[k], col); }
      crowd.instanceColor.needsUpdate = true; }
    dust.rotation.y = t * .01;
    if (!POSTER) ui(pUi === undefined ? p : pUi, t);
    comp.render();
  }

  /* ---------- Größe ---------- */
  function resize(force) {
    const w = innerWidth, h = Math.max(innerHeight, document.documentElement.clientHeight);
    if (!force && w === vw && Math.abs(h - vh) < 140) return; // Adressleiste am Handy: nicht neu aufbauen
    vw = w; vh = h; R.setSize(w, h, false); comp.setSize(w, h); bloom.resolution.set(w / (small ? 2 : 1.5), h / (small ? 2 : 1.5));
    C.aspect = w / h; C.updateProjectionMatrix();
  }
  addEventListener('resize', () => resize(false)); resize(true);

  /* Szenen-Fortschritt: 0 … 1 im gepinnten Block, danach Fahrt in die Totale, dann Pause */
  let bTop = 0, bH = 0, ih = innerHeight;
  function measure() { bTop = box.offsetTop; bH = box.offsetHeight; ih = innerHeight; }
  measure(); addEventListener('resize', measure); addEventListener('load', measure);
  if (window.ResizeObserver) new ResizeObserver(measure).observe(box);
  function progress() {
    const top = bTop, innerHeight = ih, len = Math.max(1, bH - innerHeight), y = scrollY - top;
    const q = cl(y / len);
    const after = cl((y - len) / innerHeight);
    return {p: q * .78 + after * .14, pUi: q * .78, after, y, len};
  }
  window.__frame = (t, p) => frame(t, p);
  window.__stadion = true;

  if (REC || POSTER) { frame(4, 0); doc.classList.add('st-ready'); return; }

  let sp = progress().p, running = true, t0 = performance.now(), last = t0;
  function loop(ms) {
    const pr = progress();
    const beyond = pr.after >= 1;
    if (beyond || document.hidden) { running = false; cv.style.visibility = beyond ? 'hidden' : ''; return; }
    cv.style.visibility = '';
    const dt = Math.min(.25, (ms - last) / 1000); last = ms;
    sp += (pr.p - sp) * (1 - Math.exp(-dt * 7));
    frame((ms - t0) / 1000, sp, Math.min(sp, .78));
    if (shade) st(shade, 'opacity', cl(pr.after * 1.15).toFixed(2));
    tune(dt);
    requestAnimationFrame(loop);
  }
  /* Adaptive Qualität: läuft es zu langsam, sinkt die Auflösung schrittweise (nie zurück nach oben) */
  let acc = 0, n = 0, skip = 30;
  function tune(dt) {
    if (skip > 0) { skip--; return; }
    acc += dt; n++;
    if (n < 45) return;
    const avg = acc / n; acc = 0; n = 0;
    if (avg > 1 / 50 && DPR > DPR_MIN) {
      DPR = Math.max(DPR_MIN, +(DPR - .2).toFixed(2)); R.setPixelRatio(DPR); comp.setPixelRatio(DPR); resize(true); skip = 20;
    }
  }
  function wake() { if (!running) { running = true; last = performance.now(); skip = 20; requestAnimationFrame(loop); } }
  addEventListener('scroll', wake, {passive: true});
  document.addEventListener('visibilitychange', wake);
  requestAnimationFrame((ms) => { frame(0, sp, Math.min(sp, .78)); doc.classList.add('st-ready'); requestAnimationFrame(loop); });
}

try { start(); } catch (e) { staticMode(e && e.message); }
