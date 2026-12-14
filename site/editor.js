// 轻量 Python 代码编辑器：原生 textarea + 语法高亮覆盖层。
// 用原生 textarea 输入，iPhone / iPad 上的键盘、选择、复制粘贴、撤销都最可靠。

const KEYWORDS = new Set(('and as assert async await break class continue def del elif else except finally for ' +
  'from global if import in is lambda nonlocal not or pass raise return try while with yield match case').split(' '));
const CONSTS = new Set(['True', 'False', 'None']);
const BUILTINS = new Set(('abs all any bin bool chr dict divmod enumerate filter float frozenset getattr hasattr hash ' +
  'hex id int isinstance iter len list map max min next object ord pow print range repr reversed round set ' +
  'setattr slice sorted str sum super tuple type zip inf deque defaultdict Counter OrderedDict heapq heappush ' +
  'heappop heapify heappushpop nlargest nsmallest bisect bisect_left bisect_right insort lru_cache cache reduce ' +
  'accumulate permutations combinations product isqrt comb gcd sqrt floor ceil log2 math collections functools ' +
  'itertools List Optional Dict Set Tuple ListNode TreeNode Node').split(' '));

const TOKEN_RE = new RegExp([
  /(#[^\n]*)/.source,                                                     // 1 注释
  /((?:[rRbBuUfF]{1,2})?(?:"""[\s\S]*?(?:"""|$)|'''[\s\S]*?(?:'''|$)|"(?:\\.|[^"\\\n])*"?|'(?:\\.|[^'\\\n])*'?))/.source, // 2 字符串
  /(\b(?:0[xXoObB][\da-fA-F_]+|\d[\d_]*(?:\.\d*)?(?:[eE][+-]?\d+)?j?)\b|\.\d+\b)/.source,           // 3 数字
  /(@[\w.]+)/.source,                                                     // 4 装饰器
  /([A-Za-z_À-￿][\wÀ-￿]*)/.source,                    // 5 标识符
].join('|'), 'g');

