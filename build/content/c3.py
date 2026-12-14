# 二叉树 · 图论
from collections import deque

from registry import P, arr, distinct, harness, rand_bst, rand_tree, rstr, size, tree, tree_list

# ---------------------------------------------------------------- 暴力校验用的小工具


def inorder(root):
    return inorder(root.left) + [root.val] + inorder(root.right) if root else []


def preorder(root):
    return [root.val] + preorder(root.left) + preorder(root.right) if root else []


def depth(root):
    return 1 + max(depth(root.left), depth(root.right)) if root else 0


def mirror(root):
    if root is None:
        return None
    return harness.TreeNode(root.val, mirror(root.right), mirror(root.left))


def graph(root):
    """把树变成无向图：节点 id -> 邻居列表，外加 id -> 节点。"""
    adj, nodes = {}, {}
    for n in harness.tree_nodes(root):
        nodes[id(n)] = n
        adj.setdefault(id(n), [])
        for c in (n.left, n.right):
            if c:
                adj[id(n)].append(id(c))
                adj.setdefault(id(c), []).append(id(n))
    return adj, nodes


def gtree(r, i, lo=-10, hi=10, small=7, mid=30, big=300):
    n = 0 if i == 0 else size(r, i, small, mid, big)
    return rand_tree(r, n, lo, hi)


# ================================================================ 二叉树

P(94, "二叉树的中序遍历", "二叉树", "简单",
  sig="inorderTraversal(root: Optional[TreeNode]) -> List[int]",
  desc="""
给定一个二叉树的根节点 `root`，返回它的**中序**遍历结果（先遍历左子树，再访问根节点，最后遍历右子树）。

进阶：递归算法很简单，你可以用迭代算法完成吗？
""",
  cons=["树中节点数目在范围 [0, 100] 内", "-100 ≤ Node.val ≤ 100"],
  hints=["递归：`inorder(左) + [根] + inorder(右)`。",
         "迭代：用栈模拟递归。一路向左把节点压栈；走到底后弹出一个节点访问，再转向它的右子树。"],
  sol='''
class Solution:
    def inorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        res, stack = [], []
        cur = root
        while cur or stack:
            while cur:              # 一路向左，沿途压栈
                stack.append(cur)
                cur = cur.left
            cur = stack.pop()       # 左边走到底了，访问这个节点
            res.append(cur.val)
            cur = cur.right         # 转向右子树
        return res
''',
  exp="""
**递归写法**：

```
def dfs(node):
    if node:
        dfs(node.left)
        res.append(node.val)
        dfs(node.right)
```

**迭代写法**用一个栈显式模拟递归过程：先把当前节点及其所有左孩子依次压栈；栈顶就是下一个要访问的节点；访问后转到它的右子树，重复上面的过程。

- 时间复杂度 O(n)，空间复杂度 O(h)，h 为树高。
""",
  tests=[([1, None, 2, 3],), ([],), ([1],), ([1, 2, 3, 4, 5, None, 8, None, None, 6, 7, 9],)],
  known=[[1, 3, 2], [], [1], [4, 2, 6, 5, 7, 1, 3, 9, 8]],
  gen=lambda r, i: (gtree(r, i, -100, 100),),
  brute=lambda vals: inorder(tree(vals)))

P(104, "二叉树的最大深度", "二叉树", "简单",
  sig="maxDepth(root: Optional[TreeNode]) -> int",
  desc="""
给定一个二叉树 `root`，返回其最大深度。

二叉树的最大深度是指从根节点到**最远叶子节点**的最长路径上的节点数。
""",
  cons=["树中节点的数量在 [0, 10⁴] 区间内", "-100 ≤ Node.val ≤ 100"],
  hints=["一棵树的深度 = max(左子树深度, 右子树深度) + 1，空树深度为 0。",
         "也可以用层序遍历（BFS），数一共有几层。"],
  sol='''
class Solution:
    def maxDepth(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        return max(self.maxDepth(root.left), self.maxDepth(root.right)) + 1
''',
  exp="""
**递归（DFS）**：空树深度为 0；否则深度等于左右子树深度的较大值加 1。

**层序遍历（BFS）**：用队列一层一层地处理，每处理完一层计数加 1。

- 时间复杂度 O(n)，空间复杂度 O(h)。
""",
  tests=[([3, 9, 20, None, None, 15, 7],), ([1, None, 2],), ([],)],
  known=[3, 2, 0],
  gen=lambda r, i: (gtree(r, i, -100, 100),),
  brute=lambda vals: depth(tree(vals)))

P(226, "翻转二叉树", "二叉树", "简单",
  sig="invertTree(root: Optional[TreeNode]) -> Optional[TreeNode]",
  desc="""
给你一棵二叉树的根节点 `root`，**翻转**这棵二叉树（交换每个节点的左右子树，得到原树的镜像），并返回其根节点。
""",
  cons=["树中节点数目范围在 [0, 100] 内", "-100 ≤ Node.val ≤ 100"],
  hints=["对每个节点，交换它的左右孩子，再递归处理两棵子树。",
         "先翻转子树再交换、或者先交换再翻转子树都可以；也可以用队列做层序遍历逐个交换。"],
  sol='''
class Solution:
    def invertTree(self, root: Optional[TreeNode]) -> Optional[TreeNode]:
        if root:
            root.left, root.right = self.invertTree(root.right), self.invertTree(root.left)
        return root
''',
  exp="""
**递归**：翻转一棵树 = 翻转它的左右子树，再把左右子树交换。Python 的同时赋值让这一步可以写在一行里。

- 时间复杂度 O(n)，空间复杂度 O(h)。
""",
  tests=[([4, 2, 7, 1, 3, 6, 9],), ([2, 1, 3],), ([],)],
  known=[[4, 7, 2, 9, 6, 3, 1], [2, 3, 1], []],
  gen=lambda r, i: (gtree(r, i, -100, 100),),
  brute=lambda vals: tree_list(mirror(tree(vals))))


