// app.js: estúdio, escolha de mundo e corrida
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { criarCarroF1, PINTURAS } from './carro.js';
import { ambienteEstudio, pisoEstudio } from './estudio.js';
import { Corrida, MUNDOS, AJUDA } from './mundos/corrida.js';
import { BASE } from './mundos/materiais.js';
import { Motor } from './som.js';

const $ = i => document.getElementById(i), pausa = () => new Promise(r => setTimeout(r, 30));
const etapa = async (t, p) => { $('etapa').textContent = t; $('barra').firstElementChild.style.width = p + '%'; await pausa(); };
const movel = matchMedia('(pointer:coarse)').matches, calmo = matchMedia('(prefers-reduced-motion:reduce)').matches;

let r; try { r = new THREE.WebGLRenderer({ canvas: $('tela'), antialias: true, powerPreference: 'high-performance' }); } catch (e) { $('etapa').textContent = 'Este navegador não abriu o 3D. Tente no Chrome atualizado.'; throw e; }
r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.08; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
let dpr = Math.min(devicePixelRatio || 1, 2); r.setPixelRatio(dpr);
await etapa('Buscando as letras da pintura', 14);
try { await Promise.race([Promise.all(['500', '600', '700', '800', '900'].map(p => document.fonts.load(`${p} 40px "Saira Extra Condensed"`, 'SERTÃO 71'))), new Promise(q => setTimeout(q, 4000))]); } catch {}
await etapa('Montando a carroceria', 30);
let cor = 'cobre'; const carro = criarCarroF1({ pintura: cor, resolucao: Math.min(4096, r.capabilities.maxTextureSize) });
await etapa('Acendendo o estúdio', 66);
const cena = new THREE.Scene(), envE = ambienteEstudio(r, { size: 512 }), fundoE = new THREE.Color(.0115, .0108, .0102); let piso = pisoEstudio(carro.sombraChao, { res: movel ? 768 : 1280 });
cena.add(carro.objeto, piso); cena.environment = envE; cena.background = fundoE;
const cam = new THREE.PerspectiveCamera(28, 1, .05, 4000), orb = new OrbitControls(cam, r.domElement); Object.assign(orb, { enableDamping: true, dampingFactor: .06, minDistance: .7, maxDistance: 24, maxPolarAngle: 1.555, autoRotate: !calmo, autoRotateSpeed: .55, enablePan: false });

$('ficha').textContent = `Entre-eixos de 3,40 m e 1,90 m de largura. ${Math.round(carro.triangulos() / 1000)} mil triângulos, tudo gerado em código.`;
const V = { 'Carro': [[4.6, 1.35, 5.0], [0, .40, .12], 1], 'Lateral': [[8.6, .8, .1], [0, .42, .1], 1], 'Bico': [[1.8, .75, 4.6], [.05, .28, 2.1], .45], 'Cockpit': [[1.35, 1.5, 1.5], [0, .70, -.12], .4], 'Roda': [[2.55, .5, 2.45], [.8, .34, 1.7], .3], 'Traseira': [[-2.9, 1.25, -4.9], [0, .46, -1.6], .55] };
let voo = null, vista = 'Carro'; const alvo = n => { let [p, a, k] = V[n]; if (n === 'Carro' && cam.aspect < 1) p = [2.9, 1.75, 6.3], k = .72; const A = new THREE.Vector3(...a), d = new THREE.Vector3(...p).sub(A), e = Math.max(1, 1 + (1.55 / cam.aspect - 1) * k); return [A.clone().add(d.multiplyScalar(e)), A]; };
const ir = (n, ja) => { vista = n; const [p, a] = alvo(n); [...$('vistas').children].forEach(b => b.dataset.v && b.setAttribute('aria-pressed', b.dataset.v === n)); if (ja || calmo) { cam.position.copy(p); orb.target.copy(a); voo = null; } else voo = { p0: cam.position.clone(), a0: orb.target.clone(), p, a, t: 0 }; orb.autoRotate = n === 'Carro' && !calmo; };
$('vistas').innerHTML = Object.keys(V).map(n => `<button data-v="${n}" aria-pressed="false">${n}</button>`).join('') + '<button id="asa" aria-pressed="false">Asa aberta</button>';
$('vistas').onclick = e => { const b = e.target.closest('button'); if (!b) return; if (b.id === 'asa') { carro.asaAberta = carro.asaAberta ? 0 : 1; b.setAttribute('aria-pressed', !!carro.asaAberta); } else ir(b.dataset.v); };
const nomes = { cobre: 'Cobre', mangue: 'Mangue', salina: 'Salina', asfalto: 'Asfalto' };
$('cores').innerHTML = Object.entries(PINTURAS).map(([n, p]) => `<button data-c="${n}" aria-label="Pintura ${nomes[n]}" aria-pressed="${n === cor}"><i style="background:${p.base}"></i><i style="background:${p.faixa}"></i></button>`).join('');
$('cores').onclick = e => { const b = e.target.closest('button'); if (!b || b.dataset.c === cor) return; cor = b.dataset.c; carro.trocarPintura(cor); carroP?.trocarPintura(cor); [...$('cores').children].forEach(x => x.setAttribute('aria-pressed', x === b)); };
orb.addEventListener('start', () => { orb.autoRotate = false; voo = null; });

