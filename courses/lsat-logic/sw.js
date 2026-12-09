// Retirement worker: only this legacy course scope is affected.
const legacyPrefix='lsat-mastery-course-';
self.addEventListener('install',event=>event.waitUntil(self.skipWaiting()));
self.addEventListener('activate',event=>event.waitUntil((async()=>{
  for(const name of await caches.keys())if(name.startsWith(legacyPrefix))await caches.delete(name);
  await self.clients.claim();
})()));
self.addEventListener('fetch',event=>{
  const url=new URL(event.request.url),scope=new URL(self.registration.scope);
  if(event.request.mode!=='navigate'||url.origin!==scope.origin||!url.pathname.startsWith(scope.pathname))return;
  // Use HTML rather than an HTTP redirect so the original fragment survives.
  const body='<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Course moved</title><link rel="canonical" href="/Law-School-Mastery/"><h1>This course has moved</h1><p><a id="course-link" href="/Law-School-Mastery/">Continue to Logic &amp; Reasoning Mastery</a></p><script>const target=new URL("/Law-School-Mastery/",location.origin);target.hash=location.hash;document.getElementById("course-link").href=target.href;location.replace(target.href);</script></html>';
  event.respondWith(new Response(body,{headers:{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store'}}));
});
