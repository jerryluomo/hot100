"""生成 site/problems.json：运行参考解得到预期输出，并做交叉校验。

用法：python build/build.py
"""
import copy
import hashlib
import json
import os
import random
import re
import sys
import textwrap
import time

# Windows 中文控制台（GBK）下打印特殊字符时不要报错
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="replace")
    sys.stderr.reconfigure(errors="replace")

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "site")
sys.path.insert(0, HERE)

from registry import REG, harness  # noqa: E402
import importlib  # noqa: E402

for _m in ("c1", "c2", "c3", "c4", "c5"):
    if os.path.exists(os.path.join(HERE, "content", _m + ".py")):
        importlib.import_module("content." + _m)

CATS = ["哈希", "双指针", "滑动窗口", "子串", "普通数组", "矩阵", "链表", "二叉树", "图论",
        "回溯", "二分查找", "栈", "堆", "贪心算法", "动态规划", "多维动态规划", "技巧"]

LIST_HDR = """# 链表节点已内置（不用再定义）：
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

"""
TREE_HDR = """# 二叉树节点已内置（不用再定义）：
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

"""
NOTE_LIST = "链表在输入输出中写成各节点值组成的数组，例如 `[1,2,3]` 表示 1 → 2 → 3。"
NOTE_TREE = "二叉树在输入输出中按层序遍历写成数组，`null` 表示该位置没有节点，例如 `[1,null,2,3]`。"
NOTE_DESIGN = "输入的第一行是依次调用的操作，第二行是每次调用的参数；输出里构造函数和没有返回值的操作记为 `null`。"


def split_top(s):
    out, depth, cur = [], 0, ""
    for ch in s:
        if ch in "[(":
            depth += 1
        elif ch in "])":
            depth -= 1
        if ch == "," and depth == 0:
            out.append(cur.strip())
            cur = ""
        else:
            cur += ch
    if cur.strip():
        out.append(cur.strip())
    return out


def htype(annot):
    a = annot.replace("'", "").replace('"', "").strip()
    if "ListNode" in a:
        return "ListNode[]" if a.startswith("List[") else "ListNode"
    if "TreeNode" in a:
        return "TreeNode"
    return "any"


def parse_sig(sig):
    name, rest = sig.split("(", 1)
    params_str, ret = rest.rsplit(")", 1)
    ret = ret.strip()
    ret = ret[2:].strip() if ret.startswith("->") else "None"
    params = []
    for item in split_top(params_str):
        pname, annot = item.split(":", 1)
        params.append((pname.strip(), annot.strip()))
    return name.strip(), params, ret


def make_starter(p, func, params, ret):
    head = ""
    annots = " ".join(a for _, a in params) + " " + ret
    if "ListNode" in annots:
        head += LIST_HDR
    if "TreeNode" in annots:
        head += TREE_HDR
    plist = ", ".join("%s: %s" % (n, a) for n, a in params)
    body = "        pass\n"
    if p.get("inplace"):
        body = "        # 原地修改 %s，不需要返回值\n        pass\n" % p["inplace"]
    return head + "class Solution:\n    def %s(self, %s) -> %s:\n%s" % (func, plist, ret, body)


def clean(s):
    return textwrap.dedent(s).strip("\n") + "\n"


