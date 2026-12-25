// 一度読んだページ・画像を保存して、電波がなくても開けるようにする
const C = "suzu-mokeke-v1.7.0";
// 保存するときも、ブラウザの一時保存ではなくサーバーの最新を確かめる
const fresh = u => new Request(u, {cache: "no-cache"});
self.addEventListener("install", e => { e.waitUntil(caches.open(C).then(c => c.addAll(["./", "index.html", "manifest.webmanifest", "icon-192.png"].map(fresh))).catch(() => {})); self.skipWaiting(); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith("suzu-mokeke-") && k !== C).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const r = e.request; if (r.method !== "GET") return;
  if (new URL(r.url).pathname.endsWith("/version.json")) return;   // 版の番号は保存せず、いつもサーバーに聞く
  // ページは必ずサーバーの最新を確かめる（オフラインなら保存分）、画像やフォントは保存分を優先
  if (r.mode === "navigate") {
    e.respondWith(fetch(r.url, {cache: "no-cache"}).then(res => {
      if (res.ok) { const cp = res.clone(); e.waitUntil(caches.open(C).then(c => c.put("index.html", cp))); }
      return res;
    }).catch(() => caches.match("index.html").then(m => m || caches.match("./"))));
    return;
  }
  e.respondWith(caches.match(r).then(m => m || fetch(r).then(res => { if (res.ok || res.type === "opaque") { const cp = res.clone(); caches.open(C).then(c => c.put(r, cp)); } return res; })));
});
