"""Hot100 离线刷题 · 判题核心。

浏览器里由 Pyodide 加载运行；本地构建脚本 build/build.py 也用它来生成和校验测试数据，
两边共用同一套逻辑，保证"标准答案能通过"在浏览器里同样成立。
"""
import contextlib
import copy
import io
import json
import linecache
import math
import time
import traceback
from collections import Counter

FILENAME = "solution.py"
MAX_STDOUT = 4000


# ---------------------------------------------------------------- 数据结构
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

    def __repr__(self):
        vals, cur, seen = [], self, set()
        while cur is not None and len(vals) < 12 and id(cur) not in seen:
            seen.add(id(cur))
            vals.append(repr(cur.val))
            cur = cur.next
        tail = " -> ..." if cur is not None else ""
        return "ListNode(" + " -> ".join(vals) + tail + ")"


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self):
        return "TreeNode(%r)" % (self.val,)


class Node:
    """138. 随机链表的复制 使用的节点。"""

    def __init__(self, x=0, next=None, random=None):
        self.val = int(x)
        self.next = next
        self.random = random

    def __repr__(self):
        return "Node(%r)" % (self.val,)


class JudgeError(Exception):
    """返回值不符合题目要求（不是你的代码抛出的异常）。"""


# ---------------------------------------------------------------- 转换工具
def build_list(vals):
    dummy = ListNode()
    cur = dummy
    for v in vals:
        cur.next = ListNode(v)
        cur = cur.next
    return dummy.next


def list_to_vals(head, what="返回值"):
    if head is not None and not hasattr(head, "next"):
        raise JudgeError("%s应该是 ListNode 或 None，实际是 %s" % (what, type(head).__name__))
    out, seen, cur = [], set(), head
    while cur is not None:
        if id(cur) in seen:
            raise JudgeError("%s的链表里出现了环（某个节点的 next 指回了前面的节点）" % what)
        seen.add(id(cur))
        out.append(to_plain(cur.val))
        cur = cur.next
    return out


def build_tree(vals):
    if not vals or vals[0] is None:
        return None
    root = TreeNode(vals[0])
    queue, i = [root], 1
    qi = 0
    while qi < len(queue) and i < len(vals):
        node = queue[qi]
        qi += 1
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            queue.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            queue.append(node.right)
        i += 1
    return root


def tree_to_vals(root, what="返回值"):
    if root is None:
        return []
    if not hasattr(root, "left") or not hasattr(root, "right"):
        raise JudgeError("%s应该是 TreeNode 或 None，实际是 %s" % (what, type(root).__name__))
    out, queue, seen, qi = [], [root], set(), 0
    while qi < len(queue):
        node = queue[qi]
        qi += 1
        if node is None:
            out.append(None)
            continue
        if id(node) in seen:
            raise JudgeError("%s的树里出现了环（同一个节点被引用了两次）" % what)
        seen.add(id(node))
        out.append(to_plain(node.val))
        queue.append(node.left)
        queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


def tree_nodes(root):
    """先序列出所有节点（迭代，避免递归过深）。"""
    out, stack = [], [root] if root else []
    while stack:
        n = stack.pop()
        out.append(n)
        if n.right:
            stack.append(n.right)
        if n.left:
            stack.append(n.left)
    return out


def to_plain(x):
    if x is None or isinstance(x, (bool, int, str)):
        return x
    if isinstance(x, float):
        if math.isnan(x) or math.isinf(x):
            return repr(x)
        return x
    if isinstance(x, (list, tuple)):
        return [to_plain(v) for v in x]
    if isinstance(x, (set, frozenset)):
        items = [to_plain(v) for v in x]
        try:
            return sorted(items)
        except TypeError:
            return sorted(items, key=_key)
    if isinstance(x, dict):
        return {str(k): to_plain(v) for k, v in x.items()}
    if isinstance(x, ListNode):
        return list_to_vals(x)
    if isinstance(x, TreeNode):
        return tree_to_vals(x)
    if hasattr(x, "__index__"):
        try:
            return int(x)
        except Exception:
            pass
    return repr(x)


def conv_arg(v, t):
    if t == "ListNode":
        return build_list(v)
    if t == "ListNode[]":
        return [build_list(x) for x in v]
    if t == "TreeNode":
        return build_tree(v)
    return v