def build_problem(p):
    pid = p["id"]
    kind = p.get("kind", "design" if p.get("cls") else "func")
    spec = {"kind": kind, "compare": p.get("compare", "exact")}
    notes = []
    starter = clean(p["starter"]) if p.get("starter") else None
    if kind == "design":
        spec["cls"] = p["cls"]
        inputs = None
        notes.append(NOTE_DESIGN)
    else:
        func, params, ret = parse_sig(p["sig"])
        spec["func"] = func
        spec["params"] = [htype(a) for _, a in params]
        spec["ret"] = htype(ret)
        names = [n for n, _ in params]
        if p.get("inplace"):
            spec["inplace"] = names.index(p["inplace"])
        if p.get("readonly"):
            spec["readonly"] = names.index(p["readonly"])
        inputs = p.get("inputs", names)
        if starter is None:
            starter = make_starter(p, func, params, ret)
        types = " ".join(spec["params"]) + " " + spec["ret"]
        if "ListNode" in types or kind in ("cycle_bool", "cycle_node", "intersect"):
            notes.append(NOTE_LIST)
        if "TreeNode" in types or kind == "lca":
            notes.append(NOTE_TREE)

    # ---- 测试数据
    r = random.Random(pid * 7919 + 17)
    args_list, seen = [], set()
    hand = [tuple(t) if isinstance(t, tuple) else (t,) for t in p["tests"]]
    gen = p.get("gen")
    gen_args = [tuple(gen(r, i)) for i in range(p.get("ngen", 12))] if gen else []
    for a in hand + gen_args:
        k = json.dumps(a, sort_keys=True)
        if k in seen:
            continue
        seen.add(k)
        args_list.append([list(x) if isinstance(x, tuple) else x for x in a])

    sol = clean(p["sol"])
    outs = harness.outputs(sol, spec, args_list)
    cmp = harness.COMPARE[spec["compare"]]

    for i, k in enumerate(p.get("known", [])):
        if k is not None and not cmp(outs[i], k, args_list[i]):
            raise AssertionError("#%d 样例 %d：参考解输出 %r，已知答案 %r" % (pid, i, outs[i], k))
    brute = p.get("brute")
    checked = 0
    if brute:
        bmax = p.get("bmax", 4000)
        for a, o in zip(args_list, outs):
            if len(json.dumps(a)) > bmax:
                continue
            b = harness.to_plain(brute(*copy.deepcopy(a)))
            if not cmp(o, b, a):
                raise AssertionError("#%d 暴力校验不一致：输入 %s\n参考解 %r\n暴力 %r" % (pid, json.dumps(a)[:300], o, b))
            checked += 1

    tests = [{"a": a, "e": o} for a, o in zip(args_list, outs)]
    res = json.loads(harness.run(sol, json.dumps(spec), json.dumps(tests), "submit"))
    if res["status"] != "accepted":
        raise AssertionError("#%d 参考解没有通过自己的测试：%s" % (pid, json.dumps(res, ensure_ascii=False)[:800]))
    res = json.loads(harness.run(starter, json.dumps(spec), json.dumps(tests[:1]), "run"))
    if res["status"] == "compile_error":
        raise AssertionError("#%d 初始代码无法编译：%s" % (pid, res["error"]))

    ex = min(p.get("ex", 3), len(hand))
    item = {
        "id": pid, "title": p["title"], "cat": p["cat"], "diff": p["diff"],
        "desc": clean(p["desc"]).strip(), "cons": p.get("cons", []), "notes": notes,
        "hints": p.get("hints", []), "starter": starter, "sol": sol,
        "exp": clean(p.get("exp", "")).strip(), "spec": spec, "inputs": inputs,
        "ex": ex, "exnotes": p.get("exnotes", []), "tests": tests,
    }
    return item, checked


def main():
    t0 = time.time()
    ids = [p["id"] for p in REG]
    dup = {x for x in ids if ids.count(x) > 1}
    assert not dup, "题号重复：%s" % dup
    for p in REG:
        assert p["cat"] in CATS, "#%d 分类未知：%s" % (p["id"], p["cat"])
    items, total_tests, total_checked = [], 0, 0
    for p in REG:
        item, checked = build_problem(p)
        items.append(item)
        total_tests += len(item["tests"])
        total_checked += checked
    items.sort(key=lambda x: (CATS.index(x["cat"]), REG.index(next(p for p in REG if p["id"] == x["id"]))))
    data = {"cats": CATS, "problems": items}
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(SITE, "problems.json"), "w", encoding="utf-8") as f:
        f.write(text)
    print("题目 %d 道，测试用例 %d 个（暴力交叉校验 %d 个），problems.json %.0f KB，用时 %.1fs"
          % (len(items), total_tests, total_checked, len(text.encode()) / 1024, time.time() - t0))
    stamp_version()


def stamp_version():
    """把应用文件的哈希写进 sw.js，文件一变，浏览器就会更新离线缓存。"""
    sw = os.path.join(SITE, "sw.js")
    if not os.path.exists(sw):
        return
    h = hashlib.sha256()
    for name in sorted(os.listdir(SITE)):
        path = os.path.join(SITE, name)
        if os.path.isfile(path):
            with open(path, "rb") as f:
                data = f.read()
            if name == "sw.js":  # 版本号这一行本身不参与计算，否则每次构建都会变
                data = re.sub(rb"const APP_VERSION = '[^']*';", b"", data)
            h.update(name.encode() + data)
    ver = h.hexdigest()[:10]
    with open(sw, encoding="utf-8") as f:
        src = f.read()
    src2 = re.sub(r"const APP_VERSION = '[^']*';", "const APP_VERSION = '%s';" % ver, src)
    if src2 != src:
        with open(sw, "w", encoding="utf-8", newline="\n") as f:
            f.write(src2)
    print("应用版本号：%s" % ver)


if __name__ == "__main__":
    main()
