// pinturas.js: texturas desenhadas em canvas (pintura, adesivos, pneu, capacete, volante)
import * as THREE from 'three';
import { UVZ, UVY } from './montar.js';

// Equipe, número e patrocinadores fictícios. Troque aqui para criar outras equipes.
export const PINTURAS = {
  cobre: { base: '#a8380c', base2: '#5d1604', faixa: '#efe6d3', fio: '#120c0a', num: '#efe6d3', numCont: '#120c0a', texto: '#efe6d3', textoFaixa: '#2a0f07', metal: .62, capacete: ['#efe6d3', '#a8380c', '#14100e'], fioRoda: '#d9662b', porcaE: '#c9361f', porcaD: '#2458b8' },
  mangue: { base: '#05483f', base2: '#02201f', faixa: '#e9d9b0', fio: '#06100e', num: '#e9d9b0', numCont: '#06100e', texto: '#e9d9b0', textoFaixa: '#06332c', metal: .62, capacete: ['#e9d9b0', '#0a6a5c', '#0c1513'], fioRoda: '#d9b45a', porcaE: '#c9361f', porcaD: '#2458b8' },
  salina: { base: '#dcd9cf', base2: '#a9aaa6', faixa: '#c22a1c', fio: '#14161a', num: '#c22a1c', numCont: '#f4f2ea', texto: '#17191d', textoFaixa: '#f4f2ea', metal: .18, capacete: ['#c22a1c', '#f0ede4', '#17191d'], fioRoda: '#c22a1c', porcaE: '#c9361f', porcaD: '#2458b8' },
  asfalto: { base: '#23272c', base2: '#0d0f12', faixa: '#d8e23a', fio: '#0a0b0d', num: '#d8e23a', numCont: '#0a0b0d', texto: '#e8e9e4', textoFaixa: '#15181b', metal: .7, capacete: ['#d8e23a', '#2a2f35', '#0f1113'], fioRoda: '#d8e23a', porcaE: '#c9361f', porcaD: '#2458b8' },
};
export const FONTE = "'Saira Extra Condensed', 'Arial Narrow', sans-serif";
const cv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const tex = (c, srgb = true, an = 8) => { const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = an; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };

