// Rede primeiro, para as atualizações chegarem logo; sem rede, usa a última cópia.
const C='escutas-v3',BASICO=['./','icone.png','letras/alegreya-400-ext.woff2','letras/alegreya-400.woff2','letras/alegreya-500-ext.woff2','letras/alegreya-500.woff2','letras/alegreya-700-ext.woff2','letras/alegreya-700.woff2','letras/jost-400-ext.woff2','letras/jost-400.woff2'];
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(BASICO.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k.startsWith('escutas-')&&k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
const limite=(p,ms)=>new Promise((ok,no)=>{const t=setTimeout(()=>no(new Error('demorou')),ms);p.then(r=>{clearTimeout(t);ok(r)},no)});
self.addEventListener('fetch',e=>{
  const q=e.request,u=new URL(q.url);if(q.method!=='GET')return;
  const raiz=new URL('./',location).pathname;
  if(q.mode==='navigate'){
    if(u.pathname!==raiz&&u.pathname!==raiz+'index.html')return;
    const rede=fetch(u.href,{cache:'no-cache'}).then(async r=>{if(r.ok&&r.type==='basic')await(await caches.open(C)).put('./',r.clone());return r});
    e.waitUntil(rede.catch(()=>{}));
    e.respondWith(limite(rede,4000).then(async r=>r.ok?r:(await caches.match('./'))||r).catch(async()=>(await caches.match('./'))||rede));
  }else if(u.origin===location.origin){
    e.respondWith(caches.match(q).then(h=>h||fetch(q).then(async r=>{if(r.ok||r.type==='opaque')await(await caches.open(C)).put(q,r.clone());return r})));
  }});