let modo = 'estudio', cor2 = null, carroP = null, dprC = Math.min(dpr, movel ? 1.25 : 1.5);
function medida() { const w = innerWidth, h = innerHeight; r.setPixelRatio(modo === 'corrida' ? dprC : dpr); r.setSize(w, h, false); cam.aspect = w / h; cam.updateProjectionMatrix(); if (modo === 'corrida') cor2.tamanho(w * dprC, h * dprC); else if (modo === 'estudio') ir(vista, true); }
addEventListener('resize', medida); medida();

// ---------- escolha do mundo ----------
const ler = (k, d) => { try { return JSON.parse(localStorage.getItem('sg26-' + k)) ?? d; } catch { return d; } }, gravar = (k, v) => { try { localStorage.setItem('sg26-' + k, JSON.stringify(v)); } catch { } };
let mundo = MUNDOS.find(m => m.id === ler('mundo')) || MUNDOS[0], hora = mundo.hora, chuva = mundo.chuva, ajuda = AJUDA[ler('ajuda')] ? ler('ajuda') : movel ? 'iniciante' : 'esportivo'; const chave = m => 'v4-' + m.id, foto = (m, h) => `url("${BASE}fotos/${m.id}-${h}.webp")`;
const rotulo = m => m.precip === 'neve' ? ['Neve leve', 'Nevasca'] : m.precip === 'brasa' ? ['Ar limpo', 'Cinzas'] : m.coberto ? ['Seca', 'Úmida'] : ['Seco', 'Chuva'];
$('tira').innerHTML = MUNDOS.map(m => `<button data-m="${m.id}" style='background-image:${foto(m, m.hora)}'><span>${m.nome}</span></button>`).join('');
function mostrar() { $('foto').style.backgroundImage = foto(mundo, hora); $('mnome').textContent = mundo.nome; const t = ler(chave(mundo))?.t; for (const b of $('ajuda').children) b.setAttribute('aria-pressed', b.dataset.a === ajuda); $('mfrase').textContent = mundo.frase + (t ? ` Seu melhor tempo: ${seg(t)}.` : ''); for (const b of $('tira').children) b.setAttribute('aria-pressed', b.dataset.m === mundo.id); for (const b of $('hora').children) b.setAttribute('aria-pressed', b.dataset.h === hora); const l = rotulo(mundo); $('tempo2').hidden = !!mundo.seco; [...$('tempo2').children].forEach((b, i) => { b.textContent = l[i]; b.setAttribute('aria-pressed', !!i === !!chuva); }); }
function abrirMundos() { modo = 'mundos'; $('estudio').hidden = $('corrida').hidden = true; $('mundos').hidden = false; motor.calar(); mostrar(); $('tira').querySelector('[aria-pressed=true]')?.scrollIntoView({ inline: 'center', block: 'nearest' }); }
$('tira').onclick = e => { const b = e.target.closest('button'); if (!b) return; mundo = MUNDOS.find(m => m.id === b.dataset.m); hora = mundo.hora; chuva = mundo.chuva; mostrar(); b.scrollIntoView({ inline: 'center', block: 'nearest', behavior: calmo ? 'auto' : 'smooth' }); };
$('ajuda').onclick = e => { const b = e.target.closest('button'); if (b) { ajuda = b.dataset.a; gravar('ajuda', ajuda); mostrar(); } }; $('hora').onclick = e => { const b = e.target.closest('button'); if (b) { hora = b.dataset.h; mostrar(); } }; $('tempo2').onclick = e => { const b = e.target.closest('button'); if (b) { chuva = b.dataset.c === '1'; mostrar(); } };

