// 在后台线程里运行 Pyodide（WebAssembly 版 CPython），写出死循环也不会卡住页面：
// 主线程发现超时会直接结束这个 Worker 并重新创建。
import { loadPyodide } from './pyodide/pyodide.mjs';

const base = new URL('./', import.meta.url).href;

// 万一浏览器没有让 Service Worker 接管 Worker 里的请求，就自己先查离线缓存
const netFetch = self.fetch.bind(self);
self.fetch = async (input, init) => {
  try {
    if (self.caches) {
      const hit = await caches.match(input, { ignoreSearch: true });
      if (hit) return hit;
    }
  } catch (_) { /* 忽略，走网络 */ }
  return netFetch(input, init);
};

let harness = null;

async function init() {
  const py = await loadPyodide({ indexURL: base + 'pyodide/', stdout: () => {}, stderr: () => {} });
  const src = await (await fetch(base + 'harness.py')).text();
  py.FS.mkdirTree('/app');
  py.FS.writeFile('/app/harness.py', src);
  py.runPython("import sys; sys.path.insert(0, '/app'); import harness");
  harness = py.pyimport('harness');
  // 预热：第一次真正运行时就不用再导入标准库了
  harness.run('class Solution:\n    def f(self, x):\n        return x\n',
    '{"kind":"func","func":"f","params":["any"],"ret":"any"}', '[{"a":[1],"e":1}]', 'run');
  return py.runPython('import sys; sys.version.split()[0]');
}

const ready = init();
ready.then(
  (version) => postMessage({ type: 'ready', version }),
  (err) => postMessage({ type: 'fatal', error: String((err && err.stack) || err) }),
);

self.onmessage = async (e) => {
  const m = e.data || {};
  if (m.type !== 'run') return;
  try {
    await ready;
    const result = harness.run(m.code, m.spec, m.tests, m.mode);
    postMessage({ type: 'result', id: m.id, result });
  } catch (err) {
    postMessage({ type: 'result', id: m.id, error: String((err && err.message) || err) });
  }
};
