// nav.js: menus por teclado e por controle. Setas ou alavanca escolhem, Enter ou A confirma, Esc ou B volta, Q/E ou LB/RB trocam de aba.
// No toque nada muda. Quem dirige continua sendo só o jogador: aqui não entra nenhum comando de direção.
const $ = id => document.getElementById(id), vis = e => e && !e.hidden && e.offsetParent !== null || e && getComputedStyle(e).position === 'fixed' && !e.hidden;
export function iniciaNav(j, A) {
  let modo = 'toque', g0 = [], gx = 0, gy = 0, rep = 0, chave = null;
  const camada = () => vis($('modal')) ? $('mcaixa') : vis($('hq')) ? $('hq') : vis($('gps')) ? $('gps') : vis($('titulo')) ? $('titulo') : vis($('hub')) ? $('hub') : null;
  const itens = c => [...c.querySelectorAll('button,select,input,[tabindex="0"]')].filter(e => !e.disabled && e.offsetParent !== null && e.getClientRects().length && !e.closest('[hidden]'));
  const id = e => e?.dataset?.a || e?.dataset?.m || e?.dataset?.c || e?.id || null;
  const foca = e => { if (!e) return; e.focus({ preventScroll: true }); e.scrollIntoView({ block: 'nearest', inline: 'nearest' }); chave = id(e); };
  const poeModo = m => { if (m === modo) return; modo = m; document.body.classList.toggle('teclas', m !== 'toque'); document.body.classList.toggle('pad', m === 'pad'); dicas(); if (m !== 'toque') primeiro(); };
  const primeiro = () => { const c = camada(); if (!c || modo === 'toque' || c.contains(document.activeElement)) return; const l = itens(c), painel = c.id === 'hub' ? l.filter(e => e.closest('#pcorpo,#ppe')) : l; foca(l.find(e => id(e) === chave && !e.closest('#secoes')) || painel.find(e => !e.closest('.abas')) || painel[0] || l[0]); };
  // o vizinho mais perto naquela direção; no fim da lista dá a volta
  const move = (dx, dy) => { const c = camada(); if (!c) return false; const l = itens(c), a = document.activeElement; if (!l.length) return false; if (!l.includes(a)) { primeiro(); return true; }
    if (dx && a.type === 'range') return false; if (dx && a.type === 'text' && a.value) return false; if (dy && a.tagName === 'SELECT' && a.matches(':open')) return false;
    const r = a.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2; let m = null, q = 1e9;
    for (const e of l) { if (e === a || dy && !!e.closest('#secoes') !== !!a.closest('#secoes')) continue; const s = e.getBoundingClientRect(), u = s.left + s.width / 2, v = s.top + s.height / 2, f = dx ? (dx > 0 ? s.left - r.right + 6 : r.left - s.right + 6) : dy > 0 ? s.top - r.bottom + 6 : r.top - s.bottom + 6; if (f < 0) continue; const lado = dx ? Math.max(0, Math.abs(v - y) - (s.height + r.height) / 2) + Math.abs(v - y) * .15 : Math.max(0, Math.abs(u - x) - (s.width + r.width) / 2) + Math.abs(u - x) * .05, d = f + lado * 2.4; if (d < q) { q = d; m = e; } }
    if (!m && dy) { const mesmo = l.filter(e => !!e.closest('#secoes') === !!a.closest('#secoes')); m = dy > 0 ? mesmo[0] : mesmo[mesmo.length - 1]; } if (m) { foca(m); j.som?.toque?.(); } return !!m; };
  const aba = d => { const c = camada(); if (!c) return false; const l = [...c.querySelectorAll('.abas:not(.op) button')].filter(e => e.offsetParent !== null); if (l.length) { const i = l.findIndex(b => b.getAttribute('aria-pressed') === 'true'), b = l[(i + d + l.length) % l.length]; chave = id(b); b.click(); return true; } return secao(d); };
  const secao = d => { const l = [...document.querySelectorAll('#secoes button')].filter(e => e.offsetParent !== null); if (!l.length) return false; const i = l.findIndex(b => b.getAttribute('aria-current') === 'page'); chave = null; l[(i + d + l.length) % l.length].click(); return true; };
  const volta = () => { const m = $('modal'); if (vis(m)) { const b = [...m.querySelectorAll('[data-m]')], q = b.find(x => ['c', 'x', 'n', ''].includes(x.dataset.m)); (q || b.length === 1 && b[0])?.click(); return true; } if (vis($('hq'))) { ($('hqf') || $('hqp'))?.click(); return true; } if (vis($('gps'))) { $('gps').querySelector('[data-g=fecha]')?.click(); return true; } if (vis($('hub'))) { if (j.pag[0] !== 'hub' || j.daCidade) A.volta(); return true; } return false; };
  const confirma = () => { const a = document.activeElement, c = camada(); if (!c) return; if (vis($('hq'))) return $('hqp')?.click(); if (!c.contains(a)) return primeiro(); if (a.tagName === 'SELECT') { a.showPicker?.(); return; } a.click(); };
  addEventListener('keydown', e => { const c = camada(); if (!c || e.ctrlKey || e.altKey || e.metaKey) return; const t = e.target, escreve = t.tagName === 'INPUT' && t.type !== 'range' && t.type !== 'checkbox', k = e.key;
    if (k === 'Escape') { poeModo('tecla'); if (volta()) { e.preventDefault(); e.stopImmediatePropagation(); } return; }
    if (escreve && !['ArrowUp', 'ArrowDown'].includes(k)) return;
    const d = { ArrowUp: [0, -1], ArrowDown: [0, 1], ArrowLeft: [-1, 0], ArrowRight: [1, 0] }[k]; if (d) { const acorda = modo !== 'tecla' && modo !== 'pad' || !c.contains(document.activeElement); poeModo('tecla'); if (acorda) { primeiro(); e.preventDefault(); return; } if (move(...d)) e.preventDefault(); return; }
    const q = k.toLowerCase(); if (q === 'q' || q === 'e') { poeModo('tecla'); if (aba(q === 'e' ? 1 : -1)) e.preventDefault(); } if (q === 'm' && vis($('hub')) && !vis($('modal')) && !vis($('hq'))) { e.preventDefault(); A.mapa(); }
    if (k === 'Enter' && !c.contains(t)) { e.preventDefault(); poeModo('tecla'); confirma(); } if (k === 'Tab') poeModo('tecla'); }, true);
  addEventListener('pointerdown', e => { if (e.pointerType === 'mouse' && e.movementX === undefined) return; poeModo(e.pointerType === 'mouse' ? 'mouse' : 'toque'); if (modo === 'mouse') document.body.classList.remove('teclas', 'pad'); chave = null; }, true);
  // controle: lido uma vez por quadro. Dentro da corrida só valem Start (pausa) e Select (mapa)
  j.navQuadro = agora => { const p = [...(navigator.getGamepads?.() || [])].find(g => g?.connected); if (!p) return; const b = p.buttons.map(x => x.value > .5), novo = i => b[i] && !g0[i], c = camada(), dirigindo = ['cidade', 'portal'].includes(j.estado) && !c;
    if (b.some((v, i) => v && !g0[i])) { if (!dirigindo) poeModo('pad'); }
    if (dirigindo) { if (novo(9)) A.pausa(); if (novo(8) && j.estado === 'cidade') A.mapa(); if (novo(4)) A.cam(); }
    else if (c) { const x = (b[15] ? 1 : 0) - (b[14] ? 1 : 0) || (Math.abs(p.axes[0]) > .55 ? Math.sign(p.axes[0]) : 0), y = (b[13] ? 1 : 0) - (b[12] ? 1 : 0) || (Math.abs(p.axes[1]) > .55 ? Math.sign(p.axes[1]) : 0);
      if (x !== gx || y !== gy) { rep = agora + 380; if (x || y) { poeModo('pad'); passoPad(x, y); } } else if ((x || y) && agora > rep) { rep = agora + 95; passoPad(x, y); } gx = x; gy = y;
      if (novo(0)) confirma(); if (novo(1)) volta(); if (novo(4)) aba(-1); if (novo(5)) aba(1); if (novo(6)) secao(-1); if (novo(7)) secao(1); if (novo(9) && vis($('modal'))) volta(); if (novo(8)) { if (vis($('gps'))) volta(); else if (vis($('hub')) && !vis($('modal'))) A.mapa(); }
      const r = p.axes[3] || 0, rx = p.axes[2] || 0; if (vis($('gps')) && !vis($('modal'))) j.mapaMexe?.(Math.abs(rx) > .2 ? rx : 0, Math.abs(r) > .2 ? r : 0); else if (Math.abs(r) > .25) (vis($('modal')) ? $('mcaixa') : vis($('hq')) ? $('hq') : $('pcorpo')).scrollTop += r * 15; }
    g0 = b; };
  const passoPad = (x, y) => { const a = document.activeElement; if (!camada()?.contains(a)) return primeiro(); if (x && a?.type === 'range') { a.stepUp?.(x * Math.max(1, Math.round((a.max - a.min) / a.step / 24))); a.dispatchEvent(new Event('input', { bubbles: true })); return; } if (x && a?.tagName === 'SELECT') { a.selectedIndex = Math.max(0, Math.min(a.length - 1, a.selectedIndex + x)); a.dispatchEvent(new Event('change', { bubbles: true })); return; } move(x, y); };
  const D = { tecla: [['↑↓', 'escolher'], ['Enter', 'entrar'], ['Esc', 'voltar'], ['Q E', 'abas'], ['M', 'mapa']], pad: [['✛', 'escolher'], ['A', 'entrar'], ['B', 'voltar'], ['LB RB', 'abas'], ['LT RT', 'seções']] };
  const dicas = () => { const d = $('dicas'); if (d) d.innerHTML = (D[modo] || []).map(([k, t]) => `<span><kbd>${k}</kbd>${t}</span>`).join(''); };
  // a página trocou: devolve o foco para onde estava, ou para o primeiro item
  j.navPagina = (k, nova) => { if (modo === 'toque' || modo === 'mouse') return; if (nova !== undefined) chave = nova; requestAnimationFrame(() => { const c = camada(); if (!c) return; const e = itens(c).find(x => id(x) === chave && !x.closest('#secoes')); if (e) foca(e); else { document.activeElement?.blur?.(); primeiro(); } }); };
  new MutationObserver(() => { if (modo === 'tecla' || modo === 'pad') requestAnimationFrame(primeiro); }).observe($('modal'), { attributes: true, attributeFilter: ['hidden'] });
  j.navModo = () => modo;
}