// ---------- corrida ----------
const motor = new Motor(); motor.calar = () => { motor.tocar(4000, 0, 0, 0); motor.chuva(0); motor.pneu(0, 0); motor.terra(0); }; let mudo = false, marcha = 1; const T = {}, tecla = { ArrowLeft: 'esq', a: 'esq', ArrowRight: 'dirt', d: 'dirt', ArrowUp: 'gas', w: 'gas', ArrowDown: 'frear', s: 'frear', ' ': 'frear' }, seg = t => `${Math.floor(t / 60)}:${(t % 60).toFixed(1).padStart(4, '0')}`;
let vol = 0; { // volante de arrastar: quanto mais longe do centro, mais o carro vira
  const b = $('volante'), pin = b.firstElementChild, por = v => { vol = v; pin.style.setProperty('--x', -v * (b.clientWidth / 2 - 26) + 'px'); b.setAttribute('aria-valuenow', Math.round(-v * 100)); }, mexe = e => { const q = b.getBoundingClientRect(), x = Math.max(-1, Math.min(1, (e.clientX - q.left - q.width / 2) / (q.width / 2 - 20))); por(-Math.sign(x) * Math.pow(Math.abs(x), 1.35)); };
  b.onpointerdown = e => { e.preventDefault(); try { b.setPointerCapture(e.pointerId); } catch { } b.classList.add('on'); mexe(e); }; b.onpointermove = e => { if (b.classList.contains('on')) mexe(e); }; b.onpointerup = b.onpointercancel = b.onlostpointercapture = () => { b.classList.remove('on'); por(0); }; b.oncontextmenu = e => e.preventDefault(); }
