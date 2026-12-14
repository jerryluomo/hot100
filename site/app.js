import { Editor, escapeHtml as esc, highlight } from './editor.js';

const $ = (sel, root = document) => root.querySelector(sel);
const view = $('#view');

// ------------------------------------------------------------------ 本地存储
const store = {
  get(k, d) {
    try {
      const v = localStorage.getItem('h100:' + k);
      return v == null ? d : JSON.parse(v);
    } catch (_) { return d; }
  },
  set(k, v) { try { localStorage.setItem('h100:' + k, JSON.stringify(v)); } catch (_) { /* 存储已满或被禁用 */ } },
  del(k) { try { localStorage.removeItem('h100:' + k); } catch (_) { /* ignore */ } },
};

const darkMQ = matchMedia('(prefers-color-scheme: dark)');
const narrowMQ = matchMedia('(max-width: 899px)');
const coarseMQ = matchMedia('(pointer: coarse)');
const settings = Object.assign({ font: innerWidth >= 700 ? 15 : 14, theme: 'auto', kbar: 'auto', hl: 'on' }, store.get('settings', {}));
let status = store.get('status', {});   // 题号 -> 'ac' | 'tried'

function applySettings() {
  document.documentElement.style.setProperty('--code-size', settings.font + 'px');
  const t = settings.theme === 'auto' ? (darkMQ.matches ? 'dark' : 'light') : settings.theme;
  document.documentElement.dataset.theme = t;
  document.querySelectorAll('.ed').forEach((e) => e.classList.toggle('plain', settings.hl === 'off'));
  const fv = $('#fontVal');
  if (fv) fv.textContent = settings.font;
}
function saveSettings() { store.set('settings', settings); applySettings(); }
darkMQ.addEventListener('change', applySettings);
applySettings();

function setStatus(id, s) {
  if (status[id] === 'ac') return;
  status[id] = s;
  store.set('status', status);
}

// ------------------------------------------------------------------ 提示条
const toastEl = $('#toast');
let toastTimer = 0;
function toast(msg, actionLabel, action, ms = 3500) {
  toastEl.innerHTML = `<span>${esc(msg)}</span>` + (actionLabel ? `<button>${esc(actionLabel)}</button>` : '');
  if (actionLabel) toastEl.querySelector('button').onclick = () => { hide(); action(); };
  toastEl.classList.add('show');
  clearTimeout(toastTimer);
  function hide() { toastEl.classList.remove('show'); }
  if (ms) toastTimer = setTimeout(hide, ms);
}

// ------------------------------------------------------------------ Python 运行环境（Web Worker）
const py = { state: 'loading', version: '', error: '', ms: 0, t0: performance.now() };

class Runner {
  constructor() {
    this.seq = 0;
    this.pending = new Map();
    this.start();
  }

  start() {
    py.state = 'loading';
    py.t0 = performance.now();
    updatePyPill();
    this.ready = new Promise((resolve, reject) => { this._resolve = resolve; this._reject = reject; });
    this.ready.catch(() => {});
    this.w = new Worker('worker.js', { type: 'module' });
    this.w.onmessage = (e) => {
      const m = e.data || {};
      if (m.type === 'ready') {
        py.state = 'ready';
        py.version = m.version;
        py.ms = performance.now() - py.t0;
        updatePyPill();
        this._resolve();
      } else if (m.type === 'fatal') {
        this._fail(m.error);
      } else if (m.type === 'result') {
        const p = this.pending.get(m.id);
        if (!p) return;
        this.pending.delete(m.id);
        clearTimeout(p.timer);
        p.resolve(m);
        if (m.error && /fatal/i.test(m.error)) this.restart();
      }
    };
    this.w.onerror = (e) => {
      e.preventDefault?.();
      if (py.state === 'loading') this._fail(e.message || 'Worker 启动失败');
      else this.restart({ crashed: true });
    };
  }

  _fail(msg) {
    py.state = 'error';
    py.error = String(msg || '未知错误');
    updatePyPill();
    this._reject(new Error(py.error));
  }

  restart(reason = { crashed: true }) {
    try { this.w.terminate(); } catch (_) { /* ignore */ }
    for (const p of this.pending.values()) {
      clearTimeout(p.timer);
      p.resolve(reason);
    }
    this.pending.clear();
    this.start();
  }

  stop() { this.restart({ stopped: true }); }

  async run(payload, timeoutMs) {
    await this.ready;
    const id = ++this.seq;
    return new Promise((resolve) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        resolve({ timeout: true, limit: timeoutMs });
        this.restart();
      }, timeoutMs);
      this.pending.set(id, { resolve, timer });
      this.w.postMessage({ type: 'run', id, ...payload });
    });
  }
}

