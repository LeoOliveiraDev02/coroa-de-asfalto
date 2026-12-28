// Coroa de Asfalto para Windows: abre o jogo numa janela própria. Tudo que é salvo fica na pasta "dados", ao lado do programa: apagou a pasta do jogo, apagou tudo
const { app, BrowserWindow, protocol, net } = require('electron'), path = require('path'), fs = require('fs'), { pathToFileURL } = require('url');
const base = path.dirname(app.getPath('exe')), dados = path.join(base, 'dados'), www = path.join(__dirname, 'www'), prova = process.argv.includes('--prova');
try { fs.mkdirSync(dados, { recursive: true }); app.setPath('userData', dados); app.setPath('sessionData', dados); app.setPath('crashDumps', path.join(dados, 'erros')); app.setAppLogsPath(path.join(dados, 'registros')); } catch { /* pasta só de leitura: usa o lugar padrão */ }
for (const [k, v] of [['ignore-gpu-blocklist'], ['force_high_performance_gpu'], ['autoplay-policy', 'no-user-gesture-required'], ['disable-background-networking'], ...(prova ? [['enable-unsafe-swiftshader']] : [])]) app.commandLine.appendSwitch(k, v);
protocol.registerSchemesAsPrivileged([{ scheme: 'jogo', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true } }]);
if (!app.requestSingleInstanceLock()) app.quit(); else app.whenReady().then(async () => {
  protocol.handle('jogo', async q => { const a = path.normalize(path.join(www, decodeURIComponent(new URL(q.url).pathname))); if (!a.startsWith(www + path.sep) || !fs.existsSync(a)) return new Response('não achei', { status: 404 }); return net.fetch(pathToFileURL(a).href); });
  const j = new BrowserWindow({ width: 1366, height: 768, show: prova, fullscreen: !prova, backgroundColor: '#14110f', autoHideMenuBar: true, icon: path.join(__dirname, 'icone.png'), title: 'Coroa de Asfalto', webPreferences: { contextIsolation: true, nodeIntegration: false, sandbox: true, backgroundThrottling: !prova } });
  j.removeMenu(); j.once('ready-to-show', () => j.show()); app.on('second-instance', () => { if (j.isMinimized()) j.restore(); j.focus(); });
  j.webContents.setWindowOpenHandler(() => ({ action: 'deny' })); j.webContents.on('will-navigate', (e, u) => { if (!u.startsWith('jogo://')) e.preventDefault(); });
  j.webContents.on('before-input-event', (e, t) => { if (t.type !== 'keyDown') return; if (t.key === 'F11') { j.setFullScreen(!j.isFullScreen()); e.preventDefault(); } if (t.key === 'F12') { j.webContents.toggleDevTools(); e.preventDefault(); } });
  const erros = []; j.webContents.on('console-message', e => { if (e.level === 'error' && erros.length < 30) erros.push(String(e.message).slice(0, 400)); });
  await j.loadURL('jogo://coroa/index.html'); if (prova) { const s = await require('./prova.js')(j, app, base).catch(e => ({ falhou: String(e.stack || e) })); s.erros = erros; fs.writeFileSync(path.join(base, 'prova.json'), JSON.stringify(s, null, 1)); app.exit(s.falhou ? 1 : 0); }
}); app.on('window-all-closed', () => app.quit());