def g101(r, i):
    n = size(r, i, 4, 15, 150)
    half = tree(rand_tree(r, n, 1, 4))
    root = harness.TreeNode(r.randint(1, 4), half, mirror(half))
    if r.random() < 0.4:
        nodes = harness.tree_nodes(root)
        r.choice(nodes).val += 1
    if r.random() < 0.15:
        return (rand_tree(r, n, 1, 3),)
    return (tree_list(root),)


def same_mirror(a, b):
    if a is None or b is None:
        return a is b
    return a.val == b.val and same_mirror(a.left, b.right) and same_mirror(a.right, b.left)


P(101, "对称二叉树", "二叉树", "简单",
  sig="isSymmetric(root: Optional[TreeNode]) -> bool",
  desc="""
给你一个二叉树的根节点 `root`，检查它是否**轴对称**（左子树和右子树互为镜像）。
""",
  cons=["树中节点数目在范围 [1, 1000] 内", "-100 ≤ Node.val ≤ 100"],
  hints=["写一个函数 `mirror(a, b)` 判断两棵树是否互为镜像。",
         "两棵树互为镜像 ⇔ 根的值相等，且 a 的左子树和 b 的右子树互为镜像，a 的右子树和 b 的左子树互为镜像。"],
  sol='''
class Solution:
    def isSymmetric(self, root: Optional[TreeNode]) -> bool:
        def mirror(a, b):
            if a is None or b is None:
                return a is b               # 都为空才对称
            return a.val == b.val and mirror(a.left, b.right) and mirror(a.right, b.left)
        return mirror(root.left, root.right)
''',
  exp="""
**递归**：判断左右子树是否互为镜像。比较时要「外侧对外侧、内侧对内侧」：`a.left` 对 `b.right`，`a.right` 对 `b.left`。

**迭代**写法：用队列，每次成对放入需要比较的两个节点。

- 时间复杂度 O(n)，空间复杂度 O(h)。
""",
  tests=[([1, 2, 2, 3, 4, 4, 3],), ([1, 2, 2, None, 3, None, 3],), ([1],), ([1, 2, 2, 2, None, 2],)],
  known=[True, False, True, False],
  gen=g101,
  brute=lambda vals: same_mirror(tree(vals).left, tree(vals).right))


def b543(vals):
    adj, _ = graph(tree(vals))
    best = 0
    for s in adj:
        dist = {s: 0}
        q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        best = max(best, max(dist.values()))
    return best


P(543, "二叉树的直径", "二叉树", "简单",
  sig="diameterOfBinaryTree(root: Optional[TreeNode]) -> int",
  desc="""
给你一棵二叉树的根节点，返回该树的**直径**。

二叉树的直径是指树中任意两个节点之间**最长路径的长度**（路径长度按经过的**边数**计算）。这条路径可能经过也可能不经过根节点。
""",
  cons=["树中节点数目在范围 [1, 10⁴] 内", "-100 ≤ Node.val ≤ 100"],
  hints=["任何一条路径都有一个「最高点」。以某个节点为最高点的最长路径 = 左子树深度 + 右子树深度。",
         "在递归计算深度的同时，顺便用 `左深度 + 右深度` 更新全局答案。"],
  sol='''
class Solution:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        best = 0

        def depth(node):
            nonlocal best
            if node is None:
                return 0
            l, r = depth(node.left), depth(node.right)
            best = max(best, l + r)     # 以 node 为最高点的最长路径
            return max(l, r) + 1

        depth(root)
        return best
''',
  exp="""
枚举路径的「最高点」（离根最近的那个节点）。以节点 `x` 为最高点的最长路径，一定是从左子树最深处走上来、再走到右子树最深处，边数为 `左子树深度 + 右子树深度`。

所以只需要在计算深度的后序遍历中，顺手更新这个值的最大值。

- 时间复杂度 O(n)，空间复杂度 O(h)。
""",
  tests=[([1, 2, 3, 4, 5],), ([1, 2],), ([1],), ([1, 2, None, 3, 4, 5, None, None, 6],)],
  known=[3, 1, 0, 4],
  gen=lambda r, i: (rand_tree(r, size(r, i, 7, 30, 200), -100, 100),),
  brute=b543)


def b102(vals):
    res = []

    def dfs(n, d):
        if n:
            if d == len(res):
                res.append([])
            res[d].append(n.val)
            dfs(n.left, d + 1)
            dfs(n.right, d + 1)
    dfs(tree(vals), 0)
    return res


P(102, "二叉树的层序遍历", "二叉树", "中等",
  sig="levelOrder(root: Optional[TreeNode]) -> List[List[int]]",
  desc="""
给你二叉树的根节点 `root`，返回其节点值的**层序遍历**：逐层地、从左到右访问所有节点，每一层的值放在一个单独的列表里。
""",
  cons=["树中节点数目在范围 [0, 2000] 内", "-1000 ≤ Node.val ≤ 1000"],
  hints=["用队列做 BFS。", "每一轮先记下当前队列的长度 `len(q)`，正好就是这一层的节点数，把它们一次性处理完再进入下一层。"],
  sol='''
class Solution:
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        if root is None:
            return []
        res = []
        q = deque([root])
        while q:
            level = []
            for _ in range(len(q)):     # 当前队列里恰好是这一层的所有节点
                node = q.popleft()
                level.append(node.val)
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)
            res.append(level)
        return res
''',
  exp="""
**BFS 按层处理**：队列里先放根节点。每轮循环开始时，队列中恰好是同一层的全部节点，用 `for _ in range(len(q))` 把这一层全部弹出，同时把它们的孩子加入队列（下一层）。

也可以用 DFS，递归时带上深度 `d`，把节点值加到 `res[d]` 中。

- 时间复杂度 O(n)，空间复杂度 O(n)。
""",
  tests=[([3, 9, 20, None, None, 15, 7],), ([1],), ([],)],
  known=[[[3], [9, 20], [15, 7]], [[1]], []],
  gen=lambda r, i: (gtree(r, i, -1000, 1000),),
  brute=b102)