for (const id of ['frear', 'gas']) { const b = $(id), on = v => e => { e.preventDefault(); T[id] = v; b.classList.toggle('on', v); if (v) try { b.setPointerCapture(e.pointerId); } catch { } }; b.onpointerdown = on(true); b.onpointerup = b.onpointercancel = b.onlostpointercapture = on(false); b.oncontextmenu = e => e.preventDefault(); }
const tk = v => e => { if (modo !== 'corrida') return; const k = tecla[e.key] || tecla[e.key.toLowerCase?.()]; if (k) { e.preventDefault(); T[k] = v; } else if (v && /^c$/i.test(e.key)) $('camera').click(); else if (v && /^r$/i.test(e.key)) $('denovo').click(); else if (v && /^v$/i.test(e.key) && !$('volta').hidden) $('volta').click(); }; addEventListener('keydown', tk(true)); addEventListener('keyup', tk(false)); const soltar = () => { vol = 0; $('volante').firstElementChild.style.setProperty('--x', '0px'); for (const k in T) T[k] = false; document.querySelectorAll('#mandos .on').forEach(b => b.classList.remove('on')); }; addEventListener('blur', soltar);
$('rpm').innerHTML = '<i></i>'.repeat(12);
function largada() { cor2.reiniciar(); marcha = 1; soltar(); $('chegada').hidden = true; $('mandos').hidden = false; const m = ler(chave(mundo)); $('melhor').textContent = m ? 'Melhor ' + seg(m.t) : ''; $('parcial').hidden = true; $('aviso').textContent = (movel ? 'Quem vira, acelera e freia é você. ' : 'Setas ou controle para dirigir, C troca a câmera, R recomeça. ') + (ajuda === 'realista' ? 'O pneu escorrega se você exagerar.' : 'Freie onde a linha fica vermelha.') + ' Parado, Freio dá ré.'; $('aviso').hidden = false; clearTimeout(largada.t); largada.t = setTimeout(() => $('aviso').hidden = true, 5000); }
async function correr() {
  motor.iniciar(); $('carrega').hidden = false; $('carrega').style.opacity = 1; $('carrega').querySelector('b').textContent = mundo.nome; $('mundos').hidden = true; await etapa('Preparando o carro', 6); modo = 'carregando';
  try { if (!cor2) { cor2 = new Corrida(r, { movel }); cor2.calmo = calmo; carroP = criarCarroF1({ pintura: cor, detalhe: movel ? 'leve' : 'alto', resolucao: 2048 }); cor2.porCarro(carroP); cor2.aoRaio = () => motor.trovao(mudo ? 0 : 1); cor2.aoChegar = chegou; cor2.aoParcial = parcial; cor2.aoBater = f => motor.bater(mudo ? 0 : f); } gravar('mundo', mundo.id); await cor2.carregar(mundo.id, { hora, chuva }, etapa); cor2.trocarAjuda(ajuda); mapear(); } catch (e) { console.error(e); $('carrega').hidden = true; abrirMundos(); $('mfrase').textContent = 'Não deu para carregar este mundo. Confira a internet e toque em Correr de novo.'; return; }
  modo = 'corrida'; medida(); $('corrida').hidden = false; largada(); motor.chuva(chuva && !mundo.coberto && !mundo.precip && !mudo ? 1 : 0); cor2.quadro(.001, {}); $('carrega').style.opacity = 0; setTimeout(() => $('carrega').hidden = true, 450);
}
let parc = []; const dif = (a, b) => (a < b ? '−' : '+') + Math.abs(a - b).toFixed(2) + ' s';
function parcial(i, t) { parc[i] = t; const m = ler(chave(mundo)), b = m?.p?.[i], e = $('parcial'); e.className = b ? (t < b ? 'bom' : 'mau') : ''; e.innerHTML = `Setor ${i + 1}, ${seg(t)}` + (b ? ` <i>${dif(t, b)}</i>` : ''); e.hidden = false; clearTimeout(parcial.t); parcial.t = setTimeout(() => e.hidden = true, 3500); }
let mp = null; function mapear() { // desenho da pista visto de cima, uma vez só; depois só o ponto do carro anda
  const Q = cor2.tr.q, a = document.createElement('canvas'); a.width = a.height = 208; const g = a.getContext('2d'); let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const q of Q) { x0 = Math.min(x0, q.p[0]); x1 = Math.max(x1, q.p[0]); z0 = Math.min(z0, q.p[2]); z1 = Math.max(z1, q.p[2]); } const k = 188 / Math.max(x1 - x0, z1 - z0), P = p => [104 - (p[0] - (x0 + x1) / 2) * k, 104 - (p[2] - (z0 + z1) / 2) * k]; g.lineJoin = 'round'; for (const [c, l] of [['#14110fcc', 9], ['#efe6d3', 4]]) { g.strokeStyle = c; g.lineWidth = l; g.beginPath(); for (let i = 0; i < Q.length; i += 4) g.lineTo(...P(Q[i].p)); g.stroke(); } mp = { a, P }; }