export function escapeHtml(s) {
  return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function tokenize(code) {
  const out = [];
  let last = 0, prevWord = '', m;
  TOKEN_RE.lastIndex = 0;
  while ((m = TOKEN_RE.exec(code))) {
    if (m[0] === '') { TOKEN_RE.lastIndex++; continue; }
    if (m.index > last) out.push([code.slice(last, m.index), '']);
    let cls = '';
    if (m[1]) cls = 'tc';
    else if (m[2]) cls = 'ts';
    else if (m[3]) cls = 'tn';
    else if (m[4]) cls = 'td';
    else {
      const w = m[5];
      if (CONSTS.has(w)) cls = 'tn';
      else if (KEYWORDS.has(w)) cls = 'tk';
      else if (prevWord === 'def' || prevWord === 'class') cls = 'tf';
      else if (w === 'self' || w === 'cls') cls = 'tself';
      else if (BUILTINS.has(w)) cls = 'tb';
      else if (code[m.index + w.length] === '(') cls = 'tcall';
      prevWord = w;
    }
    if (!m[5]) prevWord = '';
    out.push([m[0], cls]);
    last = m.index + m[0].length;
  }
  if (last < code.length) out.push([code.slice(last), '']);
  return out;
}

function span(text, cls) {
  const t = escapeHtml(text);
  return cls ? `<span class="${cls}">${t}</span>` : t;
}

/** 整段代码高亮成 HTML（用于题解展示）。 */
export function highlight(code) {
  return tokenize(code).map(([t, c]) => span(t, c)).join('');
}

/** 按行拆分的高亮 HTML（跨行的字符串会在每行重新包一层 span）。 */
function highlightLines(code) {
  const lines = [''];
  for (const [text, cls] of tokenize(code)) {
    const parts = text.split('\n');
    parts.forEach((part, i) => {
      if (i > 0) lines.push('');
      if (part) lines[lines.length - 1] += span(part, cls);
    });
  }
  return lines;
}

const CURLY = /[“”‘’ ]/g;
const HAS_CURLY = /[“”‘’ ]/;
const CURLY_MAP = { '“': '"', '”': '"', '‘': "'", '’': "'", ' ': ' ' };

export class Editor {
  constructor(root, { onChange, onRun, onSubmit } = {}) {
    this.onChange = onChange || (() => {});
    this.onRun = onRun || (() => {});
    this.onSubmit = onSubmit || (() => {});
    root.classList.add('ed');
    root.innerHTML = '<div class="ed-hl" aria-hidden="true"></div>' +
      '<textarea class="ed-ta" spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" ' +
      'wrap="soft" aria-label="代码编辑器" enterkeyhint="enter"></textarea>';
    this.root = root;
    this.hl = root.firstChild;
    this.ta = root.lastChild;
    this.ta.addEventListener('input', () => this._onInput());
    this.ta.addEventListener('keydown', (e) => this._onKey(e));
    this.ta.addEventListener('beforeinput', (e) => this._onBeforeInput(e));
    this.ta.addEventListener('scroll', () => { this.ta.scrollTop = 0; this.ta.scrollLeft = 0; });
  }

  get value() { return this.ta.value; }

  set value(v) {
    this.ta.value = v;
    this._render();
  }

  focus() { this.ta.focus(); }

  _render() {
    const lines = highlightLines(this.ta.value);
    let html = '';
    for (let i = 0; i < lines.length; i++) html += `<div class="ln" data-n="${i + 1}">${lines[i]}</div>`;
    this.hl.innerHTML = html;
    this.hl.style.minHeight = '';
    if (this.ta.scrollHeight > this.hl.offsetHeight + 2) this.hl.style.minHeight = this.ta.scrollHeight + 'px';
  }

  _onInput() {
    const v = this.ta.value;
    if (HAS_CURLY.test(v)) {             // iOS「智能标点」会把引号换成弯引号
      const s = this.ta.selectionStart, e = this.ta.selectionEnd;
      this.ta.value = v.replace(CURLY, (c) => CURLY_MAP[c]);
      this.ta.setSelectionRange(s, e);
    }
    this._render();
    this.onChange(this.ta.value);
  }

  _onBeforeInput(e) {
    if (e.inputType === 'insertText' && e.data && HAS_CURLY.test(e.data)) {
      e.preventDefault();
      this.insert(e.data.replace(CURLY, (c) => CURLY_MAP[c]));
    }
  }

  /** 在光标处插入文本（保留浏览器的撤销记录）。 */
  insert(text) {
    const ta = this.ta;
    if (document.activeElement !== ta) ta.focus();
    let ok = false;
    try { ok = document.execCommand('insertText', false, text); } catch (_) { ok = false; }
    if (!ok) {
      ta.setRangeText(text, ta.selectionStart, ta.selectionEnd, 'end');
      this._onInput();
    }
  }

  _deleteBefore(n) {
    const ta = this.ta;
    const p = ta.selectionStart;
    ta.setSelectionRange(p - n, p);
    let ok = false;
    try { ok = document.execCommand('delete', false); } catch (_) { ok = false; }
    if (!ok) {
      ta.setRangeText('', p - n, p, 'end');
      this._onInput();
    }
  }

  _lineRange() {
    const v = this.ta.value;
    const s = this.ta.selectionStart;
    let e = this.ta.selectionEnd;
    if (e > s && v[e - 1] === '\n') e--;      // 选区停在下一行行首时，不算那一行
    const ls = v.lastIndexOf('\n', s - 1) + 1;
    let le = v.indexOf('\n', e);
    if (le < 0) le = v.length;
    return [ls, le];
  }

  _replaceLines(fn) {
    const [ls, le] = this._lineRange();
    const block = this.ta.value.slice(ls, le);
    const next = block.split('\n').map(fn).join('\n');
    if (next === block) return;
    this.ta.setSelectionRange(ls, le);
    this.insert(next);
    this.ta.setSelectionRange(ls, ls + next.length);
  }

  indent() {
    const ta = this.ta;
    if (ta.value.slice(ta.selectionStart, ta.selectionEnd).includes('\n')) {
      this._replaceLines((l) => (l.trim() ? '    ' + l : l));
    } else {
      const col = ta.selectionStart - (ta.value.lastIndexOf('\n', ta.selectionStart - 1) + 1);
      this.insert(' '.repeat(4 - (col % 4)));
    }
  }

  dedent() {
    this._replaceLines((l) => l.replace(/^ {1,4}/, ''));
  }

  toggleComment() {
    const [ls, le] = this._lineRange();
    const lines = this.ta.value.slice(ls, le).split('\n');
    const all = lines.filter((l) => l.trim()).every((l) => /^\s*#/.test(l));
    if (all) this._replaceLines((l) => l.replace(/^(\s*)# ?/, '$1'));
    else {
      const ind = Math.min(...lines.filter((l) => l.trim()).map((l) => l.match(/^ */)[0].length));
      this._replaceLines((l) => (l.trim() ? l.slice(0, ind) + '# ' + l.slice(ind) : l));
    }
  }

  newline() {
    const ta = this.ta;
    const v = ta.value;
    const p = ta.selectionStart;
    const ls = v.lastIndexOf('\n', p - 1) + 1;
    const before = v.slice(ls, p);
    let ind = before.match(/^ */)[0];
    const code = before.replace(/#.*$/, '').trimEnd();
    if (code.endsWith(':') || /[([{]$/.test(code)) ind += '    ';
    else if (/^\s*(return|pass|break|continue|raise)\b/.test(before)) ind = ind.slice(4);
    this.insert('\n' + ind);
  }

  _onKey(e) {
    if (e.isComposing || e.keyCode === 229) return;
    const mod = e.metaKey || e.ctrlKey;
    if (mod && e.key === 'Enter') { e.preventDefault(); this.onSubmit(); return; }
    if (mod && e.key === "'") { e.preventDefault(); this.onRun(); return; }
    if (mod && e.key === '/') { e.preventDefault(); this.toggleComment(); return; }
    if (e.key === 'Tab' && !mod && !e.altKey) {
      e.preventDefault();
      if (e.shiftKey) this.dedent(); else this.indent();
      return;
    }
    if (e.key === 'Enter' && !mod && !e.shiftKey && !e.altKey) {
      e.preventDefault();
      this.newline();
      return;
    }
    if (e.key === 'Backspace' && !mod && !e.altKey) {
      const ta = this.ta;
      if (ta.selectionStart !== ta.selectionEnd) return;
      const p = ta.selectionStart;
      const ls = ta.value.lastIndexOf('\n', p - 1) + 1;
      const before = ta.value.slice(ls, p);
      if (before.length >= 2 && /^ +$/.test(before)) {
        e.preventDefault();
        this._deleteBefore(((before.length - 1) % 4) + 1);
      }
    }
  }
}