export function texPintura(p, W = 4096) {
  const H = W / 4, [c, g] = cv(W, H), [m, k] = cv(W / 2, H / 2);
  const X = z => (z - UVZ[0]) / UVZ[1] * W, Y = y => H - y / UVY[1] * H, mm = W / UVZ[1] / 1000;
  const pol = (q, ctx = g) => { ctx.beginPath(); q.forEach(([z, y], i) => i ? ctx.lineTo(X(z), Y(y)) : ctx.moveTo(X(z), Y(y))); ctx.closePath(); };
  const gr = g.createLinearGradient(0, Y(.95), 0, Y(.12)); gr.addColorStop(0, p.base); gr.addColorStop(.55, p.base); gr.addColorStop(1, p.base2);
  g.fillStyle = gr; g.fillRect(0, 0, W, H);
  const metal = (v, r) => `rgb(0,${Math.round(r * 255)},${Math.round(v * 255)})`;
  k.fillStyle = metal(p.metal, .36); k.fillRect(0, 0, W, H); k.save(); k.scale(.5, .5);
  const faixa = (q, cor = p.faixa, mt = .05) => { pol(q); g.fillStyle = cor; g.fill(); pol(q, k); k.fillStyle = metal(mt, .34); k.fill(); };
  // lança clara: nasce fina no cockpit e abre na ponta do bico
  faixa([[3, .9], [3, .1], [2.50, .1], [2.18, .420], [1.50, .492], [.62, .565], [1.45, .552], [2.02, .9]]);
  // três lâminas inclinadas na cobertura do motor
  const pe = z => .555 - .13 * Math.max(0, -z - .9), lam = (z, w) => { const b = q => { const zz = q - .62 * (1.1 - .52) / .9; return [zz, pe(zz)]; }; return [[z, 1.1], [z - w, 1.1], b(z - w), b(z)]; };
  faixa(lam(-.86, .17)); faixa(lam(-1.09, .085)); faixa(lam(-1.225, .035));
  // asas: cantos em contraste
  faixa([[-2.75, 1.1], [-2.43, 1.1], [-2.30, .30], [-2.75, .30]]);
  // amostras de cor lisa (canto superior direito)
  g.fillStyle = p.base; g.fillRect(W * .94, 0, W * .03, H * .08); g.fillStyle = p.faixa; g.fillRect(W * .97, 0, W * .03, H * .08); k.fillStyle = metal(p.metal, .36); k.fillRect(W * .94, 0, W * .03, H * .08); k.fillStyle = metal(.05, .34); k.fillRect(W * .97, 0, W * .03, H * .08);
  // fios escuros
  g.strokeStyle = p.fio; g.lineWidth = 7 * mm; g.beginPath(); [[2.50, .1], [2.18, .420], [1.50, .492], [.62, .565]].forEach(([z, y], i) => i ? g.lineTo(X(z + .012), Y(y - .010)) : g.moveTo(X(z), Y(y))); g.stroke();
  // carbono aparente embaixo (alfa 0 = o material mostra a trama)
  const carb = [[1.62, 0], [1.30, .262], [.70, .232], [.40, .372], [-.10, .300], [-.95, .205], [-1.50, .235], [-1.86, .400], [-2.13, .470], [-2.13, 0]];
  g.save(); g.globalCompositeOperation = 'destination-out'; pol(carb); g.fill(); g.restore();
  g.strokeStyle = p.faixa; g.lineWidth = 5 * mm; g.beginPath(); carb.slice(1, 9).forEach(([z, y], i) => i ? g.lineTo(X(z), Y(y + .006)) : g.moveTo(X(z), Y(y + .006))); g.stroke();
  pol(carb, k); k.fillStyle = metal(0, .5); k.fill();
  // emendas dos painéis
  const linha = (q, w = 2.6) => { for (const [o, cor, lw] of [[1.6, 'rgba(255,255,255,.16)', 1.6], [0, 'rgba(4,3,3,.88)', w]]) { g.strokeStyle = cor; g.lineWidth = lw * mm; g.lineJoin = 'round'; g.beginPath(); q.forEach(([z, y], i) => i ? g.lineTo(X(z) + o * mm, Y(y) + o * mm) : g.moveTo(X(z) + o * mm, Y(y) + o * mm)); g.stroke(); } };
  linha([[2.18, .12], [2.18, .6]]); linha([[.80, .1], [.80, .66]]); 
  linha([[-.50, .05], [-.50, .97]]); linha([[-.86, .551], [-1.12, .524], [-1.40, .487], [-1.62, .466], [-1.78, .45]]); 
  linha([[-1.78, .1], [-1.78, .62]]); linha([[1.48, .2], [1.48, .56], [1.30, .57], [1.30, .2]], 2);
  // grelhas de refrigeração no sidepod
  for (let i = 0; i < 9; i++) { const z = -.56 - i * .048; g.strokeStyle = 'rgba(3,3,3,.93)'; g.lineWidth = 15 * mm; g.lineCap = 'round'; g.beginPath(); g.moveTo(X(z), Y(.455 - i * .008)); g.lineTo(X(z - .022), Y(.395 - i * .008)); g.stroke(); g.strokeStyle = 'rgba(255,255,255,.22)'; g.lineWidth = 2 * mm; g.beginPath(); g.moveTo(X(z) - 8 * mm, Y(.455 - i * .008)); g.lineTo(X(z - .022) - 8 * mm, Y(.395 - i * .008)); g.stroke(); }
  k.restore();
  const t = tex(c); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; const r = tex(m, false); r.wrapS = r.wrapT = THREE.ClampToEdgeWrapping;
  return { map: t, orm: r };
}

