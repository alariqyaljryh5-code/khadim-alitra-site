// خادم العترة — نسخة الحاسوب (ويندوز ولينكس)
const { app, BrowserWindow, Tray, Menu, Notification, shell, net } = require('electron');
const crypto = require('crypto');
const path = require('path'), fs = require('fs'), os = require('os');

app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');
if (process.platform === 'win32') app.setAppUserModelId('net.khadimalitra.desktop');

let win = null, tray = null, quitting = false;
const startHidden = process.argv.includes('--hidden');
const NAME = 'خادم العترة';
const ICON = path.join(__dirname, 'icon.png');

function flagFile(n) { return path.join(app.getPath('userData'), n); }
function once(n) { const f = flagFile(n); if (fs.existsSync(f)) return false; try { fs.writeFileSync(f, '1'); } catch (e) {} return true; }

/* التشغيل مع بدء الحاسوب */
const LINUX_AUTOSTART = path.join(os.homedir(), '.config', 'autostart', 'khadim-alitra.desktop');
function getAutostart() {
  if (process.platform === 'linux') return fs.existsSync(LINUX_AUTOSTART);
  return app.getLoginItemSettings({ args: ['--hidden'] }).openAtLogin;
}
function setAutostart(on) {
  try {
    if (process.platform === 'linux') {
      if (on) {
        const exe = process.env.APPIMAGE || process.execPath;
        fs.mkdirSync(path.dirname(LINUX_AUTOSTART), { recursive: true });
        fs.writeFileSync(LINUX_AUTOSTART, `[Desktop Entry]\nType=Application\nName=${NAME}\nExec="${exe}" --hidden\nIcon=khadim-alitra\nX-GNOME-Autostart-enabled=true\n`);
      } else if (fs.existsSync(LINUX_AUTOSTART)) fs.unlinkSync(LINUX_AUTOSTART);
    } else {
      app.setLoginItemSettings({ openAtLogin: on, args: ['--hidden'] });
    }
  } catch (e) {}
  buildMenu();
}

function showWin() { if (!win) return; if (win.isMinimized()) win.restore(); win.show(); win.focus(); }

/* يُستدعى من الصفحة عند رفع الأذان */
const HOOK = `(function(){if(window.__kaHook)return;window.__kaHook=1;var last='';
function chk(){var e=document.getElementById('pti');if(!e)return;var t=e.textContent||'';
 if(t.indexOf('حان وقت صلاة ')===0&&t!==last){last=t;console.log('KA_ADHAN:'+t.split(' · ')[0].replace('حان وقت صلاة ',''))}}
new MutationObserver(chk).observe(document.body,{subtree:true,childList:true,characterData:true});})();`;

function onAdhan(name) {
  try {
    const n = new Notification({ title: 'حان وقت صلاة ' + name, body: NAME + ' — اضغط لفتح التطبيق وإيقاف الأذان', icon: ICON, silent: true });
    n.on('click', showWin); n.show();
  } catch (e) {}
  if (tray) tray.setToolTip(NAME + ' — حان وقت صلاة ' + name);
}
/* المنبّه: تظهر النافذة في المقدّمة حتى يُطفأ */
function onAlarm(title) {
  showWin();
  try { win.setAlwaysOnTop(true, 'screen-saver'); setTimeout(() => { try { win.setAlwaysOnTop(false); } catch (e) {} }, 60000); } catch (e) {}
  try { const n = new Notification({ title: title || 'المنبّه', body: NAME + ' — المنبّه يرنّ', icon: ICON, silent: true }); n.on('click', showWin); n.show(); } catch (e) {}
}
function stopAdhan() { if (win) win.webContents.executeJavaScript('try{window.__AU&&window.__AU.pause()}catch(e){}').catch(() => {}); }