P(108, "将有序数组转换为二叉搜索树", "二叉树", "简单",
  sig="sortedArrayToBST(nums: List[int]) -> Optional[TreeNode]",
  compare="balanced_bst",
  desc="""
给你一个整数数组 `nums`，其中元素已经按**严格升序**排列，请将其转换为一棵**高度平衡**的二叉搜索树。

高度平衡二叉树是指：每个节点的左右两个子树的高度差的绝对值不超过 1。

答案可能不唯一，返回任意一棵满足条件的树都算正确（判题程序会检查你返回的树是否是包含这些数的平衡二叉搜索树）。
""",
  cons=["1 ≤ nums.length ≤ 10⁴", "-10⁴ ≤ nums[i] ≤ 10⁴", "nums 按严格递增顺序排列"],
  hints=["选数组中间的元素当根，左半部分构造左子树，右半部分构造右子树。",
         "递归时传下标 `lo`、`hi` 而不是切片，可以避免复制数组。"],
  sol='''
class Solution:
    def sortedArrayToBST(self, nums: List[int]) -> Optional[TreeNode]:
        def build(lo, hi):          # 用 nums[lo..hi] 构造
            if lo > hi:
                return None
            mid = (lo + hi) // 2
            return TreeNode(nums[mid], build(lo, mid - 1), build(mid + 1, hi))
        return build(0, len(nums) - 1)
''',
  exp="""
二叉搜索树的中序遍历就是升序数组。选中间元素作为根，左右两边元素个数最多差 1，递归下去每个节点都满足平衡条件。

中间元素取 `(lo + hi) // 2`（偏左）或 `(lo + hi + 1) // 2`（偏右）都可以，所以答案不唯一。

- 时间复杂度 O(n)，空间复杂度 O(log n)。
""",
  tests=[([-10, -3, 0, 5, 9],), ([1, 3],), ([0],)],
  gen=lambda r, i: (sorted(distinct(r, size(r, i, 7, 30, 1000), -10000, 10000)),))


def g98(r, i):
    n = size(r, i, 6, 25, 300)
    vals = rand_bst(r, n, -50 if i < 10 else -10000, 50 if i < 10 else 10000)
    kind = r.random()
    if kind < 0.45:
        return (vals,)
    nodes = harness.tree_nodes(tree(vals))
    root = tree(vals)
    nodes = harness.tree_nodes(root)
    if kind < 0.75 and len(nodes) >= 2:
        a, b = r.sample(nodes, 2)
        a.val, b.val = b.val, a.val
    elif kind < 0.9 and len(nodes) >= 2:
        a, b = r.sample(nodes, 2)
        a.val = b.val
    else:
        return (rand_tree(r, n, -5, 5),)
    return (tree_list(root),)


def b98(vals):
    v = inorder(tree(vals))
    return all(a < b for a, b in zip(v, v[1:]))


P(98, "验证二叉搜索树", "二叉树", "中等",
  sig="isValidBST(root: Optional[TreeNode]) -> bool",
  desc="""
给你一个二叉树的根节点 `root`，判断它是否是一个有效的**二叉搜索树**。有效的二叉搜索树定义如下：

- 节点的左子树只包含**小于**当前节点的数；
- 节点的右子树只包含**大于**当前节点的数；
- 所有左子树和右子树自身也必须是二叉搜索树。
""",
  cons=["树中节点数目范围在 [1, 10⁴] 内", "-2³¹ ≤ Node.val ≤ 2³¹ - 1"],
  hints=["只比较节点和它的孩子是不够的，例如右子树里更深处的某个节点可能比根还小。",
         "递归时传入当前节点允许的取值范围 `(lo, hi)`；或者利用「二叉搜索树的中序遍历严格递增」。"],
  sol='''
class Solution:
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        def check(node, lo, hi):            # node 的值必须在开区间 (lo, hi) 内
            if node is None:
                return True
            if not lo < node.val < hi:
                return False
            return check(node.left, lo, node.val) and check(node.right, node.val, hi)
        return check(root, -inf, inf)
''',
  exp="""
**上下界递归**：每个节点的值都必须落在一个开区间 `(lo, hi)` 内。往左走时上界变成当前值，往右走时下界变成当前值。

**中序遍历**：二叉搜索树的中序遍历序列严格递增，遍历时记录上一个值，发现不递增就返回 `false`。

常见错误：只检查 `node.left.val < node.val < node.right.val`，忽略了更深层节点的约束，例如 `[5,4,6,null,null,3,7]` 中的 3 位于 5 的右子树，却比 5 小。

- 时间复杂度 O(n)，空间复杂度 O(h)。
""",
  tests=[([2, 1, 3],), ([5, 1, 4, None, None, 3, 6],), ([5, 4, 6, None, None, 3, 7],), ([1, 1],), ([2147483647],)],
  known=[True, False, False, False, True],
  gen=g98, brute=b98)


def g230(r, i):
    n = size(r, i, 6, 30, 500)
    return rand_bst(r, n, 0, 10000), r.randint(1, n)


P(230, "二叉搜索树中第 K 小的元素", "二叉树", "中等",
  sig="kthSmallest(root: Optional[TreeNode], k: int) -> int",
  desc="""
给定一个二叉搜索树的根节点 `root` 和一个整数 `k`，返回树中第 `k` 小的元素（`k` 从 1 开始计数）。

进阶：如果二叉搜索树经常被修改（插入/删除），并且需要频繁查找第 k 小的值，你会怎样优化？
""",
  cons=["树中的节点数为 n，1 ≤ k ≤ n ≤ 10⁴", "0 ≤ Node.val ≤ 10⁴"],
  hints=["二叉搜索树的中序遍历是升序的。",
         "用迭代的中序遍历，数到第 k 个就可以直接返回，不需要遍历整棵树。"],
  sol='''
class Solution:
    def kthSmallest(self, root: Optional[TreeNode], k: int) -> int:
        stack, cur = [], root
        while True:
            while cur:
                stack.append(cur)
                cur = cur.left
            cur = stack.pop()
            k -= 1
            if k == 0:
                return cur.val
            cur = cur.right
''',
  exp="""
**中序遍历计数**：二叉搜索树中序遍历得到的是升序序列，第 k 个访问到的节点就是答案。用迭代写法可以在找到后立刻停止。

进阶：在每个节点上额外维护「子树节点数」，查找时比较左子树大小和 k 就能决定往哪边走，每次查询 O(h)；修改时沿路径更新计数即可。

- 时间复杂度 O(h + k)，空间复杂度 O(h)。
""",
  tests=[([3, 1, 4, None, 2], 1), ([5, 3, 6, 2, 4, None, None, 1], 3)],
  known=[1, 3],
  gen=g230, brute=lambda vals, k: sorted(inorder(tree(vals)))[k - 1])


