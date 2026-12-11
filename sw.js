// Licitaciones: funciona sin conexión mostrando los últimos datos descargados
const C='lic-v1', SHELL=['./','index.html','manifest.webmanifest','icons/icon-192.png','icons/icon-180.png'];
self.addEventListener('install',e=>{e.waitUntil(caches.open(C).then(c=>c.addAll(SHELL)));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==C).map(x=>caches.delete(x)))));self.clients.claim()});
self.addEventListener('fetch',e=>{
  const u=new URL(e.request.url);
  if(e.request.method!=='GET'||u.origin!==location.origin)return;
  // red primero (datos y página), caché si no hay conexión
  e.respondWith(fetch(e.request).then(r=>{const cp=r.clone();const key=u.pathname.endsWith('data.json')?'data.json':e.request;caches.open(C).then(c=>c.put(key,cp));return r})
    .catch(()=>caches.match(u.pathname.endsWith('data.json')?'data.json':e.request).then(r=>r||caches.match('index.html'))));
});
