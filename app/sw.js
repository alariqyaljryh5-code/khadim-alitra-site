const CACHE='ka-888f3e90';
const SHELL=['./','./index.html','./manifest.webmanifest','./icons/apple-touch-icon.png','./icons/icon-192.png','./icons/icon-512.png','./alarm/chimes.m4a','./alarm/crystal.m4a','./alarm/birds.m4a','./alarm/pulse.m4a','./alarm/classic.m4a','./alarm/voice.m4a','./alarm/check.m4a','./qasaid.js','./kids.js'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(CACHE).then(c=>c.addAll(SHELL)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('ka-')&&k!==CACHE).map(k=>caches.delete(k)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
  const r=e.request;if(r.method!=='GET')return;
  const u=new URL(r.url);if(u.origin!==location.origin||u.pathname.indexOf('/adhan/')>=0)return;
  if(r.mode==='navigate'){
    e.respondWith(caches.match('./index.html').then(c=>{
      const net=fetch(r).then(res=>{if(res.ok){const cp=res.clone();caches.open(CACHE).then(ca=>ca.put('./index.html',cp))}return res}).catch(()=>c);
      return c||net;}));
    return;}
  e.respondWith(caches.match(r).then(c=>c||fetch(r).then(res=>{if(res.ok&&u.pathname.indexOf('/app/')>=0){const cp=res.clone();caches.open(CACHE).then(ca=>ca.put(r,cp))}return res})));
});
