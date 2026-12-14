"""题目登记与随机数据小工具。题目内容写在 build/content/*.py 里。"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "site"))
import harness  # noqa: E402

REG = []


def P(id, title, cat, diff, **kw):
    kw.update(id=id, title=title, cat=cat, diff=diff)
    REG.append(kw)


# ------------------------------------------------------------ 随机数据
def size(r, i, small=6, mid=30, big=500):
    """按用例序号分档：前几个小，中间中等，最后两个大。"""
    if i < 5:
        return r.randint(1, small)
    if i < 10:
        return r.randint(small, mid)
    return r.randint(big // 2, big)


def arr(r, n, lo, hi):
    return [r.randint(lo, hi) for _ in range(n)]


def distinct(r, n, lo, hi):
    return r.sample(range(lo, hi + 1), n)


def rstr(r, n, alphabet="ab"):
    return "".join(r.choice(alphabet) for _ in range(n))


def rand_tree(r, n, lo=-10, hi=10, vals=None):
    """随机形状的二叉树，返回层序列表。"""
    if n == 0:
        return []
    vals = vals if vals is not None else [r.randint(lo, hi) for _ in range(n)]
    root = harness.TreeNode(vals[0])
    slots = [(root, "left"), (root, "right")]
    for v in vals[1:]:
        k = r.randrange(len(slots))
        node, side = slots[k]
        slots[k] = slots[-1]
        slots.pop()
        child = harness.TreeNode(v)
        setattr(node, side, child)
        slots += [(child, "left"), (child, "right")]
    return harness.tree_to_vals(root)


def rand_bst(r, n, lo=-1000, hi=1000):
    vals = distinct(r, n, lo, hi)
    root = None
    for v in vals:
        node = harness.TreeNode(v)
        if root is None:
            root = node
            continue
        cur = root
        while True:
            side = "left" if v < cur.val else "right"
            nxt = getattr(cur, side)
            if nxt is None:
                setattr(cur, side, node)
                break
            cur = nxt
    return harness.tree_to_vals(root)


def tree(vals):
    return harness.build_tree(vals)


def tree_list(root):
    return harness.tree_to_vals(root)
