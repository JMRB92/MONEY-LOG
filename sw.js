// MONEY LOG v1.03: caché versionada y sustitución del antiguo Service Worker.
const CACHE = 'moneylog-v103-r1';
const CORE = ['./index.html','./styles.css?v=103r1','./app.js?v=103r1','./manifest.webmanifest?v=103r1','./icon.svg?v=103r1','./icon-192.png?v=103r1','./icon-512.png?v=103r1','./icon-180.png?v=103r1'];
self.addEventListener('install', event => {event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(CORE)));self.skipWaiting();});
self.addEventListener('activate', event => {event.waitUntil(caches.keys().then(keys=>Promise.all(keys.filter(k=>k.startsWith('moneylog-')&&k!==CACHE).map(k=>caches.delete(k)))));self.clients.claim();});
self.addEventListener('fetch',event=>{
  const url=new URL(event.request.url);
  if(event.request.method!=='GET'||url.origin!==self.location.origin)return;
  if(event.request.mode==='navigate'){
    event.respondWith(fetch(new Request(event.request,{cache:'no-store'})).then(response=>{if(response.ok){const copy=response.clone();event.waitUntil(caches.open(CACHE).then(cache=>cache.put('./index.html',copy)));}return response;}).catch(async()=>await caches.match('./index.html')||Response.error()));
  }else{
    event.respondWith(caches.match(event.request).then(cached=>cached||fetch(event.request).then(response=>{if(response.ok){const copy=response.clone();event.waitUntil(caches.open(CACHE).then(cache=>cache.put(event.request,copy)));}return response;})));
  }
});
