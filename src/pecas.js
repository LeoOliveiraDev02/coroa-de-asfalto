// pecas.js: monta cada peça do carro. add(material, geometria, {esp: espelhar no outro lado})
import * as THREE from 'three';
import { grid, mirror, wing, teOf, blade, sweep, revolve, fillet, rbox, xf, lerp, clamp, smooth, pchip, stations, outward, invert } from './geo.js';
import * as C from './corpo.js';

const rad = d => d * Math.PI / 180;

export function carroceria(add, D) {
  const n = (x, min = 4) => Math.max(min, Math.round(x * D));
  // ---------- chassi, bico e cockpit ----------
  add('paint', outward(C.chassisOuter(n(170), n(44)), null, [1, 0, 0]), { esp: 1 });
  const [cf, ct] = C.CK;
  add('escuro', outward(grid(n(54), n(12), (u, v) => { // parede interna
    const z = lerp(cf, ct, .5 - .5 * Math.cos(Math.PI * u)), [x, y] = C.bordaCockpit(z), k = Math.sin(v * Math.PI / 2);
    return [x * (1 - .25 * v * v) * (v > .9 ? 1 - (v - .9) * 10 : 1), lerp(y, .24, k), lerp(z, .06, .12 * v)];
  }), null, [-1, 0, 0]), { esp: 1 });
  // borda do cockpit em carbono
  const rim = []; for (let i = 0; i <= 40; i++) { const z = lerp(cf, ct, .5 - .5 * Math.cos(Math.PI * i / 40)), [x, y] = C.bordaCockpit(z); rim.push([Math.max(x, .0001), y + .001, z]); }
  add('carbono', outward(sweep(rim, () => [.007, .009], { n: n(70), m: 8, ref: [0, 1, 0] })), { esp: 1 });
  // proteção de cabeça acolchoada
  const hr = pchip([0, .35, 1], [.0, .85, 1]);
  add('espuma', outward(sweep([[.205, .640, .16], [.222, .665, .02], [.222, .700, -.14], [.208, .725, -.27], [.150, .738, -.37], [0, .742, -.395]], u => [.018 + .040 * hr(u), .016 + .022 * hr(u)], { n: n(40), m: n(14), ref: [0, 1, 0], power: 3 })), { esp: 1 });
  // defletor de ar na frente do cockpit
  add('carbono', outward(sweep([[.0, .668, .600], [.08, .668, .575], [.155, .668, .49], [.2, .664, .36]], u => [.020 * (1 - .75 * u), .0025], { n: n(20), m: 8, ref: [0, 1, .45] })), { esp: 1 });

  // ---------- sidepods e cobertura do motor ----------
  const A = C.coverA(n(70), n(84)), B = C.coverB(n(110), n(84));
  add('paint', outward(A, null, [1, 0, 0]), { esp: 1 }); add('paint', outward(B, null, [1, 0, 0]), { esp: 1 });
  // lábio arredondado e duto da entrada de ar
  const nv = n(84), edge = []; { const p = A.attributes.position.array; for (let j = 0; j <= nv; j++) edge.push([p[j * 3], p[j * 3 + 1], p[j * 3 + 2]]); }
  const y0 = C.y0Cover(C.ZC), inset = (p, d) => { const r = Math.hypot(p[0], p[1] - y0) || 1; return [p[0] * (1 - d / r), y0 + (p[1] - y0) * (1 - d / r)]; };
  add('carbono', outward(grid(6, nv, (u, v, i, j) => { const a = u * Math.PI, p = edge[j], q = inset(p, .008 * (1 - Math.cos(a))); return [...q, p[2] + .011 * Math.sin(a)]; }), null, [0, 0, 1]), { esp: 1 });
  add('escuro', grid(n(10), nv, (u, v, i, j) => { const p = edge[j], q = inset(p, .016 + .075 * u); return [q[0], q[1] - .012 * u, lerp(p[2], .06, u)]; }), { esp: 1, dupla: 1 });
  add('radiador', outward(grid(4, 6, (u, v) => [lerp(.30, .57, u), lerp(.38, .525, v), .075 - .05 * u]), null, [0, 0, 1]), { esp: 1 });

  // tampa frontal da cobertura (atrás da cabeça)
  add('carbono', outward(grid(n(8), nv, (u, v) => { const y = C.y0Cover(C.ZM), ph = lerp(-Math.PI / 2, Math.PI / 2, v), r = C.rayCover(C.ZM, ph, y) * (1 - u); return [r * Math.cos(ph) * .996, y + r * Math.sin(ph), C.ZM + .012 * Math.sin(u * 3.1)]; }), null, [0, 0, 1]), { esp: 1 });
  // tomada de ar superior (airbox)
  const ab = stations([[-.335, .108, .960, .815, 2.7], [-.37, .116, .967, .806, 2.7], [-.50, .126, .962, .775, 2.6], [-.64, .112, .944, .775, 2.5], [-.84, .070, .905, .78, 2.4]]);
  const oval = (z, th, k = 0) => { const [w, t, b, p] = ab(z), m = (t + b) / 2, h = (t - b) / 2, c = Math.cos(th), s = Math.sin(th), nar = 1 - .20 * s; return [Math.sign(c) * Math.pow(Math.abs(c), 2 / p) * (w - k) * nar, m + Math.sign(s) * Math.pow(Math.abs(s), 2 / p) * (h - k), z]; };
  add('paint', outward(grid(n(30), n(40), (u, v) => oval(lerp(-.335, -.84, u), v * Math.PI * 2), { wrapV: true })));
  add('carbono', outward(grid(6, n(40), (u, v) => { const a = u * Math.PI, p = oval(-.335, v * Math.PI * 2, .007 * (1 - Math.cos(a))); return [p[0], p[1], p[2] + .010 * Math.sin(a)]; }, { wrapV: true }), null, [0, 0, 1]));
  add('escuro', grid(n(8), n(40), (u, v) => { const p = oval(-.335, v * Math.PI * 2, .014 + .02 * u); p[2] -= .22 * u; return p; }, { wrapV: true }), { dupla: 1 });
  add('escuro', outward(grid(2, n(40), (u, v) => { const p = oval(-.335, v * Math.PI * 2, .034); return [p[0] * u, lerp(.8875, p[1], u), -.54]; }, { wrapV: true }), null, [0, 0, 1]));
  add('carbono', outward(blade(6, 10, (u, v) => [0, lerp(.818, .957, v), lerp(-.345, -.44, u) - .02 * Math.sin(v * 3.1)], .008)[0], null, [1, 0, 0]), { esp: 1 });
  // suporte lateral do airbox
  add('carbono', outward(sweep([[.085, .74, -.42], [.082, .79, -.39], [.075, .83, -.375]], () => [.05, .016], { n: 8, m: 10 })), { esp: 1 });

  // barbatana
  const fT = pchip([-.95, -1.25, -1.6, -2.0, -2.06], [.915, .902, .868, .805, .775]), fB = z => C.hitTop(z, 0) - .03;
  blade(n(40), n(8), (u, v) => { const z = lerp(-.93, -2.06, u); return [0, lerp(fB(z), Math.max(fT(z), fB(z) + .001), v), z - .03 * v * u]; }, .007).forEach((g, i) => add('paint', outward(g, null, [i ? -1 : 1, 0, 0])));

  // saída de ar quente, escapamento e estrutura de impacto
  add('carbono', outward(grid(6, nv, (u, v) => { const y = C.y0Cover(C.ZT), a = u * Math.PI, ph = lerp(-Math.PI / 2, Math.PI / 2, v), r = C.rayCover(C.ZT, ph, y) - .005 * (1 - Math.cos(a)); return [r * Math.cos(ph), y + r * Math.sin(ph), C.ZT - .006 * Math.sin(a)]; }), null, [0, 0, -1]), { esp: 1 });
  add('escuro', grid(5, nv, (u, v) => { const y = C.y0Cover(C.ZT), ph = lerp(-Math.PI / 2, Math.PI / 2, v), r = (C.rayCover(C.ZT, ph, y) - .01) * (1 - .35 * u); return [r * Math.cos(ph), y + r * Math.sin(ph), C.ZT + .3 * u]; }), { esp: 1, dupla: 1 });
  add('escuro', outward(xf(revolve([[0, 0], [0, .25]], 20), { r: [0, Math.PI / 2, 0], t: [0, .33, C.ZT + .28] }), null, [0, 0, -1]));
  const esc = xf(revolve([[-.35, .052], [0, .058], [.012, .061], [.016, .059], [.012, .055], [-.3, .048]], n(40, 16)), { r: [0, Math.PI / 2, 0], t: [0, .425, -2.20] });
  add('titanioQ', esc, { dupla: 1 });
  add('carbono', outward(sweep([[0, .300, -1.9], [0, .300, -2.2], [0, .305, -2.42]], u => [.075 - .022 * u, .062 - .018 * u], { n: n(16), m: n(20), ref: [0, 1, 0], power: 4 })));

  // ---------- assoalho ----------
  const fo = pchip([1.10, 1.02, .85, .62, .35, -.95, -1.18, -1.34, -1.55, -2.2], [.16, .33, .55, .70, .755, .755, .70, .55, .515, .50]);
  const dif = z => .185 * Math.pow(smooth(-1.35, -2.75, z) * 1.6, 1.0);
  const fy = (x, z, o) => .052 + dif(z) + .016 * smooth(.90, 1, x / o) * smooth(.9, .4, z) * smooth(-1.25, -1.05, z);
  const piso = (h) => grid(n(90), n(22), (u, v) => { const z = lerp(1.10, -2.2, u), o = fo(z), x = o * Math.pow(v, .75); return [x, fy(x, z, o) + h, z]; });
  add('carbono', outward(piso(.007), null, [0, 1, 0]), { esp: 1 }); add('carbonoF', outward(piso(-.007), null, [0, -1, 0]), { esp: 1 });
  add('carbono', outward(grid(n(90), 4, (u, v) => { const z = lerp(1.10, -2.2, u), o = fo(z), a = lerp(-Math.PI / 2, Math.PI / 2, v); return [o + .006 * Math.cos(a), fy(o, z, o) + .007 * Math.sin(a), z]; }), null, [1, 0, 0]), { esp: 1 });
  add('carbono', outward(grid(4, n(22), (u, v) => { const o = fo(-2.2), x = o * v, a = lerp(-Math.PI / 2, Math.PI / 2, u); return [x, fy(x, -2.2, o) + .007 * Math.sin(a), -2.2 - .006 * Math.cos(a)]; }), null, [0, 0, -1]), { esp: 1 });
  add('madeira', xf(rbox(.30, .012, 2.9, 12, 8), { t: [0, .036, -.35] }));
  // aletas do assoalho à frente dos sidepods
  [[.50, .98, .60, .30], [.59, .90, .50, .27], [.675, .80, .34, .235]].forEach(([x, z0, z1, h], i) =>
    blade(n(20), n(12), (u, v) => { const z = lerp(z0, z1, u); return [Math.min(x + .085 * Math.sin(u * 1.5) + .03 * v * v * (1 - u) + .02 * v, .79), lerp(.055, .055 + h * (.55 + .45 * Math.sin(Math.min(u * 2.2, 1.57))) * (1 - .25 * u), v), z - .05 * v * (1 - u)]; }, .006).forEach((g, k) => add('carbono', outward(g, null, [k ? -1 : 1, 0, 0]), { esp: 1 })));
  // aletas da borda do assoalho
  for (let i = 0; i < 5; i++) blade(n(10), 6, (u, v) => { const z = lerp(-.30 - i * .13, -.44 - i * .13, u); return [.70 + .045 * u + .012 * v, lerp(.058, .058 + .034 * Math.sin(1.57 * Math.min(1, u * 2 + .3)), v), z]; }, .004).forEach((g, k) => add('carbono', outward(g, null, [k ? -1 : 1, 0, 0]), { esp: 1 }));
  // paredes e separadores do difusor
  [.50, .36, .235, .115].forEach((x, i) => blade(n(16), 8, (u, v) => { const z = lerp(-1.45 - .05 * i, -2.20 - .05 * v, u); return [x * lerp(.93, 1, u), lerp((i ? .06 : .05) + (i ? .05 : .035) * u * u, .05 + dif(Math.max(z, -2.2)), v), z]; }, .006).forEach((g, k) => add('carbono', outward(g, null, [k ? -1 : 1, 0, 0]), { esp: 1 })));

  // ---------- retrovisores ----------
  const mir = (u, v) => { const a = v * Math.PI * 2, k = Math.sin(Math.min(1, u * 1.35 + .02) * Math.PI / 2) ** .7, c = Math.cos(a), s = Math.sin(a), p = 2 / 4.2; return [.60 + Math.sign(c) * Math.abs(c) ** p * .100 * lerp(.72, 1, k) * (.25 + .75 * k), .722 + Math.sign(s) * Math.abs(s) ** p * .033 * k + .010 * (c), .485 - .135 * u]; };
  add('paint', outward(grid(n(16), n(32), mir, { wrapV: true })), { esp: 1, cor: 'base' });
  add('escuro', outward(grid(2, n(32), (u, v) => { const p = mir(1, v), k = 1 - .1 * u; return [lerp(.60, p[0], k), lerp(.722, p[1], k), .35 + .01 * u]; }, { wrapV: true }), null, [0, 0, -1]), { esp: 1 });
  add('espelho', outward(grid(3, n(32), (u, v) => { const p = mir(1, v), k = .9 * u; return [lerp(.60, p[0], k), lerp(.722, p[1], k), .358]; }, { wrapV: true }), null, [0, 0, -1]), { esp: 1 });
  add('carbono', outward(sweep([[.315, .625, .40], [.40, .672, .41], [.505, .708, .42]], () => [.030, .0055], { n: n(12), m: 10 })), { esp: 1 });

  // ---------- câmera, antenas, pitot, luz de chuva ----------
  add('camera', outward(sweep([[-.062, 1.022, -.58], [0, 1.026, -.58], [.062, 1.022, -.58]], u => [.040, .017], { n: n(16), m: n(16), power: 3 })));
  add('carbono', outward(sweep([[0, .93, -.60], [0, 1.02, -.58]], () => [.034, .009], { n: 6, m: 12 })));
  add('vidroPreto', outward(xf(rbox(.022, .018, .006, 4, 8), { t: [.045, 1.022, -.541] })), { esp: 1 });
  [[1.42, .05], [1.30, 0], [-.92, .02]].forEach(([z, x], i) => { const y = C.hitTop(z, x) + (i == 2 ? .03 : 0); add('escuro', outward(sweep([[x, y - .005, z], [x, y + .055, z - .025]], u => [.011 * (1 - .5 * u), .0028], { n: 5, m: 8 }))); });
  add('aco', outward(sweep([[0, C.hitTop(1.86, 0) - .01, 1.86], [0, C.hitTop(1.86, 0) + .075, 1.875], [0, C.hitTop(1.86, 0) + .085, 1.90], [0, C.hitTop(1.86, 0) + .085, 1.965]], u => [.0045, .0045], { n: n(16), m: 8, ref: [1, 0, 0] })));
  add('escuro', outward(xf(rbox(.074, .090, .03, 5, 12), { t: [0, .305, -2.425] })));
  for (let i = 0; i < 5; i++) for (let j = 0; j < 3; j++) add('luz', outward(xf(rbox(.016, .0115, .006, 4, 6), { t: [(j - 1) * .020, .275 + i * .0150, -2.441] })));

  // parafusos e fechos rápidos
  const fixo = [[.9, .50], [.72, .52], [1.55, .42], [2.12, .36], [-.7, .60], [-1.05, .60], [-1.42, .52], [-1.75, .44], [-1.15, .30], [.12, .42]];
  for (const [z, y] of fixo) { const x = C.hitSide(z, y); if (x < .03) continue; const dx = (C.hitSide(z, y + .01) - C.hitSide(z, y - .01)) / .02, dz = (C.hitSide(z + .01, y) - C.hitSide(z - .01, y)) / .02;
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(1, 0, 0), new THREE.Vector3(1, -dx, -dz).normalize()); const g = outward(revolve(fillet([[0, .0085], [.0016, .0085, .001], [.0016, .004], [.0006, .0035], [.0006, 0]], 2), 12), null, [1, 0, 0]); g.applyQuaternion(q); g.translate(x, y, z); add('titanio', g, { esp: 1 }); }
}

