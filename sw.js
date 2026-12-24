// MONEY LOG v1.03: caché versionada y sustitución del antiguo Service Worker.
const CACHE = 'moneylog-v103-r2-scope';
const CORE = ['./index.html','./styles.css?v=103r1','./app.js?v=103r1','./manifest.webmanifest?v=103r1','./icon.svg?v=103r1','./icon-192.png?v=103r1','./icon-512.png?v=103r1','./icon-180.png?v=103r1'];
const APP_SCOPE = new URL(self.registration.scope);
self.addEventListener('install', event => {event.waitUntil(caches.open(CACHE).then(cache => cache.addAll(CORE)));self.skipWaiting();});
self.addEventListener('activate', event => { event.waitUntil(self.clients.claim()); });
self.addEventListener('fetch',event=>{
  const url=new URL(event.request.url);
  if(event.request.method!=='GET'||url.origin!==APP_SCOPE.origin||!url.pathname.startsWith(APP_SCOPE.pathname))return;
  if(event.request.mode==='navigate'){
    event.respondWith(fetch(new Request(event.request,{cache:'no-store'})).then(response=>{
      if(response.ok){const copy=response.clone();event.waitUntil(caches.open(CACHE).then(cache=>cache.put(new URL('./index.html',APP_SCOPE).href,copy)));}
      return response;
    }).catch(()=>caches.open(CACHE).then(cache=>cache.match(new URL('./index.html',APP_SCOPE).href)).then(cached=>cached||Response.error())));
  }else{
    event.respondWith(caches.open(CACHE).then(cache=>cache.match(event.request)).then(cached=>cached||fetch(event.request).then(response=>{
      if(response.ok){const copy=response.clone();event.waitUntil(caches.open(CACHE).then(cache=>cache.put(event.request,copy)));}
      return response;
    })));
  }
});