def b199(vals):
    return [level[-1] for level in b102(vals)]


P(199, "二叉树的右视图", "二叉树", "中等",
  sig="rightSideView(root: Optional[TreeNode]) -> List[int]",
  desc="""
给定一个二叉树的根节点 `root`，想象自己站在它的**右侧**，按照从顶部到底部的顺序，返回你能看到的节点值。

也就是说，返回每一层**最右边**那个节点的值。
""",
  cons=["二叉树的节点个数的范围是 [0, 100]", "-100 ≤ Node.val ≤ 100"],
  hints=["层序遍历，每层最后一个节点就是能看到的那个。",
         "DFS 也可以：先访问右子树再访问左子树，每一层第一次到达的节点就是答案。"],
  sol='''
class Solution:
    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:
        res = []

        def dfs(node, d):
            if node is None:
                return
            if d == len(res):       # 这一层第一次到达，一定是最右边的节点
                res.append(node.val)
            dfs(node.right, d + 1)
            dfs(node.left, d + 1)

        dfs(root, 0)
        return res
''',
  exp="""
**DFS（先右后左）**：按「根 → 右 → 左」的顺序遍历，每一层最先被访问的就是最右边的节点。用 `d == len(res)` 判断是不是第一次到达这一层。

**BFS**：按层遍历，每层只记录最后一个节点的值。

注意右视图不一定都在右子树上：如果右子树比较矮，更深的层看到的会是左子树的节点。

- 时间复杂度 O(n)，空间复杂度 O(h)。
""",
  tests=[([1, 2, 3, None, 5, None, 4],), ([1, 2, 3, 4, None, None, None, 5],), ([1, None, 3],), ([],)],
  known=[[1, 3, 4], [1, 3, 4, 5], [1, 3], []],
  gen=lambda r, i: (gtree(r, i, -100, 100),),
  brute=b199)


def b114(vals):
    out = []
    for v in preorder(tree(vals)):
        out += [v, None]
    return out[:-1]