export function halo(add, D) {
  const n = (x, m = 4) => Math.max(m, Math.round(x * D));
  add('carbono', outward(sweep([[.302, .635, -.50], [.303, .735, -.40], [.292, .822, -.26], [.268, .876, -.04], [.225, .892, .18], [.150, .884, .37], [.06, .874, .468], [0, .872, .482]], u => [.031 - .006 * u, .0215], { n: n(60), m: n(18), ref: [0, 1, .001], power: 2.3 })), { esp: 1 });
  add('carbono', outward(sweep([[0, .878, .490], [0, .80, .535], [0, .71, .585], [0, .625, .660]], u => [.026 + .026 * u * u, .0085 + .003 * u], { n: n(20), m: n(16), ref: [0, 0, 1] })));
  // aletas sobre o halo
  add('carbono', outward(sweep([[.262, .908, -.02], [.235, .922, .14], [.175, .916, .30]], u => [.012 * Math.sin(Math.PI * clamp(u * .9 + .05)), .0025], { n: n(16), m: 8, ref: [0, 1, 0] })), { esp: 1 });
}

export function piloto(add, D) {
  const n = (x, m = 4) => Math.max(m, Math.round(x * D)), cy = .765, cz = -.165;
  const H = (a, b, k = 1) => { // capacete: a latitude, b longitude (0 = frente)
    const c = Math.cos(a), s = Math.sin(a); let x = .121 * c * Math.sin(b), y = .128 * s, z = .145 * c * Math.cos(b);
    const fr = Math.max(0, Math.cos(b)); if (s < 0) { z *= 1 + .16 * fr * smooth(0, -.6, s); y *= 1.12; } // queixeira
    z -= .016 * smooth(.1, 1, s); return [x * k, cy + y * k, cz + z * k];
  };
  add('capacete', outward(grid(n(44), n(64), (u, v) => { const a = lerp(-1.12, Math.PI / 2, u), b = (v - .5) * Math.PI * 2, p = H(a, b); p.push(v, clamp((a + 1.2) / 2.8)); return p; }, { wrapV: true })), { uv: 1 });
  add('viseira', outward(grid(n(14), n(36), (u, v) => { const b = lerp(-1.32, 1.32, v), h = Math.pow(Math.cos(b / 1.32 * 1.35), .35), a = lerp(.02 - .20 * h, .02 + .36 * h, u); return H(a, b, 1.022); }), [0, cy, cz]));
  for (const s of [-1, 1]) add('escuro', outward(sweep([-1, -.6, -.2, .2, .6, 1].map(t => { const b = t * 1.32, h = Math.pow(Math.cos(b / 1.32 * 1.35), .35); return H(.02 + (s > 0 ? .37 : -.21) * h, b, 1.012); }), () => [.004, .0045], { n: n(30), m: 8, ref: [0, 1, 0] })));
  for (const s of [-1, 1]) add('titanio', outward(xf(revolve(fillet([[-.004, .016], [.007, .016, .003], [.007, .0]], 3), 20), { r: [0, s > 0 ? 0 : Math.PI, 0], t: [s * .1195, cy + .008, cz + .012] })));
  add('carbono', outward(grid(4, n(20), (u, v) => { const b = (v - .5) * 1.2, p = H(1.25 - .16 * u, b, 1 + .05 * u); return p; }), [0, cy, cz]), { dupla: 1 });
  // tronco, HANS, cintos
  add('macacao', outward(xf(rbox(.42, .30, .26, 3, n(20)), { t: [0, .50, -.20], r: [-.18, 0, 0] })));
  add('carbono', outward(sweep([[.075, .60, -.06], [.088, .628, -.14], [.090, .655, -.235], [.055, .672, -.29], [0, .676, -.302]], () => [.016, .024], { n: n(20), m: 10, ref: [0, 1, 0], power: 3 })), { esp: 1 });
  add('cinto', outward(sweep([[.060, .46, -.02], [.074, .60, -.052], [.080, .640, -.12], [.082, .66, -.24]], () => [.003, .022], { n: n(16), m: 8, ref: [0, 1, .3], power: 6 })), { esp: 1 });
  // braços e luvas
  add('macacao', outward(sweep([[.185, .575, -.17], [.205, .53, -.03], [.185, .52, .12], [.135, .55, .235]], u => [.048 - .014 * u, .050 - .016 * u], { n: n(20), m: n(14) })), { esp: 1 });
  add('luva', outward(xf(rbox(.052, .085, .072, 2.6, n(14)), { t: [.128, .572, .262], r: [.35, 0, -.12] })), { esp: 1 });
  // volante
  const V = { t: [0, .575, .285], r: [-.30, 0, 0] };
  add('carbono', outward(xf(rbox(.205, .125, .022, 5, n(20)), V)));
  add('luva', outward(xf(rbox(.034, .125, .034, 3, 12), { t: [.128, .575, .285], r: [-.30, 0, -.10] })), { esp: 1 });
  const tela = xf(grid(1, 1, (u, v) => [lerp(-.052, .052, v), lerp(-.030, .034, u), -.0125, 1 - v, u]), { ...V }); add('tela', outward(tela, null, [0, .3, -1]), { uv: 1 });
  const bt = ['#e23b2e', '#f2c230', '#2f9e5b', '#e8e2d4', '#2b6fd6', '#e8772e'];
  for (const s of [-1, 1]) for (let i = 0; i < 4; i++) add(i % 2 ? 'botaoA' : 'botaoB', outward(xf(revolve(fillet([[0, .0072], [.007, .0065, .002], [.007, 0]], 2), 12), { r: [0, Math.PI / 2, 0], t: [s * (.066 + .017 * (i % 2)), .545 + i * .021, .268 + i * .0065] })));
}

