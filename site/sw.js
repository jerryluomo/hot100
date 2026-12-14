// 离线缓存：第一次联网打开时把所有文件存到本机，之后断网也能完整使用。
// APP_VERSION 由 build/build.py 根据文件内容自动更新；文件一变，浏览器就会下载新版本。
const APP_VERSION = '30235b4a9f';
const PYODIDE_VERSION = '314.0.8';
const APP_CACHE = 'h100-app-' + APP_VERSION;
const PY_CACHE = 'h100-pyodide-' + PYODIDE_VERSION;

const APP_FILES = [
  './', './index.html', './app.css', './app.js', './editor.js', './worker.js', './harness.py',
  './problems.json', './manifest.webmanifest',
  './icons/icon-192.png', './icons/icon-512.png', './icons/apple-touch-icon.png',
];
const PY_FILES = [
  './pyodide/pyodide.mjs', './pyodide/pyodide.asm.mjs', './pyodide/pyodide.asm.wasm',
  './pyodide/python_stdlib.zip', './pyodide/pyodide-lock.json',
];
const GROUPS = [[APP_CACHE, APP_FILES], [PY_CACHE, PY_FILES]];
const TOTAL = APP_FILES.length + PY_FILES.length;

const abs = (f) => new URL(f, self.registration.scope).href;

async function broadcast(msg) {
  const clients = await self.clients.matchAll({ includeUncontrolled: true, type: 'window' });
  for (const c of clients) c.postMessage(msg);
}

async function countCached() {
  let done = 0;
  for (const [name, files] of GROUPS) {
    const cache = await caches.open(name);
    for (const f of files) if (await cache.match(abs(f))) done++;
  }
  return done;
}

self.addEventListener('install', (event) => {
  event.waitUntil((async () => {
    let done = 0;
    for (const [name, files] of GROUPS) {
      const cache = await caches.open(name);
      for (const f of files) {
        const url = abs(f);
        if (!(await cache.match(url))) {
          const res = await fetch(url, { cache: 'reload' });
          if (!res.ok) throw new Error(f + ' 下载失败：HTTP ' + res.status);
          await cache.put(url, res);
        }
        done++;
        broadcast({ type: 'progress', done, total: TOTAL, version: APP_VERSION });
      }
    }
    await self.skipWaiting();
  })());
});

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    const keep = new Set([APP_CACHE, PY_CACHE]);
    for (const name of await caches.keys()) {
      if (name.startsWith('h100-') && !keep.has(name)) await caches.delete(name);
    }
    await self.clients.claim();
    const done = await countCached();
    broadcast({ type: 'status', done, total: TOTAL, version: APP_VERSION, failed: done < TOTAL });
  })());
});

self.addEventListener('message', (event) => {
  if (event.data && event.data.type === 'status') {
    event.waitUntil(countCached().then((done) => {
      event.source && event.source.postMessage({ type: 'status', done, total: TOTAL, version: APP_VERSION, failed: done < TOTAL });
    }));
  }
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  event.respondWith((async () => {
    const hit = await caches.match(req, { ignoreSearch: true });
    if (hit) return hit;
    if (req.mode === 'navigate') {
      const shell = await caches.match(abs('./index.html'));
      if (shell) return shell;
    }
    try {
      return await fetch(req);
    } catch (err) {
      return new Response('离线状态下无法获取：' + url.pathname, {
        status: 503,
        headers: { 'Content-Type': 'text/plain; charset=utf-8' },
      });
    }
  })());
});
