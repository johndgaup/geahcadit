// VERSION settes av versjon.sh. Den må endres ved hver utgivelse, ellers får ikke telefonene den nye appen.
const VERSION='geahcadit-ce60dd40e9';
const NEED=['./','index.html','manifest.webmanifest'],EXTRA=['kart.js','font.woff2','font-ext.woff2','icon-180.png','icon-192.png','icon-512.png'];
const get=f=>new Request(f,{cache:'reload'});
self.addEventListener('install',e=>e.waitUntil(caches.open(VERSION).then(async c=>{await c.addAll(NEED.map(get));await Promise.allSettled(EXTRA.map(f=>c.add(get(f))))})));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('geahcadit-')&&k!==VERSION).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{if(e.request.method!=='GET'||new URL(e.request.url).origin!==location.origin)return;
  e.respondWith(caches.open(VERSION).then(async c=>await c.match(e.request,{ignoreSearch:true})||(e.request.mode==='navigate'&&await c.match('./'))||fetch(e.request)))});