const flapsF = (x) => { // geometria da asa dianteira por envergadura x
  const s = clamp((x - .0) / .86), w = smooth(.10, .34, x), o = smooth(.45, .86, x);
  const m = { x, z: 2.735 - .185 * Math.pow(s, 1.7), y: .108 - .030 * w + .012 * o, c: .235 - .035 * o + .02 * (1 - w), a: rad(4 + 7 * w - 2 * o), t: .085, m: -.055 };
  let t = teOf(m); const f1 = { x, z: t.z + .018, y: t.y + .013, c: .135 - .02 * o, a: rad(20 + 6 * w - 5 * o), t: .085, m: -.075 };
  t = teOf(f1); const f2 = { x, z: t.z + .015, y: t.y + .012, c: (.125 - .035 * o) * (.62 + .38 * smooth(.16, .40, x)), a: rad(36 + 6 * w - 9 * o), t: .085, m: -.085 };
  return [m, f1, f2];
};
export const pivoFlapF = () => { const q = flapsF(.5)[1]; return [0, q.y + .01, q.z - .02]; };

export function asaDianteira(add, addFlap, D) {
  const n = (x, m = 4) => Math.max(m, Math.round(x * D)), P = n(36, 16);
  add('carbono', outward(wing(n(40), P, t => flapsF(.862 * t)[0], { cap: false })), { esp: 1 });
  addFlap('paint', outward(wing(n(30), P, t => flapsF(lerp(.155, .855, t))[1])), { esp: 1, cor: 'base' });
  addFlap('paint', outward(wing(n(30), P, t => flapsF(lerp(.165, .855, t))[2])), { esp: 1, cor: 'faixa' });
  // placas laterais
  const top = pchip([2.70, 2.62, 2.45, 2.25, 2.17], [.105, .175, .262, .300, .285]);
  blade(n(26), n(14), (u, v) => { const z = lerp(2.70, 2.17, u); return [.868 + .030 * smooth(.35, 1, u) * (1 - .4 * v) + .012 * Math.sin(v * 3.1), lerp(.046, top(z), v), z - .02 * v]; }, .009).forEach((g, k) => add('paint', outward(g, null, [k ? -1 : 1, 0, 0]), { esp: 1 }));
  blade(n(22), 8, (u, v) => { const z = lerp(2.60, 2.18, u), k = Math.sin(u * 1.57); return [lerp(.80, .872 + .076 * k, v), .052 + .020 * Math.sin(v * 3.1) * (1 - .4 * u), z]; }, .007, [0, 1, 0]).forEach((g, k) => add('carbono', outward(g, null, [0, k ? -1 : 1, 0]), { esp: 1 }));
  blade(n(16), 8, (u, v) => { const z = lerp(2.46, 2.22, u); return [lerp(.882, .945, v), .185 + .050 * u + .012 * v, z - .02 * v]; }, .006, [0, 1, 0]).forEach((g, k) => add('carbono', outward(g, null, [0, k ? -1 : 1, 0]), { esp: 1 }));
  // suportes do bico e separadores de fenda
  blade(n(12), 8, (u, v) => { const z = lerp(2.66, 2.50, u) - .02 * v; return [.062 + .012 * v, lerp(flapsF(.06)[0].y + .004 + .012 * u, .205 + .02 * u, v), z]; }, .012).forEach((g, k) => add('carbono', outward(g, null, [k ? -1 : 1, 0, 0]), { esp: 1 }));
  [.30, .50, .70].forEach(x => { const [m, f1, f2] = flapsF(x), a = teOf(m), b = teOf(f1);
    add('aco', outward(sweep([[x, a.y - .004, a.z + .05], [x, f1.y - .012, f1.z - .03]], () => [.012, .0022], { n: 5, m: 8 })), { esp: 1 });
    addFlap('aco', outward(sweep([[x, b.y - .006, b.z + .045], [x, f2.y - .010, f2.z - .03]], () => [.012, .0022], { n: 5, m: 8 })), { esp: 1 }); });
}