def conv_ret(v, t):
    if t == "ListNode":
        return list_to_vals(v)
    if t == "TreeNode":
        return tree_to_vals(v)
    return to_plain(v)


# ---------------------------------------------------------------- 比较方式
def _key(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False)


def _is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def cmp_exact(a, e, args):
    return type(a) is type(e) and a == e or (_is_num(a) and _is_num(e) and a == e)


def cmp_sorted(a, e, args):
    return isinstance(a, list) and sorted(a, key=_key) == sorted(e, key=_key)


def cmp_unordered_deep(a, e, args):
    if not isinstance(a, list) or not all(isinstance(x, list) for x in a):
        return False

    def norm(v):
        return sorted((_key(sorted(x, key=_key)) for x in v))

    return norm(a) == norm(e)


def cmp_float(a, e, args):
    if a is None or e is None:
        return a is None and e is None
    return _is_num(a) and abs(a - e) <= 1e-5


def cmp_float_list(a, e, args):
    return isinstance(a, list) and len(a) == len(e) and all(cmp_float(x, y, args) for x, y in zip(a, e))


def cmp_palindrome(a, e, args):
    s = args[0]
    return isinstance(a, str) and a == a[::-1] and a in s and len(a) == len(e)


def cmp_min_window(a, e, args):
    s, t = args
    if e == "":
        return a == ""
    return isinstance(a, str) and len(a) == len(e) and a in s and not (Counter(t) - Counter(a))


def cmp_balanced_bst(a, e, args):
    if not isinstance(a, list):
        return False
    root = build_tree(a)
    vals = []
    stack, cur = [], root
    while stack or cur:
        while cur:
            stack.append(cur)
            cur = cur.left
        cur = stack.pop()
        vals.append(cur.val)
        cur = cur.right
    if vals != args[0]:
        return False
    height = {}
    for n in reversed(tree_nodes(root)):
        hl = height.get(id(n.left), 0) if n.left else 0
        hr = height.get(id(n.right), 0) if n.right else 0
        if abs(hl - hr) > 1:
            return False
        height[id(n)] = max(hl, hr) + 1
    return True


COMPARE = {
    "exact": cmp_exact,
    "sorted": cmp_sorted,
    "unordered": cmp_sorted,
    "unordered_deep": cmp_unordered_deep,
    "float": cmp_float,
    "float_list": cmp_float_list,
    "palindrome": cmp_palindrome,
    "min_window": cmp_min_window,
    "balanced_bst": cmp_balanced_bst,
}


# ---------------------------------------------------------------- 调用方式
def _solution(ns, spec):
    name = spec.get("cls", "Solution")
    cls = ns.get(name)
    if cls is None:
        raise JudgeError("代码里没有找到 class %s" % name)
    return cls()


def _method(obj, name):
    fn = getattr(obj, name, None)
    if fn is None:
        raise JudgeError("%s 类里没有找到方法 %s（方法名要和题目给的一致）" % (type(obj).__name__, name))
    return fn


def kind_func(ns, spec, args):
    types = spec["params"]
    conv = [conv_arg(a, t) for a, t in zip(args, types)]
    keep = copy.deepcopy(args) if spec.get("readonly") is not None else None
    ret = _method(_solution(ns, spec), spec["func"])(*conv)
    if keep is not None:
        i = spec["readonly"]
        if conv[i] != keep[i]:
            raise JudgeError("题目要求不能修改输入数组，但调用后它被改动了")
    if spec.get("inplace") is not None:
        i = spec["inplace"]
        if ret is not None:
            raise JudgeError("这道题要求原地修改，函数不需要返回值（应返回 None）")
        return conv_ret(conv[i], types[i])
    return conv_ret(ret, spec.get("ret", "any"))


def kind_design(ns, spec, args):
    ops, params = args
    name = spec["cls"]
    cls = ns.get(name)
    if cls is None:
        raise JudgeError("代码里没有找到 class %s" % name)
    out, obj = [], None
    for step, (op, p) in enumerate(zip(ops, params)):
        try:
            if step == 0:
                obj = cls(*p)
                out.append(None)
            else:
                out.append(to_plain(_method(obj, op)(*p)))
        except JudgeError:
            raise
        except BaseException as ex:
            try:
                ex.add_note("出错的操作：第 %d 步 %s(%s)" % (step + 1, op, ", ".join(json.dumps(x, ensure_ascii=False) for x in p)))
            except Exception:
                pass
            raise
    return out