function updatePyPill() {
  const pill = $('#pyPill');
  pill.dataset.s = py.state === 'ready' ? 'ok' : py.state === 'error' ? 'err' : 'loading';
  pill.title = py.state === 'ready' ? `Python ${py.version} 已就绪` : py.state === 'error' ? 'Python 加载失败，点击查看' : 'Python 加载中…';
  updateAbout();
  if (cur && !cur.busy && cur.idle) consoleIdle();
}

// ------------------------------------------------------------------ 离线缓存（Service Worker）
const off = { state: 'loading', done: 0, total: 0, note: '', version: '' };

function updateOffPill() {
  const pill = $('#offPill');
  pill.dataset.s = off.state === 'ok' ? 'ok' : off.state === 'err' ? 'err' : 'loading';
  pill.title = off.state === 'ok' ? '已可离线使用' : off.state === 'err' ? '离线缓存不可用，点击查看' :
    off.total ? `正在缓存 ${off.done}/${off.total}` : '正在准备离线缓存…';
  updateAbout();
}

async function setupServiceWorker() {
  if (!('serviceWorker' in navigator)) {
    off.state = 'err';
    off.note = location.protocol === 'file:' ? '直接打开本地文件时无法离线缓存，需要通过 http(s) 访问。' : '这个浏览器不支持离线缓存（Service Worker）。';
    updateOffPill();
    return;
  }
  const hadController = !!navigator.serviceWorker.controller;
  navigator.serviceWorker.addEventListener('message', (e) => {
    const m = e.data || {};
    if (m.type === 'progress' || m.type === 'status') {
      off.done = m.done;
      off.total = m.total;
      off.version = m.version || off.version;
      off.state = m.done >= m.total ? 'ok' : (m.type === 'status' && m.failed ? 'err' : 'loading');
      if (m.failed) off.note = '有文件没有缓存成功，请在联网时重新打开一次。';
      updateOffPill();
    }
  });
  let refreshing = false;
  navigator.serviceWorker.addEventListener('controllerchange', () => {
    if (hadController && !refreshing) {
      toast('已下载新版本', '立即刷新', () => { refreshing = true; location.reload(); }, 0);
    }
  });
  try {
    const reg = await navigator.serviceWorker.register('sw.js');
    reg.addEventListener('updatefound', () => {
      off.state = 'loading';
      updateOffPill();
    });
    if (navigator.onLine) reg.update().catch(() => {});
    const ready = await navigator.serviceWorker.ready;
    ready.active?.postMessage({ type: 'status' });
  } catch (err) {
    off.state = 'err';
    off.note = '离线缓存注册失败：' + (err && err.message);
    updateOffPill();
  }
}

// ------------------------------------------------------------------ 题库
let DATA = null;
const BYID = new Map();
const ORDER = [];

async function loadData() {
  const res = await fetch('problems.json');
  if (!res.ok) throw new Error('HTTP ' + res.status);
  DATA = await res.json();
  for (const p of DATA.problems) {
    BYID.set(p.id, p);
    ORDER.push(p.id);
  }
}

// ------------------------------------------------------------------ 文本格式化
function inlineMd(s) {
  return esc(s)
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
}

function md(src) {
  let html = '';
  src.split(/```[a-z]*\n([\s\S]*?)```/).forEach((part, i) => {
    if (i % 2) {
      html += `<pre class="code">${highlight(part.replace(/\n$/, ''))}</pre>`;
      return;
    }
    for (const block of part.split(/\n\s*\n/)) {
      const lines = block.split('\n').filter((l) => l.trim());
      let k = 0;
      while (k < lines.length) {
        if (/^\s*[-*] /.test(lines[k])) {
          const items = [];
          while (k < lines.length && /^\s*[-*] /.test(lines[k])) items.push(lines[k++].replace(/^\s*[-*] /, ''));
          html += '<ul>' + items.map((x) => `<li>${inlineMd(x)}</li>`).join('') + '</ul>';
        } else if (/^\s*\d+\. /.test(lines[k])) {
          const items = [];
          while (k < lines.length && /^\s*\d+\. /.test(lines[k])) items.push(lines[k++].replace(/^\s*\d+\. /, ''));
          html += '<ol>' + items.map((x) => `<li>${inlineMd(x)}</li>`).join('') + '</ol>';
        } else {
          const ps = [];
          while (k < lines.length && !/^\s*([-*]|\d+\.) /.test(lines[k])) ps.push(lines[k++]);
          html += `<p>${ps.map(inlineMd).join('<br>')}</p>`;
        }
      }
    }
  });
  return html;
}

const MAX_SHOW = 3000;
function clip(s) {
  return s.length > MAX_SHOW ? s.slice(0, MAX_SHOW) + `…（共 ${s.length} 个字符，已截断）` : s;
}