const LW = .505;
const asaT = (x) => { const s = Math.abs(x) / LW, k = Math.pow(s, 4);
  const m = { x, z: -2.13 - .012 * k, y: .728 + .014 * k, c: .225, a: rad(11), t: .10, m: -.075 }; let t = teOf(m);
  const f1 = { x, z: t.z + .018, y: t.y + .014, c: .135, a: rad(33), t: .085, m: -.08 }; t = teOf(f1);
  const f2 = { x, z: t.z + .014, y: t.y + .010, c: .088, a: rad(52), t: .085, m: -.08 }; return [m, f1, f2]; };
export const pivoFlapT = () => { const q = teOf(asaT(0)[2]); return [0, q.y, q.z]; };

export function asaTraseira(add, addFlap, D) {
  const n = (x, m = 4) => Math.max(m, Math.round(x * D)), P = n(40, 16);
  add('carbono', outward(wing(n(24), P, t => asaT(lerp(-LW, LW, t))[0])));
  addFlap('paint', outward(wing(n(24), P, t => asaT(lerp(-LW + .006, LW - .006, t))[1])), { cor: 'base' });
  addFlap('paint', outward(wing(n(24), P, t => asaT(lerp(-LW + .006, LW - .006, t))[2])), { cor: 'faixa' });
  const tp = pchip([0, .10, .22, .8, .93, 1], [.795, .885, .905, .908, .900, .868]), bt = pchip([0, .35, .55, .8, 1], [.50, .44, .355, .33, .345]);
  blade(n(30), n(26), (u, v) => [LW + .004 - .055 * smooth(.45, 0, v) + .012 * Math.sin(v * 3.1), lerp(bt(u), tp(u), v), lerp(-2.02, -2.50, u) - .03 * v], .010).forEach((g, k) => add('paint', outward(g, null, [k ? -1 : 1, 0, 0]), { esp: 1 }));
  // placa inferior que liga ao difusor
  blade(n(16), n(10), (u, v) => [lerp(.49, .462, v), lerp(.12 + .11 * u, .37 - .02 * u, v), lerp(-2.08, -2.36, u) - .06 * v], .008).forEach((g, k) => add('carbono', outward(g, null, [k ? -1 : 1, 0, 0]), { esp: 1 }));
  // suportes tipo pescoço de cisne
  add('carbono', outward(sweep([[.055, .33, -2.05], [.055, .50, -2.03], [.055, .68, -2.045], [.055, .775, -2.10], [.055, .782, -2.17], [.055, .755, -2.215]], u => [.046 - .018 * u, .0065], { n: n(36), m: n(12) })), { esp: 1 });
  // atuador da asa móvel
  add('carbono', outward(sweep([[0, .775, -2.09], [0, .815, -2.20], [0, .850, -2.33], [0, .862, -2.40]], u => [.017 - .004 * u, .013], { n: n(16), m: 12, power: 3 })));
  addFlap('aco', outward(sweep([[0, .845, -2.36], [0, .868, -2.425]], () => [.006, .006], { n: 4, m: 8, ref: [1, 0, 0] })));
  // luzes verticais nas placas
  for (let i = 0; i < 9; i++) add('luz', outward(xf(rbox(.007, .020, .005, 4, 6), { t: [LW + .009, .56 + i * .029, -2.519 - .001 * i] })), { esp: 1 });
}