// Atlas de adesivos: cada item vira um retângulo projetado sobre a carroceria
export function texAdesivos(p, numero = '71', S = 2048) {
  const [c, g] = cv(S, S), at = {}; const e = S / 2048; g.textBaseline = 'middle'; g.textAlign = 'center';
  const it = (nome, x, y, w, h, f) => { at[nome] = [x / 2048, 1 - (y + h) / 2048, (x + w) / 2048, 1 - y / 2048]; g.save(); g.scale(e, e); g.translate(x + w / 2, y + h / 2); f(w, h); g.restore(); };
  const T = (s, px, cor, peso = 800, esp = 0, it = false) => { g.font = `${it ? 'italic ' : ''}${peso} ${px}px ${FONTE}`; g.letterSpacing = esp + 'px'; g.fillStyle = cor; g.fillText(s, esp / 2, px * .05); };
  const N = (w, h, k = 1) => { g.transform(1, 0, -.16, 1, 0, 0); g.font = `900 ${h * 1.12 * k}px ${FONTE}`; g.lineJoin = 'round'; g.lineWidth = h * .085; g.strokeStyle = p.numCont; g.strokeText(numero, 0, h * .06); g.fillStyle = p.num; g.fillText(numero, 0, h * .06); };
  it('num', 0, 0, 760, 620, N);
  it('numBico', 800, 0, 520, 420, (w, h) => { g.font = `900 ${h * 1.1}px ${FONTE}`; g.fillStyle = p.fio; g.fillText(numero, 0, h * .06); });
  it('sertao', 0, 660, 1380, 260, (w, h) => { g.translate(0, 26); T('SERTÃO', 222, p.texto, 900, 34); });
  it('sertaoEsc', 0, 940, 1380, 260, (w, h) => { g.translate(0, 26); T('SERTÃO', 222, p.textoFaixa, 900, 34); });
  it('itape', 0, 1230, 900, 190, () => { g.fillStyle = p.texto; g.beginPath(); g.moveTo(-420, 60); g.lineTo(-352, -62); g.lineTo(-284, 60); g.lineTo(-320, 60); g.lineTo(-352, 2); g.lineTo(-384, 60); g.fill(); g.translate(75, 0); T('Itapê Energia', 150, p.texto, 700); });
  it('cacau', 940, 1230, 640, 190, () => { g.strokeStyle = p.texto; g.lineWidth = 12; for (const a of [-.55, 0, .55]) { g.beginPath(); g.ellipse(-235, 0, 34 * Math.abs(Math.cos(a * 2.2)) + 6, 66, 0, 0, 7); g.stroke(); } g.translate(55, 0); T('cacau do sul', 118, p.texto, 600); });
  it('vento', 0, 1450, 900, 170, () => { T('VENTO LESTE', 168, p.texto, 500, 8); });
  it('jequi', 940, 1450, 640, 170, () => { g.fillStyle = p.texto; g.fillRect(-300, -72, 600, 144); T('JEQUIÉ AÇO', 134, p.base, 800, 2); });
  it('tropico', 0, 1650, 760, 170, () => { T('TRÓPICO', 170, p.texto, 800, 10, true); });
  it('equipe', 800, 440, 1200, 150, () => { T('sertão grande prêmio  sg26', 118, p.texto, 500, 4); });
  it('seta', 1640, 1230, 180, 180, (w, h) => { g.fillStyle = '#d8241c'; g.beginPath(); g.moveTo(-70, 56); g.lineTo(0, -66); g.lineTo(70, 56); g.fill(); T('E', 78, '#fff', 800); });
  it('bandeira', 1640, 1450, 240, 170, (w, h) => { g.fillStyle = '#0c8a43'; g.fillRect(-w / 2, -h / 2, w, h); g.fillStyle = '#f5cf1b'; g.beginPath(); g.moveTo(-w * .42, 0); g.lineTo(0, -h * .39); g.lineTo(w * .42, 0); g.lineTo(0, h * .39); g.fill(); g.fillStyle = '#12327f'; g.beginPath(); g.arc(0, 0, h * .22, 0, 7); g.fill(); });
  const t = tex(c); return { map: t, at };
}