def _cycle_list(vals, pos):
    nodes = [ListNode(v) for v in vals]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    if nodes and pos >= 0:
        nodes[-1].next = nodes[pos]
    return nodes


def kind_cycle_bool(ns, spec, args):
    nodes = _cycle_list(*args)
    ret = _method(_solution(ns, spec), spec["func"])(nodes[0] if nodes else None)
    return to_plain(ret)


def kind_cycle_node(ns, spec, args):
    nodes = _cycle_list(*args)
    ret = _method(_solution(ns, spec), spec["func"])(nodes[0] if nodes else None)
    if ret is None:
        return -1
    for i, n in enumerate(nodes):
        if n is ret:
            return i
    raise JudgeError("返回的节点不在原链表中（需要返回原链表里的节点本身）")


def kind_intersect(ns, spec, args):
    ival, la, lb, sa, sb = args
    a_nodes = [ListNode(v) for v in la]
    if ival:
        b_nodes = [ListNode(v) for v in lb[:sb]] + a_nodes[sa:]
    else:
        b_nodes = [ListNode(v) for v in lb]
    for nodes in (a_nodes, b_nodes):
        for x, y in zip(nodes, nodes[1:]):
            x.next = y
    target = a_nodes[sa] if ival else None
    ret = _method(_solution(ns, spec), spec["func"])(a_nodes[0] if a_nodes else None, b_nodes[0] if b_nodes else None)
    if ret is None:
        return None
    if ret is target:
        return ret.val
    val = getattr(ret, "val", ret)
    return "错误的节点（值为 %s，但它不是两条链表共用的那个节点）" % (val,)


def kind_random_list(ns, spec, args):
    data = args[0]
    nodes = [Node(v) for v, _ in data]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    for n, (_, r) in zip(nodes, data):
        n.random = nodes[r] if r is not None else None
    orig = {id(n): i for i, n in enumerate(nodes)}
    ret = _method(_solution(ns, spec), spec["func"])(nodes[0] if nodes else None)
    # 原链表必须保持不变
    for i, (n, (_, r)) in enumerate(zip(nodes, data)):
        nxt = nodes[i + 1] if i + 1 < len(nodes) else None
        rnd = nodes[r] if r is not None else None
        if n.next is not nxt or n.random is not rnd:
            raise JudgeError("原链表被修改了：返回前需要把原链表恢复原样")
    out_nodes, idx, cur = [], {}, ret
    while cur is not None:
        if id(cur) in orig:
            raise JudgeError("返回的链表里含有原链表的节点，不是深拷贝")
        if id(cur) in idx:
            raise JudgeError("返回的链表里出现了环")
        idx[id(cur)] = len(out_nodes)
        out_nodes.append(cur)
        cur = cur.next
    out = []
    for n in out_nodes:
        r = n.random
        if r is None:
            ri = None
        elif id(r) in idx:
            ri = idx[id(r)]
        elif id(r) in orig:
            raise JudgeError("新节点的 random 指向了原链表的节点，不是深拷贝")
        else:
            raise JudgeError("新节点的 random 指向了一个不在新链表里的节点")
        out.append([to_plain(n.val), ri])
    return out


def kind_lca(ns, spec, args):
    vals, p, q = args
    root = build_tree(vals)
    by_val = {n.val: n for n in tree_nodes(root)}
    ret = _method(_solution(ns, spec), spec["func"])(root, by_val[p], by_val[q])
    if ret is None:
        return None
    if not hasattr(ret, "val"):
        raise JudgeError("返回值应该是 TreeNode，实际是 %s" % type(ret).__name__)
    if by_val.get(ret.val) is not ret:
        return "错误的节点（值为 %s，但它不是原树中的节点）" % (ret.val,)
    return ret.val


KINDS = {
    "func": kind_func,
    "design": kind_design,
    "cycle_bool": kind_cycle_bool,
    "cycle_node": kind_cycle_node,
    "intersect": kind_intersect,
    "random_list": kind_random_list,
    "lca": kind_lca,
}


# ---------------------------------------------------------------- 运行用户代码
PRELUDE = """
import sys, math, heapq, bisect, collections, itertools, functools, operator, string, re, random
from typing import *
from collections import *
from heapq import *
from bisect import *
from itertools import *
from functools import *
from math import *
from string import ascii_lowercase, ascii_uppercase, ascii_letters, digits
"""

