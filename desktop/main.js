// خادم العترة — نسخة الحاسوب (ويندوز ولينكس)
const { app, BrowserWindow, Tray, Menu, Notification, shell } = require('electron');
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
function stopAdhan() { if (win) win.webContents.executeJavaScript('try{window.__AU&&window.__AU.pause()}catch(e){}').catch(() => {}); }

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

function buildMenu() {
  if (!tray) return;
  tray.setContextMenu(Menu.buildFromTemplate([
    { label: 'فتح ' + NAME, click: showWin },
    { label: 'إيقاف الأذان', click: stopAdhan },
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
    try { tray = new Tray(path.join(__dirname, 'tray.png')); tray.setToolTip(NAME); tray.on('click', showWin); buildMenu(); } catch (e) {}
  });
  app.on('before-quit', () => { quitting = true; });
  app.on('window-all-closed', () => { /* يبقى يعمل بجوار الساعة */ });
  app.on('activate', showWin);
}