export function suspensao(add, D) {
  const n = (x, m = 4) => Math.max(m, Math.round(x * D));
  const barra = (a, b, c = .036, t = .0085, mat = 'carbono') => { const L = p => [lerp(a[0], b[0], p), lerp(a[1], b[1], p), lerp(a[2], b[2], p)];
    add(mat, outward(sweep([a, L(.33), L(.67), b], u => { const f = smooth(.90, 1, u) + .5 * smooth(.05, 0, u); return [c * (1 + .35 * f), t * (1 + 1.1 * f)]; }, { n: n(22), m: n(14), power: 2.0 })), { esp: 1 }); };
  const F = C.EIXO_F, T = C.EIXO_T;
  barra([.690, .478, F - .01], [.130, .455, F + .20]); barra([.690, .478, F - .03], [.150, .520, F - .33]);
  barra([.690, .205, F + .01], [.112, .235, F + .24]); barra([.690, .205, F - .01], [.175, .262, F - .36]);
  barra([.665, .235, F + .005], [.150, .490, F - .10], .026, .0095);
  barra([.685, .425, F + .125], [.118, .405, F + .255], .026, .0075);
  barra([.560, .488, T + .02], [.125, .455, T + .40]); barra([.560, .488, T - .01], [.095, .450, T - .30]);
  barra([.560, .215, T + .02], [.170, .215, T + .42]); barra([.560, .215, T - .02], [.085, .235, T - .32]);
  barra([.545, .255, T + .05], [.140, .470, T + .20], .024, .0095);
  barra([.555, .285, T - .12], [.090, .290, T - .30], .024, .0075);
  add('carbono', outward(sweep([[.56, .355, T], [.30, .345, T], [.08, .335, T]], () => [.034, .026], { n: n(12), m: n(14) })), { esp: 1 });
  // tambores e dutos de freio (fixos ao montante)
}

