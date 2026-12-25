// Guarda a última versão da página para abrir sem rede (wifi de hospital).
// Com rede, sempre busca a versão nova; sem rede, usa a guardada.
const CACHE = "artigos-v1";

self.addEventListener("install", (e) => {
  self.skipWaiting();
  e.waitUntil(caches.open(CACHE).then((c) => c.add("/")));
});

self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));

self.addEventListener("fetch", (e) => {
  const url = new URL(e.request.url);
  if (e.request.method !== "GET" || url.origin !== location.origin || url.pathname !== "/") return;
  e.respondWith(
    fetch(e.request)
      .then((resp) => {
        if (!resp.ok) return caches.match("/").then((guardada) => guardada || resp);
        const copia = resp.clone();
        caches.open(CACHE).then((c) => c.put("/", copia));
        return resp;
      })
      .catch(() => caches.match("/"))
  );
});