function fmt(v, p) {
  const floaty = p && (p.spec.compare === 'float' || p.spec.compare === 'float_list');
  const s = JSON.stringify(v, (k, x) => (floaty && typeof x === 'number' ? Number(x.toFixed(5)) : x));
  if (s === undefined) return 'undefined';
  if (floaty && typeof v === 'number') return v.toFixed(5);
  return s;
}

function formatInput(p, args) {
  if (p.spec.kind === 'design') return fmt(args[0]) + '\n' + fmt(args[1]);
  return p.inputs.map((n, i) => `${n} = ${fmt(args[i])}`).join(', ');
}

const DIFF_CLS = { 简单: 'easy', 中等: 'medium', 困难: 'hard' };
const COMPARE_NOTE = {
  sorted: '返回顺序不限。',
  unordered: '列表中各项的顺序不限。',
  unordered_deep: '外层列表和每个子列表内部的顺序都不限。',
  float: '与预期结果误差在 1e-5 以内即可。',
  float_list: '数值与预期结果误差在 1e-5 以内即可。',
  palindrome: '返回任意一个最长回文子串都算对，这里显示的是其中一个。',
  min_window: '长度相同的最短子串返回任意一个都算对。',
  balanced_bst: '任意一棵满足条件的平衡二叉搜索树都算对，这里显示的是其中一种。',
};

// ------------------------------------------------------------------ 首页
const homeState = { q: '', filter: 'all', scroll: 0 };

function showHome() {
  leaveProblem();
  document.body.dataset.page = 'home';
  $('#backBtn').hidden = true;
  $('#title').textContent = 'Hot 100 离线刷题';
  document.title = 'Hot 100 离线刷题';
  const ps = DATA.problems;
  const ac = ps.filter((p) => status[p.id] === 'ac').length;
  const stat = (d) => {
    const all = ps.filter((p) => p.diff === d);
    return `<span><span class="diff ${DIFF_CLS[d]}">${d}</span> <b>${all.filter((p) => status[p.id] === 'ac').length}</b> / ${all.length}</span>`;
  };
  const last = BYID.get(store.get('last', 0));
  const go = last || ps[0];
  view.innerHTML = `
    <div class="home">
      <div class="card hero">
        <div class="hero-top">
          <div class="hero-num">${ac}<small>/ ${ps.length} 已通过</small></div>
          <a class="btn primary" href="#/p/${go.id}">${last ? `继续：${go.id}. ${esc(go.title)}` : '从第一题开始'}</a>
        </div>
        <div class="bar"><i style="width:${(ac / ps.length) * 100}%"></i></div>
        <div class="diffstats">${stat('简单')}${stat('中等')}${stat('困难')}</div>
      </div>
      <div class="filters">
        <input class="search" id="search" type="search" placeholder="搜索题号或题目名" autocomplete="off" value="${esc(homeState.q)}">
        <div class="seg" role="group" aria-label="筛选">
          <button data-f="all">全部</button><button data-f="todo">未通过</button><button data-f="ac">已通过</button>
        </div>
      </div>
      <div id="cats"></div>
      <div class="foot">题目对应「热题 100」题单，题面、测试用例和题解为本应用重新编写。<br>代码在本机的 Python 里运行，断网也能用。</div>
    </div>`;
  $('#search').addEventListener('input', (e) => { homeState.q = e.target.value; renderCats(); });
  view.querySelectorAll('.seg button').forEach((b) => {
    b.onclick = () => { homeState.filter = b.dataset.f; renderCats(); };
  });
  renderCats();
  requestAnimationFrame(() => window.scrollTo(0, homeState.scroll));
}