// ---------- roda ----------  (face externa em +X, centro na origem)
export function roda(add, addFixo, D, tras) {
  const n = (x, m = 4) => Math.max(m, Math.round(x * D));
  const R = tras ? .355 : .3525, W = tras ? .375 : .28, w = W / 2, rb = .2335, seg = n(112, 40);
  // perfil do pneu: talão -> flanco -> ombro -> banda
  const half = [[w - .030, rb - .004], [w - .016, rb + .001], [w - .008, rb + .010], [w - .0035, rb + .026], [w - .0005, rb + .047], [w, rb + .062], [w - .002, rb + .080], [w - .0075, R - .024], [w - .016, R - .0125], [w - .029, R - .0052], [w - .048, R - .0016], [w - .075, R - .0003], [0, R]];
  const pr = []; const f = pchip(half.map((_, i) => i), half.map(p => p[0])), g = pchip(half.map((_, i) => i), half.map(p => p[1]));
  const K = n(34, 16); for (let i = 0; i <= K; i++) { const t = (half.length - 1) * i / K; pr.push([f(t), g(t)]); }
  const eF = pr.findIndex(p => p[1] >= R - .009); // emenda flanco/banda (linha duplicada para trocar o UV)
  const L1 = [...pr.slice(0, eF), pr[eF - 1], ...pr.slice(eF)], full = [...L1, ...L1.slice(0, -1).reverse().map(p => [-p[0], p[1]])], tot = full.length - 1;
  const PN = outward(revolve(full, seg, { uv: (i, v) => { const [x, r] = full[i], fl = i < eF || i > tot - eF; return [x > 0 || !fl ? -v : v, fl ? lerp(.02, .48, clamp((r - rb) / (R - .009 - rb))) : lerp(.52, .98, x / W + .5)]; } })); add('pneu', PN, { uv: 1 });
  { const g = PN, q = g.attributes.normal, k = seg + 1; for (const i of [eF - 1, tot - eF]) for (let j = 0; j <= seg; j++) { const a = i * k + j, b = a + k, v = [0, 1, 2].map(c => q.array[a * 3 + c] + q.array[b * 3 + c]), l = Math.hypot(...v); for (let c = 0; c < 3; c++) q.array[a * 3 + c] = q.array[b * 3 + c] = v[c] / l; } }
  // aro
  const rr = .2286, wi = w - .006;
  const aro = fillet([[wi - .010, rr - .016], [wi - .003, rr - .010, .003], [wi - .001, rr + .006, .004], [wi - .009, rr + .0085, .003], [wi - .016, rr - .001], [wi - .030, rr - .013, .01], [wi - .060, rr - .022, .01], [-wi + .05, rr - .022, .01], [-wi + .012, rr - .008], [-wi, rr + .004]], 3);
  add('aro', revolve(aro, seg), { dupla: 1 });
  add('aroFio', outward(revolve(fillet([[wi - .0102, rr - .0168], [wi - .0022, rr - .0105, .002], [wi - .0002, rr - .004]], 3), seg), null, [1, 0, 0]));
  // raios em Y
  const face = wi - (tras ? .075 : .040), nr = 9;
  const bracos = (a0, r0, r1, x0, x1, da, larg, esp) => outward(grid(n(12), n(12), (u, v) => {
    const r = lerp(r0, r1, u), a = a0 + da * smooth(0, 1, u), x = lerp(x0, x1, Math.pow(u, 1.6)) , b = v * Math.PI * 2, c = Math.cos(b), s = Math.sin(b), q = 2 / 3.4;
    const lw = Math.sign(c) * Math.abs(c) ** q * lerp(larg[0], larg[1], u) , lx = Math.sign(s) * Math.abs(s) ** q * lerp(esp[0], esp[1], u);
    const y = r * Math.cos(a) - lw * Math.sin(a), z = r * Math.sin(a) + lw * Math.cos(a); return [x + lx, y, z]; }, { wrapV: true }));
  for (let i = 0; i < nr; i++) { const a = i / nr * Math.PI * 2, st = Math.PI / nr;
    for (const s of [-1, 1]) add('aro', bracos(a + s * .055, .050, rr - .018, face - .012, wi - .040, s * (st * .5 - .055), [.0125, .0088], [.018, .011])); }
  add('aro', outward(revolve(fillet([[face - .05, .066], [face + .004, .066, .008], [face + .010, .050, .006], [face + .002, .040]], 4), n(48, 20)), null, [1, 0, 0]), { dupla: 1 });
  // porca central
  add('porca', outward(revolve(fillet([[face - .02, .040], [face + .026, .038, .005], [face + .034, .028, .004], [face + .034, .019], [face + .004, .017], [face + .004, 0]], 3), 6 * 6), null, [1, 0, 0]));
  for (let i = 0; i < 6; i++) { const a = i / 6 * Math.PI * 2; add('porca', outward(xf(rbox(.03, .012, .012, 5, 6), { t: [face + .013, .039 * Math.cos(a), .039 * Math.sin(a)], r: [a, 0, 0] }))); }
  // disco de freio (gira junto)
  const rd = tras ? .140 : .1625, xd = tras ? face - .11 : face - .105;
  add('disco', outward(revolve(fillet([[xd - .016, .085], [xd - .016, rd, .002], [xd + .016, rd, .002], [xd + .016, .085], [xd - .016, .085]], 2), n(96, 32))));
  if (D >= .8) for (let k = 0; k < 3; k++) for (let i = 0; i < 72; i++) { const a = (i + k * .5) / 72 * Math.PI * 2; add('furo', outward(xf(revolve([[0, .0021], [.0005, 0]], 6), { r: [0, 0, Math.PI / 2] , t: [0, 0, 0] })).rotateX(0).applyMatrix4(new THREE.Matrix4().makeRotationX(a).multiply(new THREE.Matrix4().makeTranslation(xd + (k - 1) * .0095, rd + .0002, 0)))); }
  add('titanio', outward(revolve([[xd + .012, .088], [xd + .03, .070], [face - .05, .060]], n(48, 16))), { dupla: 1 });
  // parte fixa: pinça, tambor, duto, aletas
  const cali = outward(grid(n(16), n(16), (u, v) => { const a = lerp(-.55, .55, u), b = v * Math.PI * 2, c = Math.cos(b), s = Math.sin(b), q = 2 / 5, e = Math.pow(Math.max(0, Math.sin(clamp(u, .001, .999) * Math.PI)), .25); const r = rd - .012 + Math.sign(c) * Math.abs(c) ** q * .034 * (.6 + .4 * e), x = xd + Math.sign(s) * Math.abs(s) ** q * .046 * (.7 + .3 * e); return [x, r * Math.cos(a), r * Math.sin(a)]; }, { wrapV: true }));
  cali.rotateX(-Math.PI / 2 + (tras ? .2 : -.25)); addFixo('pinca', cali);
  const xi = -w + .004, ro = .204;
  addFixo('carbono', outward(revolve(fillet([[xd - .02, .170], [face - .050, .170, .003], [face - .050, ro, .010], [xi - .012, ro, .012], [xi - .030, ro - .03, .02], [xi - .032, .05]], 4), n(64, 24)), [xd, 0, 0]), { dupla: 1 });
  addFixo('carbono', outward(grid(n(16), n(20), (u, v) => { const b = v * Math.PI * 2, c = Math.cos(b), s = Math.sin(b), q = 2 / 4; return [xi - .046 + Math.sign(c) * Math.abs(c) ** q * .030 * (.75 + .25 * u) + .012 * (1 - u), .02 + Math.sign(s) * Math.abs(s) ** q * lerp(.125, .10, 1 - u), lerp(-.02, .19 - .02 * s, u)]; }, { wrapV: true })), { dupla: 1 });
  addFixo('escuro', outward(grid(2, n(20), (u, v) => { const b = v * Math.PI * 2, c = Math.cos(b), s = Math.sin(b), q = 2 / 4, k = .95 * u; return [xi - .046 + Math.sign(c) * Math.abs(c) ** q * .029 * k, .02 + Math.sign(s) * Math.abs(s) ** q * .124 * k, .12]; }, { wrapV: true }), null, [0, 0, 1]));
  for (let i = 0; i < 3; i++) blade(8, 6, (u, v) => [xi - .032 - .055 * v, .115 - i * .085 + .03 * u, lerp(-.03, -.17, u) + .02 * v], .004, [0, 1, 0]).forEach((g, k) => addFixo('carbono', outward(g, null, [0, k ? -1 : 1, 0])));
}