/* طلب شبكة بلا قيود CORS للبحث المباشر ومحرّكات الذكاء (https فقط) */
async function kaHttp(raw) {
  let q; try { q = JSON.parse(raw); } catch (e) { return; }
  let st = 0, txt = '';
  try {
    if (!/^https:\/\//.test(q.url)) throw new Error('https only');
    const r = await net.fetch(q.url, { method: q.method === 'POST' ? 'POST' : 'GET', headers: Object.assign({ 'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36', 'Accept-Language': 'ar,en;q=0.8' }, q.headers || {}), body: q.method === 'POST' ? q.body : undefined });
    st = r.status; txt = (await r.text()).slice(0, 3000000);
  } catch (e) { txt = String(e && e.message); }
  if (win) win.webContents.executeJavaScript('window.__kaHttp&&window.__kaHttp(' + JSON.stringify(q.id) + ',' + st + ',' + JSON.stringify(txt) + ')').catch(() => {});
}

/* تسجيل الدخول (OpenRouter عبر Google): يُفتح في المتصفح، ويعود الرمز إلى خادم محلي مؤقت */
let authSrv = null;
function kaAuth(raw) {
  let q; try { q = JSON.parse(raw); } catch (e) { return; }
  if (!/^[\w-]{20,200}$/.test(q.challenge || '') || !/^[\w-]{1,100}$/.test(q.state || '')) return;
  try { if (authSrv) authSrv.close(); } catch (e) {}
  const http = require('http');
  authSrv = http.createServer((req, res) => {
    const u = new URL(req.url, 'http://localhost');
    if (u.pathname !== '/cb') { res.writeHead(404); res.end(); return; }
    const code = u.searchParams.get('code') || '', st = u.searchParams.get('state') || '';
    res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' });
    res.end('<!doctype html><meta charset="utf-8"><body style="font-family:sans-serif;text-align:center;padding:40px;direction:rtl"><h2>تمّ تسجيل الدخول ✓</h2><p>ارجع إلى تطبيق خادم العترة، ويمكنك إغلاق هذه الصفحة.</p></body>');
    if (/^[\w.~-]{4,400}$/.test(code) && win) { win.webContents.executeJavaScript('window.__kaAuth&&window.__kaAuth(' + JSON.stringify(code) + ',' + JSON.stringify(st) + ')').catch(() => {}); if (win.isMinimized()) win.restore(); win.show(); win.focus(); }
    setTimeout(() => { try { authSrv.close(); } catch (e) {} authSrv = null; }, 500);
  });
  authSrv.listen(0, '127.0.0.1', () => {
    const port = authSrv.address().port;
    const url = 'https://openrouter.ai/auth?callback_url=' + encodeURIComponent('http://localhost:' + port + '/cb') + '&code_challenge=' + q.challenge + '&code_challenge_method=S256&state=' + q.state;
    shell.openExternal(url);
  });
  setTimeout(() => { try { if (authSrv) authSrv.close(); } catch (e) {} authSrv = null; }, 15 * 60 * 1000);
}

function create() {
  win = new BrowserWindow({
    width: 470, height: 880, minWidth: 380, minHeight: 600, title: NAME, icon: ICON,
    backgroundColor: '#0b4a3a', show: !startHidden, autoHideMenuBar: true,
    webPreferences: { backgroundThrottling: false, contextIsolation: true, nodeIntegration: false, spellcheck: false }
  });
  win.removeMenu();
  win.loadFile(path.join(__dirname, 'app', 'index.html'));
  win.webContents.setWindowOpenHandler(({ url }) => { if (/^https?:/i.test(url)) shell.openExternal(url); return { action: 'deny' }; });
  win.webContents.on('will-navigate', (e, url) => { if (!url.startsWith('file:')) { e.preventDefault(); if (/^https?:/i.test(url)) shell.openExternal(url); } });
  win.webContents.on('did-finish-load', () => win.webContents.executeJavaScript(HOOK).catch(() => {}));
  win.webContents.on('console-message', (e, level, message) => {
    const msg = typeof message === 'string' ? message : (e && e.message);
    if (typeof msg === 'string' && msg.startsWith('KA_ADHAN:')) onAdhan(msg.slice(9));
    if (typeof msg === 'string' && msg.startsWith('KA_ALARM:')) onAlarm(msg.slice(9));
    if (typeof msg === 'string' && msg.startsWith('KA_UPDATE:')) doUpdate();
    if (typeof msg === 'string' && msg === 'KA_UPDCHECK') checkUpdate(true);
    if (typeof msg === 'string' && msg.startsWith('KA_HTTP:')) kaHttp(msg.slice(8));
    if (typeof msg === 'string' && msg.startsWith('KA_AUTH:')) kaAuth(msg.slice(8));
    if (typeof msg === 'string' && (msg === 'KA_BETA:1' || msg === 'KA_BETA:0')) { try { if (msg.endsWith('1')) fs.writeFileSync(flagFile('beta'), '1'); else if (fs.existsSync(flagFile('beta'))) fs.unlinkSync(flagFile('beta')); } catch (er) {} }
  });
  win.on('page-title-updated', e => e.preventDefault());
  win.on('close', e => {
    if (quitting) return;
    e.preventDefault(); win.hide();
    if (once('hint-tray')) {
      try { new Notification({ title: NAME + ' ما زال يعمل', body: 'سيُرفع الأذان في وقته. لفتحه اضغط أيقونته بجوار الساعة، وللخروج اختر «خروج» منها.', icon: ICON }).show(); } catch (e2) {}
    }
  });
}


/* ===== التحديث من داخل التطبيق ===== */
const LATEST = 'https://alariqyaljryh5-code.github.io/khadim-alitra-site/latest.json';
const DL_PREFIX = 'https://github.com/alariqyaljryh5-code/khadim-alitra-site/releases/download/';
const MY_CODE = (() => { try { return require('./package.json').khadimCode || 0; } catch (e) { return 0; } })();
let LAST = null, UPDATING = false;
function toPage(o) { if (win) win.webContents.executeJavaScript('window.__kaUpd&&window.__kaUpd(' + JSON.stringify(o) + ')').catch(() => {}); }
async function checkUpdate(manual) {
  try {
    let j = null;
    if (fs.existsSync(flagFile('beta'))) { try { const rb = await net.fetch(LATEST.replace('latest.json', 'latest-beta.json') + '?t=' + Date.now(), { cache: 'no-store' }); if (rb.ok) j = await rb.json(); } catch (er) { j = null; } }
    if (!j || typeof j.code !== 'number') { const r = await net.fetch(LATEST + '?t=' + Date.now(), { cache: 'no-store' }); j = await r.json(); }
    LAST = j;
    if (!(j.code > MY_CODE)) { if (manual) toPage({ state: 'latest' }); return; }
    if (manual || once('upd-notified-' + j.code)) {
      const n = new Notification({ title: 'تحديث جديد: ' + NAME + ' ' + j.v, body: ((j.notes || [])[0] || '') + '\nاضغط لتنزيله وتثبيته.', icon: ICON });
      n.on('click', () => { showWin(); if (win) win.webContents.executeJavaScript("location.hash='#x-update'").catch(() => {}); });
      n.show();
    }
  } catch (e) { if (manual) toPage({ state: 'error', msg: 'تعذّر الوصول إلى خادم التحديث.' }); }
}
function pickFile(j) {
  const f = j.files || {};
  if (process.platform === 'win32') return { kind: 'exe', f: f.exe };
  if (process.env.APPIMAGE) return { kind: 'appimage', f: f.appimage };
  return { kind: 'deb', f: f.deb };
}
async function doUpdate() {
  if (UPDATING) return; UPDATING = true;
  try {
    if (!LAST) await checkUpdate(false);
    const j = LAST; if (!j || !(j.code > MY_CODE)) { toPage({ state: 'latest' }); return; }
    const { kind, f } = pickFile(j);
    if (!f || typeof f.url !== 'string' || !f.url.startsWith(DL_PREFIX) || !/^[0-9a-f]{64}$/.test(f.sha256 || '')) { toPage({ state: 'error', msg: 'لا يوجد ملف تحديث لهذا النظام.' }); return; }
    const res = await net.fetch(f.url);
    if (!res.ok) throw new Error('http ' + res.status);
    const total = +res.headers.get('content-length') || f.size || 0, rd = res.body.getReader(), parts = [], h = crypto.createHash('sha256');
    let got = 0, lastP = -1;
    for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(Buffer.from(value)); h.update(value); got += value.length; const p = total ? Math.floor(got * 100 / total) : 0; if (p !== lastP) { lastP = p; toPage({ state: 'run', p }); } }
    if (h.digest('hex') !== f.sha256) { toPage({ state: 'error', msg: 'الملف المنزّل لا يطابق بصمة الإصدار، فلم يُثبَّت. حاول مجدداً.' }); return; }
    const buf = Buffer.concat(parts);
    if (kind === 'appimage') {
      const cur = process.env.APPIMAGE, tmp = cur + '.new';
      fs.writeFileSync(tmp, buf, { mode: 0o755 }); fs.renameSync(tmp, cur);
      toPage({ state: 'done', msg: 'تمّ التحديث، يُعاد تشغيل التطبيق الآن.' });
      setTimeout(() => { quitting = true; app.relaunch(); app.exit(0); }, 1500);
    } else if (kind === 'exe') {
      const out = path.join(app.getPath('temp'), 'KhadimAlitra-Setup-' + j.v + '.exe');
      fs.writeFileSync(out, buf);
      toPage({ state: 'done', msg: 'يُفتح برنامج التثبيت الآن، ويُغلق التطبيق ليُستبدل بالإصدار الجديد.' });
      setTimeout(async () => { await shell.openPath(out); quitting = true; app.quit(); }, 1500);
    } else {
      const out = path.join(app.getPath('downloads'), 'KhadimAlitra-' + j.v + '.deb');
      fs.writeFileSync(out, buf);
      toPage({ state: 'done', msg: 'نُزّل ملف التحديث إلى مجلد التنزيلات، ويُفتح الآن في مثبّت البرامج. أكمل التثبيت ثم أعد فتح التطبيق.' });
      shell.openPath(out);
    }
  } catch (e) { toPage({ state: 'error', msg: 'تعذّر تنزيل التحديث، تحقق من الاتصال وحاول مجدداً.' }); }
  finally { UPDATING = false; }
}