P(114, "二叉树展开为链表", "二叉树", "中等",
  sig="flatten(root: Optional[TreeNode]) -> None",
  inplace="root",
  desc="""
给你二叉树的根节点 `root`，请**原地**将它展开为一个单链表：

- 展开后的单链表仍然使用 `TreeNode`，其中 `right` 指向链表中的下一个节点，`left` 始终为 `None`；
- 展开后的单链表顺序应该与二叉树的**先序遍历**顺序相同。

进阶：你可以使用 O(1) 额外空间吗？
""",
  cons=["树中节点数在范围 [0, 2000] 内", "-100 ≤ Node.val ≤ 100"],
  hints=["对于一个节点，如果它有左子树：找到左子树中**最右边**的节点（先序遍历中左子树的最后一个），把当前节点的右子树接到它的右边。",
         "然后把左子树整体移到右边，左指针置空，继续处理下一个节点。这样只需要 O(1) 额外空间。"],
  sol='''
class Solution:
    def flatten(self, root: Optional[TreeNode]) -> None:
        cur = root
        while cur:
            if cur.left:
                pre = cur.left
                while pre.right:            # 左子树中最右边的节点
                    pre = pre.right
                pre.right = cur.right       # 原右子树接到它后面
                cur.right = cur.left        # 左子树挪到右边
                cur.left = None
            cur = cur.right
''',
  exp="""
**O(1) 空间做法（类似 Morris 遍历）**：从根开始沿着 `right` 往下走，对每个有左子树的节点 `cur`：

1. 找到左子树里最右边的节点 `pre`，它是先序遍历中左子树的最后一个节点；
2. 把 `cur` 原来的右子树接到 `pre.right`；
3. 把左子树移到 `cur.right`，`cur.left` 置空。

简单做法：先用先序遍历把节点存进列表，再依次连接，空间 O(n)。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([1, 2, 5, 3, 4, None, 6],), ([],), ([0],)],
  known=[[1, None, 2, None, 3, None, 4, None, 5, None, 6], [], [0]],
  gen=lambda r, i: (gtree(r, i, -100, 100),),
  brute=b114)


def g105(r, i):
    n = size(r, i, 7, 30, 500)
    root = tree(rand_tree(r, n, vals=distinct(r, n, -3000, 3000)))
    return preorder(root), inorder(root)


def b105(pre, ino):
    if not pre:
        return None
    k = ino.index(pre[0])
    return harness.TreeNode(pre[0], b105(pre[1:k + 1], ino[:k]), b105(pre[k + 1:], ino[k + 1:]))


P(105, "从前序与中序遍历序列构造二叉树", "二叉树", "中等",
  sig="buildTree(preorder: List[int], inorder: List[int]) -> Optional[TreeNode]",
  desc="""
给定两个整数数组 `preorder` 和 `inorder`，其中 `preorder` 是二叉树的**先序遍历**，`inorder` 是同一棵树的**中序遍历**。请构造这棵二叉树并返回其根节点。

树中的节点值互不相同。
""",
  cons=["1 ≤ preorder.length ≤ 3000", "inorder.length == preorder.length", "节点值互不相同"],
  hints=["先序遍历的第一个元素一定是根。在中序遍历里找到根的位置，它左边是左子树，右边是右子树。",
         "用哈希表记录每个值在中序遍历中的下标，就能 O(1) 定位根；递归时传下标范围而不是切片。"],
  sol='''
class Solution:
    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        pos = {v: i for i, v in enumerate(inorder)}

        def build(p, lo, hi):
            # preorder[p] 是这棵子树的根，它的中序范围是 inorder[lo..hi]
            if lo > hi:
                return None
            root = TreeNode(preorder[p])
            k = pos[root.val]
            left_size = k - lo
            root.left = build(p + 1, lo, k - 1)
            root.right = build(p + 1 + left_size, k + 1, hi)
            return root

        return build(0, 0, len(inorder) - 1)
''',
  exp="""
**递归分治**：

- 先序：`[根, 左子树…, 右子树…]`
- 中序：`[左子树…, 根, 右子树…]`

先序的第一个是根；在中序中找到根的位置 `k`，就知道左子树有 `k - lo` 个节点，从而在先序中划分出左右子树的范围，递归构造。

用哈希表预存中序下标，避免每次线性查找。

- 时间复杂度 O(n)，空间复杂度 O(n)。
""",
  tests=[([3, 9, 20, 15, 7], [9, 3, 15, 20, 7]), ([-1], [-1]), ([1, 2], [2, 1])],
  known=[[3, 9, 20, None, None, 15, 7], [-1], [1, 2]],
  gen=g105, brute=lambda pre, ino: tree_list(b105(pre, ino)))


def b437(vals, target):
    cnt = 0
    for start in harness.tree_nodes(tree(vals)):
        stack = [(start, start.val)]
        while stack:
            n, s = stack.pop()
            if s == target:
                cnt += 1
            for c in (n.left, n.right):
                if c:
                    stack.append((c, s + c.val))
    return cnt


P(437, "路径总和 III", "二叉树", "中等",
  sig="pathSum(root: Optional[TreeNode], targetSum: int) -> int",
  desc="""
给定一个二叉树的根节点 `root` 和一个整数 `targetSum`，求该二叉树里节点值之和等于 `targetSum` 的**路径**的数目。

路径不需要从根节点开始，也不需要在叶子节点结束，但是路径方向必须是**向下**的（只能从父节点到子节点）。
""",
  cons=["二叉树的节点个数的范围是 [0, 1000]", "-10⁹ ≤ Node.val ≤ 10⁹", "-1000 ≤ targetSum ≤ 1000"],
  hints=["暴力：以每个节点为起点向下搜索，O(n²)。",
         "前缀和：从根到当前节点的路径和为 `cur`，那么以当前节点结尾、和为 target 的路径数 = 祖先中前缀和等于 `cur - target` 的个数。回溯时记得撤销。"],
  sol='''
class Solution:
    def pathSum(self, root: Optional[TreeNode], targetSum: int) -> int:
        cnt = defaultdict(int)
        cnt[0] = 1                  # 空前缀

        def dfs(node, cur):
            if node is None:
                return 0
            cur += node.val
            res = cnt[cur - targetSum]      # 以 node 结尾的合法路径数
            cnt[cur] += 1
            res += dfs(node.left, cur) + dfs(node.right, cur)
            cnt[cur] -= 1                   # 回溯：离开这条路径
            return res

        return dfs(root, 0)
''',
  exp="""
这是「和为 K 的子数组」在树上的版本。

**前缀和 + 回溯**：DFS 时维护从根到当前节点的路径和 `cur`，以及当前路径上各个前缀和出现的次数 `cnt`。以当前节点结尾、和为 `targetSum` 的路径条数等于 `cnt[cur - targetSum]`。

离开一个节点时要把它的前缀和从 `cnt` 中减掉，因为它不再在其他分支的路径上。

- 时间复杂度 O(n)，空间复杂度 O(h)。
""",
  tests=[([10, 5, -3, 3, 2, None, 11, 3, -2, None, 1], 8), ([5, 4, 8, 11, None, 13, 4, 7, 2, None, None, 5, 1], 22), ([], 0),
         ([1, -1, 1, -1], 0)],
  known=[3, 3, 0, 1],
  gen=lambda r, i: (gtree(r, i, -3, 3), r.randint(-3, 3)),
  brute=b437)


def g236(r, i):
    n = max(2, size(r, i, 7, 30, 500))
    vals = distinct(r, n, 0, 3 * n)
    p, q = r.sample(vals, 2)
    return rand_tree(r, n, vals=vals), p, q


def b236(vals, p, q):
    root = tree(vals)
    parent = {root.val: None}
    for n in harness.tree_nodes(root):
        for c in (n.left, n.right):
            if c:
                parent[c.val] = n.val
    anc = set()
    while p is not None:
        anc.add(p)
        p = parent[p]
    while q not in anc:
        q = parent[q]
    return q


P(236, "二叉树的最近公共祖先", "二叉树", "中等",
  kind="lca",
  sig="lowestCommonAncestor(root: TreeNode, p: TreeNode, q: TreeNode) -> TreeNode",
  inputs=["root", "p", "q"],
  starter='''# 二叉树节点已内置（不用再定义）：
# class TreeNode:
#     def __init__(self, val=0, left=None, right=None):
#         self.val = val
#         self.left = left
#         self.right = right

class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':
        pass
''',
  desc="""
给定一个二叉树，找到该树中两个指定节点 `p`、`q` 的**最近公共祖先**。

最近公共祖先是指：在 `p` 和 `q` 的所有公共祖先中，深度最大的那个节点。注意，一个节点也可以是它自己的祖先。

判题时的输入说明：`p`、`q` 给出的是节点的值（树中所有节点的值互不相同，且 `p`、`q` 都在树中），判题程序会找到对应的节点再传给你的函数。输出显示的是你返回的节点的值。
""",
  cons=["树中节点数目在范围 [2, 10⁵] 内", "所有 Node.val 互不相同", "p != q，且 p 和 q 均存在于给定的二叉树中"],
  hints=["递归函数 `f(node)`：在以 `node` 为根的子树中，如果找到了 `p` 或 `q` 就返回它，否则返回 `None`。",
         "如果左右子树都返回了非空结果，说明 `p`、`q` 分居两侧，当前节点就是答案；如果只有一侧非空，就把那一侧的结果往上传。"],
  sol='''
class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':
        if root is None or root is p or root is q:
            return root
        left = self.lowestCommonAncestor(root.left, p, q)
        right = self.lowestCommonAncestor(root.right, p, q)
        if left and right:          # p、q 分别在两侧
            return root
        return left or right
''',
  exp="""
**后序递归**：函数返回值的含义是「在这棵子树里找到的 p、q 或它们的公共祖先」。

- 遇到空节点、`p` 或 `q` 就直接返回它本身。
- 左右两边都找到了东西，说明 `p`、`q` 分别在两棵子树里，当前节点就是最近公共祖先。
- 只有一边找到，就把那边的结果往上传：要么是 `p`/`q` 本身，要么是已经找到的公共祖先。

为什么遇到 `p` 就可以直接返回而不用继续往下找 `q`？因为如果 `q` 在 `p` 下面，答案就是 `p`；如果 `q` 不在 `p` 下面，另一侧会找到 `q`。

- 时间复杂度 O(n)，空间复杂度 O(h)。
""",
  tests=[([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 1), ([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 4), ([1, 2], 1, 2)],
  known=[3, 5, 1],
  gen=g236, brute=b236)


def b124(vals):
    adj, nodes = graph(tree(vals))
    best = None
    for s in adj:
        stack = [(s, None, nodes[s].val)]
        while stack:
            u, par, total = stack.pop()
            best = total if best is None else max(best, total)
            for v in adj[u]:
                if v != par:
                    stack.append((v, u, total + nodes[v].val))
    return best


P(124, "二叉树中的最大路径和", "二叉树", "困难",
  sig="maxPathSum(root: Optional[TreeNode]) -> int",
  desc="""
二叉树中的**路径**被定义为一条节点序列，序列中每对相邻节点之间都存在一条边。同一个节点在一条路径序列中**至多出现一次**。该路径**至少包含一个**节点，且不一定经过根节点。

**路径和**是路径中各节点值的总和。给你一个二叉树的根节点 `root`，返回其**最大路径和**。
""",
  cons=["树中节点数目范围是 [1, 3 × 10⁴]", "-1000 ≤ Node.val ≤ 1000"],
  hints=["和「二叉树的直径」类似：枚举路径的最高点。以 `x` 为最高点的最大路径和 = x.val + 左边能提供的最大贡献 + 右边能提供的最大贡献。",
         "一个子树能向上提供的最大贡献 = 节点值 + max(左贡献, 右贡献, 0)。贡献为负时不如不要，取 0。"],
  sol='''
class Solution:
    def maxPathSum(self, root: Optional[TreeNode]) -> int:
        best = -inf

        def gain(node):
            """返回从 node 出发向下走，能得到的最大路径和（至少包含 node）。"""
            nonlocal best
            if node is None:
                return 0
            l = max(gain(node.left), 0)     # 负贡献直接舍弃
            r = max(gain(node.right), 0)
            best = max(best, node.val + l + r)  # 以 node 为最高点的路径
            return node.val + max(l, r)         # 往上只能选一边

        gain(root)
        return best
''',
  exp="""
每条路径都有唯一的「最高点」。以节点 `x` 为最高点的路径，可以同时向左、向右延伸；但当 `x` 作为别人路径的一部分向上传递时，只能选一边。

所以递归函数 `gain(x)` 返回「从 x 向下的单侧最大路径和」，同时用 `x.val + 左贡献 + 右贡献` 更新全局答案。子树贡献为负数时取 0，表示不往那边走。

注意答案初始值要设为负无穷，因为可能所有节点都是负数。

- 时间复杂度 O(n)，空间复杂度 O(h)。
""",
  tests=[([1, 2, 3],), ([-10, 9, 20, None, None, 15, 7],), ([-3],), ([2, -1],)],
  known=[6, 42, -3, 2],
  gen=lambda r, i: (rand_tree(r, size(r, i, 7, 30, 120), -20, 20),),
  brute=b124)

# ================================================================ 图论


def g200(r, i):
    m, n = (r.randint(1, 6), r.randint(1, 6)) if i < 10 else (r.randint(30, 50), r.randint(30, 50))
    p = r.choice([0.3, 0.5, 0.7])
    return ([["1" if r.random() < p else "0" for _ in range(n)] for _ in range(m)],)


def b200(grid):
    m, n = len(grid), len(grid[0])
    parent = list(range(m * n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a in range(m):
        for b in range(n):
            if grid[a][b] == "1":
                for c, d in ((a + 1, b), (a, b + 1)):
                    if c < m and d < n and grid[c][d] == "1":
                        parent[find(a * n + b)] = find(c * n + d)
    return len({find(a * n + b) for a in range(m) for b in range(n) if grid[a][b] == "1"})


P(200, "岛屿数量", "图论", "中等",
  sig="numIslands(grid: List[List[str]]) -> int",
  desc="""
给你一个由 `'1'`（陆地）和 `'0'`（水）组成的二维网格，请计算网格中**岛屿**的数量。

岛屿由水平方向或竖直方向上相邻的陆地连接形成，并且总是被水包围。你可以假设网格的四条边之外都是水。
""",
  cons=["1 ≤ m, n ≤ 300", "grid[i][j] 的值为 '0' 或 '1'"],
  hints=["遍历每个格子，遇到一块还没访问过的陆地，岛屿数加 1，然后把和它相连的所有陆地都标记为已访问。",
         "标记可以用 DFS / BFS（直接把访问过的 '1' 改成 '0'），也可以用并查集。注意网格很大时递归 DFS 可能太深，BFS 更稳。"],
  sol='''
class Solution:
    def numIslands(self, grid: List[List[str]]) -> int:
        m, n = len(grid), len(grid[0])
        count = 0
        for i in range(m):
            for j in range(n):
                if grid[i][j] != "1":
                    continue
                count += 1
                grid[i][j] = "0"            # 入队时就标记，避免重复入队
                q = deque([(i, j)])
                while q:
                    x, y = q.popleft()
                    for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                        if 0 <= a < m and 0 <= b < n and grid[a][b] == "1":
                            grid[a][b] = "0"
                            q.append((a, b))
        return count
''',
  exp="""
**连通块计数（洪水填充）**：每遇到一个还没被淹掉的 `'1'`，就说明发现了一座新岛，计数加 1，然后用 BFS 把与它相连的陆地全部改成 `'0'`。

要点：在**入队时**就标记为 `'0'`，而不是出队时，否则同一个格子可能被重复入队很多次。

也可以用 DFS 递归，但在 300×300 全是陆地的情况下递归深度可能达到 9 万层，Python 会超出递归限制。

- 时间复杂度 O(mn)，空间复杂度 O(min(m, n))（BFS 队列）。
""",
  tests=[([["1", "1", "1", "1", "0"], ["1", "1", "0", "1", "0"], ["1", "1", "0", "0", "0"], ["0", "0", "0", "0", "0"]],),
         ([["1", "1", "0", "0", "0"], ["1", "1", "0", "0", "0"], ["0", "0", "1", "0", "0"], ["0", "0", "0", "1", "1"]],),
         ([["0"]],), ([["1", "0", "1"], ["0", "1", "0"], ["1", "0", "1"]],)],
  known=[1, 3, 0, 5],
  gen=g200, brute=b200)


def g994(r, i):
    m, n = (r.randint(1, 5), r.randint(1, 5)) if i < 10 else (r.randint(8, 10), r.randint(8, 10))
    return ([[r.choice([0, 1, 1, 1, 2]) if r.random() > 0.1 else 0 for _ in range(n)] for _ in range(m)],)


def b994(grid):
    g = [row[:] for row in grid]
    minutes = 0
    while True:
        fresh = sum(row.count(1) for row in g)
        if fresh == 0:
            return minutes
        rot = [(i, j) for i in range(len(g)) for j in range(len(g[0])) if g[i][j] == 1 and any(
            0 <= a < len(g) and 0 <= b < len(g[0]) and g[a][b] == 2
            for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)))]
        if not rot:
            return -1
        for i, j in rot:
            g[i][j] = 2
        minutes += 1


P(994, "腐烂的橘子", "图论", "中等",
  sig="orangesRotting(grid: List[List[int]]) -> int",
  desc="""
在给定的 `m × n` 网格 `grid` 中，每个格子可以是以下三个值之一：

- `0`：空格子；
- `1`：新鲜橘子；
- `2`：腐烂的橘子。

每分钟，腐烂的橘子**上下左右**相邻的新鲜橘子都会腐烂。

返回直到格子中没有新鲜橘子为止所必须经过的**最小分钟数**。如果不可能做到，返回 `-1`。
""",
  cons=["1 ≤ m, n ≤ 10", "grid[i][j] 仅为 0、1 或 2"],
  hints=["这是一个**多源 BFS**：一开始把所有腐烂的橘子同时放进队列。",
         "按层扩散，每扩散一层就是过了一分钟。最后检查是否还有新鲜橘子剩下。"],
  sol='''
class Solution:
    def orangesRotting(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        q = deque()
        fresh = 0
        for i in range(m):
            for j in range(n):
                if grid[i][j] == 2:
                    q.append((i, j))
                elif grid[i][j] == 1:
                    fresh += 1
        minutes = 0
        while q and fresh:
            minutes += 1
            for _ in range(len(q)):         # 这一分钟要扩散的所有烂橘子
                x, y = q.popleft()
                for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= a < m and 0 <= b < n and grid[a][b] == 1:
                        grid[a][b] = 2
                        fresh -= 1
                        q.append((a, b))
        return minutes if fresh == 0 else -1
''',
  exp="""
**多源 BFS**：所有初始的烂橘子同时作为起点入队，然后一层一层向外扩散，每一层代表一分钟。

- 循环条件 `while q and fresh`：没有新鲜橘子了就不用再计时（否则会多算最后一层）。
- 结束后如果还有新鲜橘子，说明它们被空格隔开了，永远不会腐烂，返回 -1。

- 时间复杂度 O(mn)，空间复杂度 O(mn)。
""",
  tests=[([[2, 1, 1], [1, 1, 0], [0, 1, 1]],), ([[2, 1, 1], [0, 1, 1], [1, 0, 1]],), ([[0, 2]],), ([[0]],)],
  known=[4, -1, 0, 0],
  gen=g994, brute=b994)


def g207(r, i):
    n = r.randint(1, 6) if i < 10 else r.randint(50, 200)
    order = list(range(n))
    r.shuffle(order)
    rank = {c: k for k, c in enumerate(order)}
    edges = set()
    for _ in range(r.randint(0, 2 * n)):
        a, b = r.sample(range(n), 2) if n >= 2 else (0, 0)
        if a == b:
            continue
        if rank[a] < rank[b]:
            a, b = b, a        # 保证无环：先修课 rank 更小
        edges.add((a, b))
    edges = [list(e) for e in edges]
    if edges and r.random() < 0.5:
        a, b = r.choice(edges)
        edges.append([b, a] if r.random() < 0.5 else [b, r.randrange(n)])
    edges = [e for e in edges if e[0] != e[1]]
    r.shuffle(edges)
    return n, edges


def b207(n, pre):
    adj = [[] for _ in range(n)]
    for a, b in pre:
        adj[b].append(a)
    color = [0] * n

    def has_cycle(u):
        color[u] = 1
        for v in adj[u]:
            if color[v] == 1 or (color[v] == 0 and has_cycle(v)):
                return True
        color[u] = 2
        return False
    return not any(color[u] == 0 and has_cycle(u) for u in range(n))


P(207, "课程表", "图论", "中等",
  sig="canFinish(numCourses: int, prerequisites: List[List[int]]) -> bool",
  desc="""
你这个学期必须选修 `numCourses` 门课程，记为 `0` 到 `numCourses - 1`。

在选修某些课程之前需要先学完另一些课程。先修关系由数组 `prerequisites` 给出，其中 `prerequisites[i] = [a, b]` 表示：如果要学习课程 `a`，就**必须先**学完课程 `b`。

请你判断是否可能完成所有课程的学习。可以返回 `true`，否则返回 `false`。
""",
  cons=["1 ≤ numCourses ≤ 2000", "0 ≤ prerequisites.length ≤ 5000", "所有先修关系 [a, b] 互不相同"],
  hints=["把课程看成图的节点，`b → a` 是一条有向边。能学完所有课程 ⇔ 这张有向图里没有环。",
         "拓扑排序（Kahn 算法）：反复取出入度为 0 的课程学掉，并把它指向的课程入度减 1。最后学完的课程数等于总数就说明无环。"],
  sol='''
class Solution:
    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:
        graph = [[] for _ in range(numCourses)]
        indeg = [0] * numCourses
        for a, b in prerequisites:
            graph[b].append(a)          # 学完 b 才能学 a
            indeg[a] += 1
        q = deque(i for i in range(numCourses) if indeg[i] == 0)
        done = 0
        while q:
            u = q.popleft()
            done += 1
            for v in graph[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return done == numCourses
''',
  exp="""
本质是判断**有向图是否有环**。

**拓扑排序（BFS / Kahn 算法）**：统计每门课的入度（还有几门先修课没学）。把入度为 0 的课放进队列，每学完一门，就把依赖它的课入度减 1，减到 0 的入队。如果最终学完的课程数等于总数，说明没有环。

**DFS 三色标记**：0 = 未访问，1 = 正在访问（在当前递归栈上），2 = 已完成。DFS 时遇到状态为 1 的节点就说明有环。

- 时间复杂度 O(V + E)，空间复杂度 O(V + E)。
""",
  tests=[(2, [[1, 0]]), (2, [[1, 0], [0, 1]]), (3, [[1, 0], [2, 1], [0, 2]]), (4, [[1, 0], [2, 0], [3, 1], [3, 2]])],
  known=[True, False, False, True],
  gen=g207, brute=b207)


def g208(r, i):
    nops = r.randint(5, 15) if i < 10 else r.randint(200, 400)
    alpha = "ab" if i < 6 else "abc"
    ops, args = ["Trie"], [[]]
    for _ in range(nops):
        op = r.choice(["insert", "insert", "search", "startsWith"])
        ops.append(op)
        args.append([rstr(r, r.randint(1, 4), alpha)])
    return ops, args


def b208(ops, args):
    words, out = set(), [None]
    for op, (w,) in zip(ops[1:], args[1:]):
        if op == "insert":
            words.add(w)
            out.append(None)
        elif op == "search":
            out.append(w in words)
        else:
            out.append(any(x.startswith(w) for x in words))
    return out


P(208, "实现 Trie (前缀树)", "图论", "中等",
  cls="Trie",
  starter='''
class Trie:

    def __init__(self):
        pass

    def insert(self, word: str) -> None:
        pass

    def search(self, word: str) -> bool:
        pass

    def startsWith(self, prefix: str) -> bool:
        pass
''',
  desc="""
**Trie**（发音同 "try"，又称**前缀树**）是一种树形数据结构，用来高效地存储和检索字符串，常用于自动补全和拼写检查。

请你实现 `Trie` 类：

- `Trie()`：初始化前缀树对象。
- `insert(word)`：向前缀树中插入字符串 `word`。
- `search(word)`：如果字符串 `word` 在前缀树中（即之前被插入过），返回 `true`，否则返回 `false`。
- `startsWith(prefix)`：如果之前已经插入的某个字符串以 `prefix` 为前缀，返回 `true`，否则返回 `false`。
""",
  cons=["1 ≤ word.length, prefix.length ≤ 2000", "word 和 prefix 仅由小写英文字母组成", "insert、search 和 startsWith 调用次数总计不超过 3 × 10⁴ 次"],
  hints=["每个节点存一个「字符 → 子节点」的字典，外加一个标记 `is_end` 表示是否有单词在这里结束。",
         "`search` 和 `startsWith` 都是沿着字符往下走，区别在于 `search` 最后还要检查 `is_end`。"],
  sol='''
class Trie:

    def __init__(self):
        self.children = {}
        self.is_end = False

    def _walk(self, s):
        node = self
        for ch in s:
            node = node.children.get(ch)
            if node is None:
                return None
        return node

    def insert(self, word: str) -> None:
        node = self
        for ch in word:
            if ch not in node.children:
                node.children[ch] = Trie()
            node = node.children[ch]
        node.is_end = True

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and node.is_end

    def startsWith(self, prefix: str) -> bool:
        return self._walk(prefix) is not None
''',
  exp="""
每个 Trie 节点代表一个前缀：根是空前缀，从根沿着字符 `a → p → p` 走到的节点代表前缀 `"app"`。

- `insert`：沿着单词逐个字符往下走，缺少的子节点就新建，最后把终点标记为 `is_end = True`。
- `search`：沿着单词往下走，途中缺节点就返回 `false`；走完后还要检查 `is_end`（否则 `"app"` 会被当成在 `{"apple"}` 里）。
- `startsWith`：只要能走完前缀就返回 `true`。

子节点也可以用长度为 26 的数组存，速度更快但更占空间。

- 每次操作时间复杂度 O(L)，L 为字符串长度。
""",
  tests=[(["Trie", "insert", "search", "search", "startsWith", "insert", "search"],
          [[], ["cat"], ["cat"], ["ca"], ["ca"], ["ca"], ["ca"]]),
         (["Trie", "insert", "insert", "search", "startsWith", "startsWith"], [[], ["ab"], ["abc"], ["abcd"], ["abc"], ["b"]])],
  known=[[None, None, True, False, True, None, True], [None, None, None, False, True, False]],
  ex=1,
  gen=g208, brute=b208)