function renderCats() {
  view.querySelectorAll('.seg button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.f === homeState.filter)));
  const q = homeState.q.trim().toLowerCase();
  let html = '';
  for (const cat of DATA.cats) {
    const all = DATA.problems.filter((p) => p.cat === cat);
    const shown = all.filter((p) => {
      if (homeState.filter === 'ac' && status[p.id] !== 'ac') return false;
      if (homeState.filter === 'todo' && status[p.id] === 'ac') return false;
      return !q || String(p.id).startsWith(q) || p.title.toLowerCase().includes(q);
    });
    if (!shown.length) continue;
    const acN = all.filter((p) => status[p.id] === 'ac').length;
    html += `<section class="cat"><h2>${esc(cat)}<span>${acN} / ${all.length}</span></h2><div class="card list">` +
      shown.map((p) => {
        const s = status[p.id] || 'none';
        return `<a class="row" href="#/p/${p.id}"><span class="st ${s}">${s === 'ac' ? '✓' : ''}</span>` +
          `<span class="num">${p.id}.</span><span class="t">${esc(p.title)}</span>` +
          `<span class="diff ${DIFF_CLS[p.diff]}">${p.diff}</span></a>`;
      }).join('') + '</div></section>';
  }
  $('#cats').innerHTML = html || '<div class="empty">没有符合条件的题目</div>';
}

// ------------------------------------------------------------------ 做题页
let cur = null;   // { p, ed, busy, idle, saveTimer, ptab }

function leaveProblem() {
  if (!cur) return;
  flushSave();
  if (cur.busy) runner.stop();
  cur = null;
  hideKbar();
}

function flushSave() {
  if (!cur) return;
  clearTimeout(cur.saveTimer);
  const v = cur.ed.value;
  if (v === cur.p.starter) store.del('code:' + cur.p.id);
  else store.set('code:' + cur.p.id, v);
}

function showProblem(p) {
  if (cur && cur.p.id === p.id) return;
  if (document.body.dataset.page === 'home') homeState.scroll = window.scrollY;
  leaveProblem();
  document.body.dataset.page = 'problem';
  window.scrollTo(0, 0);
  store.set('last', p.id);
  $('#backBtn').hidden = false;
  $('#title').textContent = `${p.id}. ${p.title}`;
  document.title = `${p.id}. ${p.title} · Hot 100`;

  view.innerHTML = `
    <div class="pv" data-tab="desc">
      <div class="ptabs" role="tablist">
        <button data-ptab="desc" role="tab">题目</button>
        <button data-ptab="code" role="tab">代码</button>
        <button data-ptab="result" role="tab">结果</button>
      </div>
      <section class="pane left">
        <div class="tabs" role="tablist">
          <button data-ltab="desc" role="tab">题目描述</button>
          <button data-ltab="hints" role="tab">提示</button>
          <button data-ltab="sol" role="tab">题解</button>
        </div>
        <div class="pane-body" id="leftBody"></div>
      </section>
      <section class="pane right">
        <div class="edtools">
          <span class="lang">Python 3</span>
          <button class="btn small" data-font="-1" aria-label="减小字号">A−</button>
          <button class="btn small" data-font="1" aria-label="增大字号">A+</button>
          <button class="btn small" id="resetCode">重置代码</button>
        </div>
        <div class="edscroll"><div id="editor"></div></div>
        <div class="console" id="console">
          <div class="con-head"><span>测试结果</span><span class="grow"></span>
            <button class="icon-btn" id="conToggle" aria-label="折叠/展开结果">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg>
            </button>
          </div>
          <div class="con-body" id="conBody"></div>
        </div>
        <div class="actions">
          <span class="hint">⌘/Ctrl + ' 运行　⌘/Ctrl + Enter 提交</span>
          <button class="btn" id="runBtn">运行</button>
          <button class="btn primary" id="submitBtn">提交</button>
        </div>
      </section>
    </div>`;

  const ed = new Editor($('#editor'), {
    onChange: () => {
      clearTimeout(cur.saveTimer);
      cur.saveTimer = setTimeout(flushSave, 400);
    },
    onRun: () => execute('run'),
    onSubmit: () => execute('submit'),
  });
  cur = { p, ed, busy: false, idle: true, saveTimer: 0, ptab: 'desc' };
  ed.value = store.get('code:' + p.id, p.starter);
  applySettings();
  ed.ta.addEventListener('focus', showKbar);
  ed.ta.addEventListener('blur', () => setTimeout(() => { if (document.activeElement !== cur?.ed.ta) hideKbar(); }, 120));

  view.querySelectorAll('[data-ptab]').forEach((b) => { b.onclick = () => setPTab(b.dataset.ptab); });
  view.querySelectorAll('[data-ltab]').forEach((b) => { b.onclick = () => renderLeft(b.dataset.ltab); });
  view.querySelectorAll('.edtools [data-font]').forEach((b) => { b.onclick = () => changeFont(+b.dataset.font); });
  $('#resetCode').onclick = () => {
    if (confirm('把代码恢复成初始模板？当前代码会被清空。')) {
      ed.value = p.starter;
      flushSave();
    }
  };
  $('#conToggle').onclick = () => $('#console').classList.toggle('collapsed');
  $('#runBtn').onclick = () => execute('run');
  $('#submitBtn').onclick = () => execute('submit');
  setPTab('desc');
  renderLeft('desc');
  consoleIdle();
}

function setPTab(tab) {
  if (!cur) return;
  cur.ptab = tab;
  $('.pv').dataset.tab = tab;
  view.querySelectorAll('[data-ptab]').forEach((b) => b.setAttribute('aria-selected', String(b.dataset.ptab === tab)));
}

function navHTML(p) {
  const i = ORDER.indexOf(p.id);
  const prev = BYID.get(ORDER[i - 1]);
  const next = BYID.get(ORDER[i + 1]);
  return `<div class="pnav">${prev ? `<a class="btn small" href="#/p/${prev.id}">‹ ${prev.id}. ${esc(prev.title)}</a>` : '<span></span>'}` +
    `${next ? `<a class="btn small" href="#/p/${next.id}">${next.id}. ${esc(next.title)} ›</a>` : ''}</div>`;
}

function exampleHTML(p, t) {
  return `<b>输入：</b>${esc(clip(formatInput(p, t.a)))}\n<b>输出：</b>${esc(clip(fmt(t.e, p)))}`;
}

function renderLeft(tab) {
  const p = cur.p;
  view.querySelectorAll('[data-ltab]').forEach((b) => b.setAttribute('aria-selected', String(b.dataset.ltab === tab)));
  const body = $('#leftBody');
  let h = '';
  if (tab === 'desc') {
    h += `<div class="phead"><h1>${p.id}. ${esc(p.title)}</h1><div class="meta">` +
      `<span class="diff ${DIFF_CLS[p.diff]}">${p.diff}</span><span class="tag">${esc(p.cat)}</span>` +
      `${status[p.id] === 'ac' ? '<span class="badge-ac">✓ 已通过</span>' : ''}</div></div>`;
    h += `<div class="md">${md(p.desc)}</div>`;
    for (let i = 0; i < p.ex; i++) h += `<div class="sect">示例 ${i + 1}</div><div class="ex">${exampleHTML(p, p.tests[i])}</div>`;
    if (p.cons.length) h += `<div class="sect">数据范围</div><ul class="cons">${p.cons.map((c) => `<li>${inlineMd(c)}</li>`).join('')}</ul>`;
    for (const n of p.notes) h += `<div class="note">${inlineMd(n)}</div>`;
    if (COMPARE_NOTE[p.spec.compare]) h += `<div class="note">判题说明：${COMPARE_NOTE[p.spec.compare]}</div>`;
    h += navHTML(p);
  } else if (tab === 'hints') {
    h += p.hints.map((x, i) => `<div class="reveal"><button data-reveal>显示提示 ${i + 1}</button><div class="body md" hidden>${md(x)}</div></div>`).join('');
    h += '<p class="idle">提示由浅入深，卡住的时候一条一条看。</p>';
  } else {
    h += `<div class="spoiler" id="spoiler"><p>建议先自己想一想、写一写，<br>实在没思路再看题解。</p><button class="btn primary" id="showSol">显示题解</button></div>
      <div id="solBody" hidden>
        <div class="sect" style="margin-top:0">思路</div><div class="md">${md(p.exp)}</div>
        <div class="sect">参考代码</div><pre class="code">${highlight(p.sol.replace(/\n$/, ''))}</pre>
        <button class="btn small" id="copySol">复制代码</button>
      </div>`;
  }
  body.innerHTML = h;
  body.scrollTop = 0;
  body.querySelectorAll('[data-reveal]').forEach((b) => {
    b.onclick = () => { b.nextElementSibling.hidden = !b.nextElementSibling.hidden; };
  });
  const show = $('#showSol');
  if (show) show.onclick = () => { $('#spoiler').hidden = true; $('#solBody').hidden = false; };
  const copy = $('#copySol');
  if (copy) {
    copy.onclick = async () => {
      try {
        await navigator.clipboard.writeText(p.sol);
        toast('已复制参考代码');
      } catch (_) {
        toast('复制失败，可以长按代码手动复制');
      }
    };
  }
}

function changeFont(d) {
  settings.font = Math.min(24, Math.max(11, settings.font + d));
  saveSettings();
}

// ------------------------------------------------------------------ 运行与判题
function consoleIdle() {
  if (!cur) return;
  cur.idle = true;
  const p = cur.p;
  const loading = py.state === 'loading' ? '<p><span class="spinner"></span>Python 正在启动，第一次打开大约需要几秒…</p>' : '';
  const failed = py.state === 'error' ? `<p style="color:var(--bad)">Python 加载失败：${esc(py.error)}</p>` : '';
  $('#conBody').innerHTML = `<div class="idle">${loading}${failed}` +
    `<p style="margin:0">「运行」用 ${p.ex} 个示例测试你的代码，「提交」会跑全部 <b>${p.tests.length}</b> 个测试用例。</p>` +
    '<p style="margin:8px 0 0">可以用 <code>print()</code> 调试，输出会显示在结果里。</p></div>';
}

function setBusy(b) {
  cur.busy = b;
  $('#runBtn').disabled = b;
  $('#submitBtn').disabled = b;
}

async function execute(mode) {
  if (!cur || cur.busy) return;
  const p = cur.p;
  const ed = cur.ed;
  flushSave();
  setBusy(true);
  cur.idle = false;
  if (narrowMQ.matches) setPTab('result');
  $('#console').classList.remove('collapsed');
  const tests = mode === 'run' ? p.tests.slice(0, Math.max(1, p.ex)) : p.tests;
  const waiting = py.state === 'ready' ? (mode === 'run' ? '正在运行示例…' : `正在运行全部 ${tests.length} 个测试用例…`) : 'Python 正在启动，启动后会自动运行…';
  $('#conBody').innerHTML = `<div class="idle"><span class="spinner"></span>${waiting}</div><p><button class="btn small" id="stopBtn">停止</button></p>`;
  $('#stopBtn').onclick = () => runner.stop();
  let msg;
  try {
    msg = await runner.run({ code: ed.value, spec: JSON.stringify(p.spec), tests: JSON.stringify(tests), mode }, mode === 'run' ? 15000 : 40000);
  } catch (err) {
    msg = { loadError: String((err && err.message) || err) };
  }
  if (!cur || cur.p !== p) return;
  setBusy(false);
  renderResult(p, mode, tests, msg);
}

function verdictHTML(cls, text, small) {
  return `<div class="verdict ${cls}">${text}${small ? `<small>${small}</small>` : ''}</div>`;
}

function fmtMs(ms) {
  return ms >= 1000 ? (ms / 1000).toFixed(2) + ' s' : (ms < 10 ? ms.toFixed(1) : Math.round(ms)) + ' ms';
}

function caseHTML(p, t, r) {
  let h = `<div class="field"><div class="lbl">输入</div><pre>${esc(clip(formatInput(p, t.a)))}</pre></div>`;
  if (r.err) {
    h += `<div class="field"><div class="lbl">错误信息</div><pre class="err">${esc(clip(r.err))}</pre></div>`;
  } else {
    h += `<div class="field"><div class="lbl">你的输出</div><pre class="${r.ok ? 'ok' : 'bad'}">${esc(clip(fmt(r.out, p)))}</pre></div>`;
  }
  h += `<div class="field"><div class="lbl">预期结果</div><pre>${esc(clip(fmt(t.e, p)))}</pre></div>`;
  if (r.stdout) h += `<div class="field"><div class="lbl">标准输出（print）</div><pre>${esc(clip(r.stdout))}</pre></div>`;
  h += `<div class="field"><div class="lbl">用时 ${fmtMs(r.ms)}</div></div>`;
  return h;
}

function renderResult(p, mode, tests, msg) {
  const body = $('#conBody');
  if (msg.loadError) {
    body.innerHTML = verdictHTML('bad', 'Python 加载失败') + `<div class="field"><pre class="err">${esc(msg.loadError)}</pre></div>` +
      '<p><button class="btn small" id="retryPy">重新加载 Python</button></p>';
    $('#retryPy').onclick = () => { runner.restart(); consoleIdle(); };
    return;
  }
  if (msg.timeout) {
    setStatus(p.id, 'tried');
    body.innerHTML = verdictHTML('warn', '超出时间限制', `超过 ${msg.limit / 1000} 秒还没跑完`) +
      '<p class="idle">可能有死循环，或者算法复杂度太高（浏览器里的 Python 比电脑上慢一些，正确的解法通常 1 秒内能跑完）。运行环境已自动重启。</p>';
    return;
  }
  if (msg.stopped) {
    body.innerHTML = verdictHTML('warn', '已停止') + '<p class="idle">运行环境已重启，可以继续运行。</p>';
    return;
  }
  if (msg.crashed) {
    setStatus(p.id, 'tried');
    body.innerHTML = verdictHTML('bad', '运行环境崩溃') + '<p class="idle">可能是递归太深或占用内存太多。运行环境已自动重启。</p>';
    return;
  }
  if (msg.error) {
    body.innerHTML = verdictHTML('bad', '运行环境出错') + `<div class="field"><pre class="err">${esc(clip(msg.error))}</pre></div>`;
    return;
  }
  const r = JSON.parse(msg.result);
  if (r.status === 'compile_error') {
    setStatus(p.id, 'tried');
    body.innerHTML = verdictHTML('bad', '代码有错误', '还没开始运行测试') + `<div class="field"><pre class="err">${esc(r.error)}</pre></div>`;
    return;
  }
  const ok = r.status === 'accepted';
  if (mode === 'submit' && ok) setStatus(p.id, 'ac');
  else setStatus(p.id, 'tried');
  const title = ok ? (mode === 'run' ? '示例全部通过' : '通过') : r.status === 'runtime_error' ? '执行出错' : '解答错误';
  let h = verdictHTML(ok ? 'ok' : 'bad', title, `通过 ${r.passed} / ${r.total} 个用例 · 用时 ${fmtMs(r.ms)}`);
  if (mode === 'run') {
    h += '<div class="cases" role="tablist">' + r.results.map((x, i) =>
      `<button data-case="${i}"><i class="mk ${x.ok ? 'ok' : 'bad'}"></i>示例 ${i + 1}</button>`).join('') + '</div><div id="caseBody"></div>';
    if (ok) h += '<p class="idle" style="margin-top:12px">示例通过了，点「提交」跑全部测试用例。</p>';
  } else if (ok) {
    const i = ORDER.indexOf(p.id);
    const next = BYID.get(ORDER[i + 1]);
    h += `<p class="idle">全部 ${r.total} 个测试用例都通过了。可以看看「题解」里的思路，对比一下自己的写法。</p>`;
    h += `<div class="celebrate">${next ? `<a class="btn primary" href="#/p/${next.id}">下一题：${next.id}. ${esc(next.title)}</a>` : ''}<button class="btn" id="seeSol">看题解</button></div>`;
  } else {
    const x = r.results[0];
    h += `<div class="field"><div class="lbl">没通过的是第 ${x.i + 1} 个测试用例（共 ${r.total} 个）</div></div>` + caseHTML(p, tests[x.i], x);
    if (COMPARE_NOTE[p.spec.compare]) h += `<p class="idle">判题说明：${COMPARE_NOTE[p.spec.compare]}</p>`;
  }
  body.innerHTML = h;
  body.scrollTop = 0;
  if (mode === 'run') {
    const pick = (i) => {
      body.querySelectorAll('[data-case]').forEach((b) => b.setAttribute('aria-selected', String(+b.dataset.case === i)));
      $('#caseBody').innerHTML = caseHTML(p, tests[i], r.results[i]);
    };
    body.querySelectorAll('[data-case]').forEach((b) => { b.onclick = () => pick(+b.dataset.case); });
    const firstBad = r.results.findIndex((x) => !x.ok);
    pick(firstBad >= 0 ? firstBad : 0);
  }
  const seeSol = $('#seeSol');
  if (seeSol) {
    seeSol.onclick = () => {
      if (narrowMQ.matches) setPTab('desc');
      renderLeft('sol');
    };
  }
  if (mode === 'submit' && ok) {
    const meta = view.querySelector('.phead .meta');
    if (meta && !meta.querySelector('.badge-ac')) meta.insertAdjacentHTML('beforeend', '<span class="badge-ac">✓ 已通过</span>');
  }
}

// ------------------------------------------------------------------ 符号快捷键栏
const kbar = $('#kbar');
const KEYS = [['⇥', 'indent', 'Tab 缩进'], ['⇤', 'dedent', '取消缩进'], [':'], ['('], [')'], ['['], [']'], ['{'], ['}'], ['='], ['_'],
  ['.'], [','], ["'"], ['"'], ['<'], ['>'], ['+'], ['-'], ['*'], ['/'], ['%'], ['#'], ['!'], ['↶', 'undo', '撤销'],
  ['↷', 'redo', '重做'], ['收起', 'blur', '收起键盘']];
kbar.innerHTML = KEYS.map(([label, act, aria], i) =>
  `<button type="button" data-k="${i}" class="${label.length > 1 ? 'wide' : ''}" aria-label="${esc(aria || label)}">${esc(label)}</button>`).join('');
kbar.addEventListener('pointerdown', (e) => { if (e.target.closest('button')) e.preventDefault(); });
kbar.addEventListener('click', (e) => {
  const b = e.target.closest('button');
  if (!b || !cur) return;
  const [label, act] = KEYS[+b.dataset.k];
  const ed = cur.ed;
  if (act === 'indent') ed.indent();
  else if (act === 'dedent') ed.dedent();
  else if (act === 'undo' || act === 'redo') { ed.focus(); document.execCommand(act); }
  else if (act === 'blur') { ed.ta.blur(); hideKbar(); }
  else ed.insert(label);
});

function showKbar() {
  if (settings.kbar === 'never' || (settings.kbar === 'auto' && !coarseMQ.matches)) return;
  kbar.hidden = false;
  placeKbar();
}
function hideKbar() { kbar.hidden = true; }
function placeKbar() {
  const vv = window.visualViewport;
  if (kbar.hidden || !vv) return;
  const offset = Math.max(0, window.innerHeight - vv.height - vv.offsetTop);
  kbar.style.transform = offset > 1 ? `translateY(${-offset}px)` : '';
  kbar.classList.toggle('lifted', offset > 1);
}
if (window.visualViewport) {
  visualViewport.addEventListener('resize', placeKbar);
  visualViewport.addEventListener('scroll', placeKbar);
}

// ------------------------------------------------------------------ 设置
const dlg = $('#settings');

function updateAbout() {
  const el = $('#about');
  if (!el) return;
  const pyText = py.state === 'ready' ? `已就绪（Python ${esc(py.version)}，启动用时 ${(py.ms / 1000).toFixed(1)} 秒）` :
    py.state === 'error' ? `<span style="color:var(--bad)">加载失败：${esc(py.error)}</span>` : '正在加载…';
  const offText = off.state === 'ok' ? `已缓存全部 ${off.total} 个文件，可以断网使用` :
    off.state === 'err' ? `<span style="color:var(--bad)">${esc(off.note || '不可用')}</span>` :
      off.total ? `正在缓存 ${off.done} / ${off.total}…（请保持联网，直到变成绿色）` : '正在准备…';
  const n = DATA ? DATA.problems.length : 0;
  const t = DATA ? DATA.problems.reduce((s, p) => s + p.tests.length, 0) : 0;
  el.innerHTML = `<div><b>Python：</b>${pyText}</div><div><b>离线缓存：</b>${offText}</div>` +
    `<div><b>题库：</b>${n} 道题，${t} 个测试用例</div>` +
    (off.version ? `<div><b>版本：</b>${esc(off.version)}</div>` : '') +
    '<div style="margin-top:8px">在 iPhone / iPad 上：用 Safari 打开本页 → 分享 → 添加到主屏幕。之后<b>从主屏幕图标打开一次</b>，等顶部「离线」变绿，再断网使用。</div>' +
    (py.state === 'error' ? '<p><button class="btn small" id="retryPy2">重新加载 Python</button></p>' : '');
  const retry = $('#retryPy2');
  if (retry) retry.onclick = () => runner.restart();
}

function openSettings() {
  $('#fontVal').textContent = settings.font;
  $('#themeSel').value = settings.theme;
  $('#kbarSel').value = settings.kbar;
  $('#hlSel').value = settings.hl;
  updateAbout();
  if (typeof dlg.showModal === 'function') dlg.showModal(); else dlg.setAttribute('open', '');
}

$('#settingsBtn').onclick = openSettings;
$('#pyPill').onclick = openSettings;
$('#offPill').onclick = openSettings;
$('#closeSettings').onclick = () => dlg.close();
dlg.addEventListener('click', (e) => { if (e.target === dlg) dlg.close(); });
dlg.querySelectorAll('[data-font]').forEach((b) => { b.onclick = () => changeFont(+b.dataset.font); });
$('#themeSel').onchange = (e) => { settings.theme = e.target.value; saveSettings(); };
$('#kbarSel').onchange = (e) => { settings.kbar = e.target.value; saveSettings(); };
$('#hlSel').onchange = (e) => { settings.hl = e.target.value; saveSettings(); };
$('#resetAll').onclick = () => {
  if (!confirm('确定清除所有题目的代码和通过记录吗？此操作无法撤销。')) return;
  Object.keys(localStorage).filter((k) => k.startsWith('h100:') && k !== 'h100:settings').forEach((k) => localStorage.removeItem(k));
  status = {};
  cur = null;
  dlg.close();
  location.hash = '#/';
  route();
  toast('已清除所有进度');
};
$('#backBtn').onclick = () => { location.hash = '#/'; };

// ------------------------------------------------------------------ 路由与启动
function route() {
  const m = location.hash.match(/^#\/p\/(\d+)/);
  const p = m && BYID.get(+m[1]);
  if (p) showProblem(p); else showHome();
}

window.addEventListener('hashchange', route);
window.addEventListener('pagehide', flushSave);
document.addEventListener('visibilitychange', () => { if (document.hidden) flushSave(); });

const runner = new Runner();
setupServiceWorker();
updateOffPill();
if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {});

loadData().then(route, (err) => {
  view.innerHTML = `<div class="home"><div class="card empty">题库加载失败：${esc(String(err && err.message))}<br>请在联网状态下重新打开一次。</div></div>`;
});

// 调试用：在控制台运行 await __selftest() 可以用参考解跑一遍全部题目
window.__selftest = async (ids) => {
  const out = [];
  for (const p of DATA.problems) {
    if (ids && !ids.includes(p.id)) continue;
    const t0 = performance.now();
    const msg = await runner.run({ code: p.sol, spec: JSON.stringify(p.spec), tests: JSON.stringify(p.tests), mode: 'submit' }, 60000);
    const r = msg.result ? JSON.parse(msg.result) : msg;
    out.push({ id: p.id, status: r.status || JSON.stringify(msg), ms: Math.round(performance.now() - t0), py_ms: r.ms });
  }
  return out;
};
window.__runner = runner;