export function texPneu(W = 4096, cor = '#e8b414') {
  const H = 512, [c, g] = cv(W, H), [b, q] = cv(W, H), r = Math.random; let s = 11; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  g.fillStyle = '#141414'; g.fillRect(0, 0, W, H); q.fillStyle = '#808080'; q.fillRect(0, 0, W, H);
  // metade de cima do canvas = banda de rodagem (V .5-1); de baixo = flanco (V 0-.5)
  const id = g.getImageData(0, 0, W, H / 2), d = id.data; const col = new Float32Array(H / 2);
  for (let y = 0; y < H / 2; y++) col[y] = (rnd() - .5) * 7;
  for (let y = 0, k = 0; y < H / 2; y++) { let a = 0; const e = Math.min(y, H / 2 - y) / 40; for (let x = 0; x < W; x++, k += 4) { a = a * .93 + (rnd() - .5) * 5; const v = 27 + col[y] + a + (rnd() - .5) * 9 - (e < 1 ? (1 - e) * 5 : 0); d[k] = v * 1.02; d[k + 1] = v; d[k + 2] = v * .97; d[k + 3] = 255; } }
  g.putImageData(id, 0, 0);
  const Y = v => H - v * H; // v no flanco: 0 = aro, .5 = ombro
  for (const [ctx, k1] of [[g, 0], [q, 1]]) for (const v of [.045, .075, .40, .43]) { ctx.strokeStyle = k1 ? '#b8b8b8' : 'rgba(60,60,60,.55)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(0, Y(v)); ctx.lineTo(W, Y(v)); ctx.stroke(); }
  const u = W / 4096;
  for (let i = 0; i < 2; i++) for (const [ctx, k1] of [[g, 0], [q, 1]]) {
    const x0 = (i * .5 + .25) * W; ctx.save(); ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    // texto lido de fora: base voltada para o centro da roda
    ctx.translate(x0, Y(.235)); ctx.scale(u * 1.0, 1);
    ctx.fillStyle = k1 ? '#e4e4e4' : cor; ctx.font = `italic 900 138px ${FONTE}`; ctx.letterSpacing = '26px'; ctx.fillText('TRÓPICO', 0, 6);
    ctx.letterSpacing = '5px'; ctx.font = `600 46px ${FONTE}`; ctx.fillText('SPORT 18', 610, -26); ctx.fillText(k1 ? 'C3' : 'C3', 610, 28);
    ctx.fillStyle = k1 ? '#c8c8c8' : '#3b3b3b'; ctx.font = `600 34px ${FONTE}`; ctx.fillText('USO EM COMPETIÇÃO', -720, 0);
    ctx.restore();
    ctx.strokeStyle = k1 ? '#dcdcdc' : cor; ctx.lineWidth = 13; for (const s of [-1, 1]) { ctx.beginPath(); ctx.moveTo(x0 + s * 415 * u, Y(.335)); ctx.lineTo(x0 + s * (s > 0 ? 520 : 520) * u, Y(.335)); ctx.stroke(); }
  }
  for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(${rnd() < .5 ? '90,86,80' : '8,8,8'},${rnd() * .10})`; g.fillRect(rnd() * W, H / 2 + rnd() * H / 2, 20 + rnd() * 260 * u, 1 + rnd() * 3); }
  return { map: tex(c), bump: tex(b, false) };
}

export function texCapacete(p) {
  const [c, g] = cv(2048, 1024), [a, b, e] = p.capacete, W = 2048, H = 1024; g.fillStyle = a; g.fillRect(0, 0, W, H);
  const band = (y, h, cor) => { g.fillStyle = cor; g.fillRect(0, H - y - h, W, h); };
  g.fillStyle = b; for (let i = 0; i < 12; i++) { const x = i / 12 * W; g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 86, 0); g.lineTo(x + 30, 470); g.lineTo(x - 4, 470); g.fill(); }
  band(0, 250, e); band(250, 16, b); band(700, 14, e);
  g.fillStyle = a; g.font = `900 120px ${FONTE}`; g.textAlign = 'center'; g.letterSpacing = '6px'; for (const x of [.25, .75]) g.fillText('SERTÃO', x * W, H - 80);
  return tex(c);
}
export function texVolante() {
  const [c, g] = cv(512, 320); g.fillStyle = '#04070a'; g.fillRect(0, 0, 512, 320); g.textAlign = 'center'; g.fillStyle = '#e9efe6'; g.font = `800 190px ${FONTE}`; g.fillText('7', 256, 205);
  g.font = `600 44px ${FONTE}`; g.fillText('288', 90, 110); g.fillText('1:12.4', 420, 110); g.fillStyle = '#53d06a'; g.fillRect(20, 250, 300, 34); g.fillStyle = '#e8b414'; g.fillRect(330, 250, 90, 34);
  for (let i = 0; i < 12; i++) { g.fillStyle = i < 5 ? '#35d04f' : i < 9 ? '#ff3b26' : '#3a6bff'; g.beginPath(); g.arc(45 + i * 38, 28, 12, 0, 7); g.fill(); } return tex(c);
}