function hud(c) { const g = $('mapa').getContext('2d'), [x, y] = mp.P(c.f.p.toArray()); g.clearRect(0, 0, 208, 208); g.drawImage(mp.a, 0, 0); g.fillStyle = '#14110f'; g.beginPath(); g.arc(x, y, 12, 0, 7); g.fill(); g.fillStyle = '#ff6a35'; g.beginPath(); g.arc(x, y, 8.5, 0, 7); g.fill();
  const q = c.acabou || ajuda === 'realista' ? null : c.proxima(), e = $('curva'); e.classList.toggle('on', !!q); if (q) { e.classList.toggle('ja', c.v > q.v * 1.04 && q.dist < (c.v * c.v - q.v * q.v) / 62 + c.v * .5); e.firstElementChild.style.transform = q.lado > 0 ? 'scaleX(-1)' : ''; $('cvel').textContent = Math.round(q.v * .36) * 10 + ' km/h'; $('cdist').textContent = 'em ' + Math.round(q.dist / 10) * 10 + ' m'; } }
function chegou(t) { const k = chave(mundo), mm = ler(k), m = mm?.t, novo = !m || t < m; if (novo) gravar(k, { t, p: parc.slice(0, 2) }); $('ctempo').textContent = seg(t); $('ctexto').textContent = `${mundo.nome}. ` + (novo ? (m ? `Novo recorde, ${(m - t).toFixed(1)} s mais rápido.` : 'Primeiro tempo registrado neste mundo.') : `Seu melhor tempo é ${seg(m)}.`); setTimeout(() => { if (modo === 'corrida') { $('chegada').hidden = false; $('aviso').hidden = true; $('mandos').hidden = true; soltar(); } }, 700); }
function estudio() { modo = 'estudio'; $('mundos').hidden = $('corrida').hidden = true; $('estudio').hidden = false; motor.calar(); r.toneMappingExposure = 1.08; medida(); }
$('dirigir').onclick = abrirMundos; $('voltar').onclick = estudio; $('correr').onclick = correr; $('sair').onclick = $('outros').onclick = () => { soltar(); abrirMundos(); }; $('denovo').onclick = largada; $('prox').onclick = () => { mundo = MUNDOS[(MUNDOS.indexOf(mundo) + 1) % MUNDOS.length]; hora = mundo.hora; chuva = mundo.chuva; $('corrida').hidden = true; correr(); };
$('camera').onclick = () => { cor2.camera = (cor2.camera + 1) % 3; cor2.camPronta = false; }; $('som').onclick = () => { mudo = !mudo; $('som').textContent = mudo ? 'Mudo' : 'Som'; motor.chuva(!mudo && chuva && !mundo.coberto && !mundo.precip ? 1 : 0); };
// controle de videogame: analógico esquerdo vira, gatilhos aceleram e freiam
function controle() { const p = navigator.getGamepads?.() || []; for (const g of p) if (g?.connected) { const x = g.axes[0] || 0, d = Math.abs(x) < .08 ? 0 : -Math.sign(x) * Math.pow((Math.abs(x) - .08) / .92, 1.5); return { dir: d, gas: g.buttons[7]?.value || (g.buttons[0]?.pressed ? 1 : 0), freio: g.buttons[6]?.value || (g.buttons[1]?.pressed ? 1 : 0) }; } return { dir: 0, gas: 0, freio: 0 }; }
let fincado = 0; function resgate(dt, c) { const mal = !c.acabou && c.tempo > 1 && Math.abs(c.v) < 3 && (c.fx.preso || c.fx.fora > 0 || Math.abs(c.psi) > .5 || Math.abs(c.d) > c.ob.meia - 1); fincado = mal ? fincado + dt : Math.max(0, fincado - dt * 2); $('volta').hidden = fincado < 1.2; if (fincado >= 1.2) $('aviso').hidden = true; if (fincado > 3) fincado = 3; }
$('volta').onclick = () => { cor2.voltarPista(); fincado = 0; soltar(); };
andar.n = 0; function andar(dt, desenha = true) {
  const c = cor2, j = controle(), cmd = { gas: Math.max(T.gas ? 1 : 0, j.gas), freio: Math.max(T.frear ? 1 : 0, j.freio), dir: (T.esq ? 1 : 0) - (T.dirt ? 1 : 0) || vol || j.dir }; c.quadro(dt, andar.auto ? andar.auto(c) : cmd, desenha); if (++andar.n % 4 === 0) hud(c); resgate(dt, c); const v = c.v, lim = [0, 26, 36, 46, 56, 66, 76, 85, 200]; while (marcha < 8 && v > lim[marcha]) marcha++; while (marcha > 1 && v < lim[marcha - 1] - 4) marcha--; const a = marcha > 1 ? lim[marcha - 1] * .62 : 0, b = marcha < 8 ? lim[marcha] : 96, rpm = 5200 + 7000 * Math.min(1, Math.max(0, (v - a) / (b - a)));
  motor.tocar(rpm, cmd.gas, v, mudo ? 0 : 1); motor.pneu(mudo || c.acabou ? 0 : Math.min(1, c.fx.desl * 7 + c.fx.trava * .25) * Math.min(1, v / 15), v); $('kmh').textContent = Math.abs(Math.round(v * 3.6)); $('marcha').textContent = c.fx.re ? 'ré' : marcha + 'ª'; motor.terra(mudo ? 0 : c.fx.fora * Math.min(1, Math.abs(v) / 25)); const n = Math.round((rpm - 5200) / 7000 * 12); [...$('rpm').children].forEach((e, i) => e.style.background = i < n ? (i < 5 ? '#4fc65f' : i < 9 ? '#ef4326' : '#4d7bff') : '#0008'); $('tempo').textContent = seg(c.tempo); $('trilha').firstElementChild.style.width = Math.min(100, c.s / (c.tr.L - 26) * 100) + '%';
}
// ---------- laço principal com qualidade adaptável ----------
let ant = performance.now(), soma = 0, q = 0;
function quadro(agora) {
  const dt = Math.min(.05, (agora - ant) / 1000); ant = agora; if (modo === 'carregando' || modo === 'mundos') return; if (dt > 0) { soma += dt; if (++q === 45) { const m = soma / 45; soma = q = 0; if (modo === 'corrida') { if (m > .027) { if (dprC > .8) { dprC = Math.max(.75, dprC - .2); medida(); } else if (cor2.nivel > 0) { cor2.nivel = 0; cor2.farol.castShadow = false; } else if (r.shadowMap.enabled && cor2.sol.castShadow) cor2.sol.castShadow = false; } } else if (m > .030 && dpr > 1) { dpr = Math.max(1, dpr - .25); medidaE(); } else if (m > .038 && !piso._leve) { piso._leve = 1; piso.getRenderTarget().setSize(384, 384); } } }
  if (modo === 'corrida') { andar(dt); return; } carro.atualizar(dt, {}); if (voo) { voo.t = Math.min(1, voo.t + dt / 1.1); const k = voo.t * voo.t * (3 - 2 * voo.t); cam.position.lerpVectors(voo.p0, voo.p, k); cam.position.y += Math.sin(k * Math.PI) * .35; orb.target.lerpVectors(voo.a0, voo.a, k); if (voo.t === 1) voo = null; } orb.update(); r.render(cena, cam);
}
const medidaE = () => { r.setPixelRatio(dpr); r.setSize(innerWidth, innerHeight, false); };
await etapa('Polindo', 88); r.compile(cena, cam); r.render(cena, cam);
$('barra').firstElementChild.style.width = '100%'; $('carrega').style.opacity = 0; setTimeout(() => $('carrega').hidden = true, 500);
if (!window.__teste) r.setAnimationLoop(quadro);
window.jogo = { carro, r, cena, cam, orb, ir, correr, abrirMundos, estudio, quadro, andar, T, THREE, MUNDOS, get cor2() { return cor2; }, set ajuda(a) { ajuda = a; cor2?.trocarAjuda(a); }, set mundo(id) { mundo = MUNDOS.find(m => m.id === id); hora = mundo.hora; chuva = mundo.chuva; } }; window.pronto = 1;