function buildMenu() {
  if (!tray) return;
  tray.setContextMenu(Menu.buildFromTemplate([
    { label: 'فتح ' + NAME, click: showWin },
    { label: 'إيقاف الأذان', click: stopAdhan },
    { label: 'التحقق من التحديثات', click: () => checkUpdate(true) },
    { type: 'separator' },
    { label: 'التشغيل مع بدء الحاسوب', type: 'checkbox', checked: getAutostart(), click: m => setAutostart(m.checked) },
    { type: 'separator' },
    { label: 'خروج', click: () => { quitting = true; app.quit(); } }
  ]));
}

if (!app.requestSingleInstanceLock()) {
  app.quit();
} else {
  app.on('second-instance', showWin);
  app.whenReady().then(() => {
    if (once('first-run')) setAutostart(true);
    create();
    setTimeout(() => checkUpdate(false), 30000); setInterval(() => checkUpdate(false), 6 * 3600 * 1000);
    try { tray = new Tray(path.join(__dirname, 'tray.png')); tray.setToolTip(NAME); tray.on('click', showWin); buildMenu(); } catch (e) {}
  });
  app.on('before-quit', () => { quitting = true; });
  app.on('window-all-closed', () => { /* يبقى يعمل بجوار الساعة */ });
  app.on('activate', showWin);
}