_PRELUDE_NS = None

_REPLACE = {"“": '"', "”": '"', "‘": "'", "’": "'", " ": " "}


def normalize_code(code):
    for a, b in _REPLACE.items():
        code = code.replace(a, b)
    return code


def make_namespace():
    global _PRELUDE_NS
    if _PRELUDE_NS is None:
        base = {"__name__": "__main__"}
        exec(PRELUDE, base)
        for name in ("pow",):  # 保留内置 pow(a, b, mod)，不用 math.pow
            base.pop(name, None)
        base.update(ListNode=ListNode, TreeNode=TreeNode, Node=Node)
        _PRELUDE_NS = base
    return dict(_PRELUDE_NS)


def load_code(code):
    code = normalize_code(code)
    linecache.cache[FILENAME] = (len(code), None, code.splitlines(True), FILENAME)
    ns = make_namespace()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(compile(code, FILENAME, "exec"), ns)
    return ns


def format_user_exc(ex):
    if isinstance(ex, JudgeError):
        return str(ex)
    frames = [f for f in traceback.extract_tb(ex.__traceback__) if f.filename == FILENAME]
    lines = []
    if frames:
        lines.append("Traceback (most recent call last):\n")
        if len(frames) > 10:
            lines += traceback.format_list(frames[:3])
            lines.append("  ...（中间省略 %d 层调用）\n" % (len(frames) - 6))
            lines += traceback.format_list(frames[-3:])
        else:
            lines += traceback.format_list(frames)
    lines += traceback.format_exception_only(type(ex), ex)
    text = "".join(lines)
    if isinstance(ex, RecursionError):
        text += "\n提示：递归层数太深了。可以检查递归的终止条件，或改用循环/栈来实现。"
    return text


def run_one(ns, spec, test):
    args = copy.deepcopy(test["a"])
    buf = io.StringIO()
    out, err, ok = None, None, False
    t0 = time.perf_counter()
    try:
        with contextlib.redirect_stdout(buf):
            out = KINDS[spec.get("kind", "func")](ns, spec, args)
        ok = COMPARE[spec.get("compare", "exact")](out, test["e"], test["a"])
    except BaseException as ex:  # noqa: B902 用户代码里什么都可能抛
        err = format_user_exc(ex)
        out = None
    ms = (time.perf_counter() - t0) * 1000
    stdout = buf.getvalue()
    if len(stdout) > MAX_STDOUT:
        stdout = stdout[:MAX_STDOUT] + "\n...（输出太长，已截断）"
    return {"ok": bool(ok), "out": out, "err": err, "stdout": stdout, "ms": round(ms, 2)}


def run(code, spec_json, tests_json, mode="run"):
    """mode="run"：跑完给定的所有用例并全部返回；mode="submit"：遇到第一个失败就停。"""
    spec = json.loads(spec_json)
    tests = json.loads(tests_json)
    try:
        ns = load_code(code)
    except BaseException as ex:
        return json.dumps({"status": "compile_error", "error": format_user_exc(ex)}, ensure_ascii=False)
    name = spec.get("cls", "Solution")
    if name not in ns:
        return json.dumps({"status": "compile_error", "error": "代码里没有找到 class %s" % name}, ensure_ascii=False)
    results, passed, total_ms = [], 0, 0.0
    for i, t in enumerate(tests):
        r = run_one(ns, spec, t)
        r["i"] = i
        total_ms += r["ms"]
        if r["ok"]:
            passed += 1
        if mode == "run":
            results.append(r)
        elif not r["ok"]:
            results.append(r)
            break
    fails = [r for r in results if not r["ok"]]
    if not fails:
        status = "accepted"
    elif fails[0]["err"] is not None:
        status = "runtime_error"
    else:
        status = "wrong_answer"
    return json.dumps(
        {"status": status, "passed": passed, "total": len(tests), "results": results, "ms": round(total_ms, 1)},
        ensure_ascii=False,
    )


def outputs(code, spec, args_list):
    """构建脚本用：运行参考解，返回每个用例的输出（出错直接抛出）。"""
    ns = load_code(code)
    return [KINDS[spec.get("kind", "func")](ns, spec, copy.deepcopy(a)) for a in args_list]
