# 回溯 · 二分查找 · 栈 · 堆
import bisect
import itertools
import re
from collections import Counter

from registry import P, arr, distinct, rstr, size

# ================================================================ 回溯

P(46, "全排列", "回溯", "中等",
  sig="permute(nums: List[int]) -> List[List[int]]",
  compare="unordered",
  desc="""
给定一个**不含重复数字**的数组 `nums`，返回它所有可能的全排列。你可以按任意顺序返回答案。
""",
  cons=["1 ≤ nums.length ≤ 6", "-10 ≤ nums[i] ≤ 10", "nums 中的所有整数互不相同"],
  hints=["回溯：依次决定第 1 个、第 2 个……位置放哪个数，用一个 `used` 数组记录哪些数已经用过。",
         "填满 n 个位置时，把当前排列的**副本**加入答案（`path[:]`），然后撤销选择继续尝试。"],
  sol='''
class Solution:
    def permute(self, nums: List[int]) -> List[List[int]]:
        res, path = [], []
        used = [False] * len(nums)

        def backtrack():
            if len(path) == len(nums):
                res.append(path[:])         # 注意要复制
                return
            for i, x in enumerate(nums):
                if not used[i]:
                    used[i] = True
                    path.append(x)
                    backtrack()
                    path.pop()              # 撤销选择
                    used[i] = False

        backtrack()
        return res
''',
  exp="""
**回溯模板**：`path` 是当前已经做出的选择，`used` 标记哪些数已经在 `path` 里。

1. `path` 长度等于 n 时，得到一个完整排列，**复制**一份加入答案（直接 `append(path)` 的话，之后 `path` 被修改，答案也会跟着变）。
2. 否则，尝试把每个还没用过的数放到下一个位置，递归，然后撤销。

也可以直接用 `itertools.permutations(nums)`，不过面试时一般要求手写。

- 时间复杂度 O(n · n!)，空间复杂度 O(n)（不算输出）。
""",
  tests=[([1, 2, 3],), ([0, 1],), ([1],)],
  known=[[[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]], [[0, 1], [1, 0]], [[1]]],
  gen=lambda r, i: (distinct(r, r.randint(1, 6), -10, 10),), ngen=8,
  brute=lambda nums: [list(p) for p in itertools.permutations(nums)])

P(78, "子集", "回溯", "中等",
  sig="subsets(nums: List[int]) -> List[List[int]]",
  compare="unordered_deep",
  desc="""
给你一个整数数组 `nums`，数组中的元素**互不相同**。返回该数组所有可能的子集（幂集）。

解集不能包含重复的子集。你可以按任意顺序返回解集，子集内元素的顺序也不限。
""",
  cons=["1 ≤ nums.length ≤ 10", "-10 ≤ nums[i] ≤ 10", "nums 中的所有元素互不相同"],
  hints=["每个元素都有「选」和「不选」两种状态，一共 2ⁿ 个子集。",
         "回溯：`backtrack(start)` 表示从下标 `start` 开始挑下一个元素，进入函数时先把当前 `path` 记为一个子集。"],
  sol='''
class Solution:
    def subsets(self, nums: List[int]) -> List[List[int]]:
        res, path = [], []

        def backtrack(start):
            res.append(path[:])             # 每个节点都是一个子集
            for i in range(start, len(nums)):
                path.append(nums[i])
                backtrack(i + 1)
                path.pop()

        backtrack(0)
        return res
''',
  exp="""
**回溯**：为了不重复，规定子集里的元素按下标递增的顺序选。`backtrack(start)` 从 `start` 开始选下一个元素，递归树上的每个节点（包括根节点的空集）都对应一个子集。

**迭代**写法：从 `[[]]` 开始，每处理一个数 `x`，就把已有的每个子集都加上 `x` 生成新子集：`res += [s + [x] for s in res]`。

**位运算**：`0 ~ 2ⁿ-1` 的每个二进制数对应一个子集，第 i 位为 1 表示选 `nums[i]`。

- 时间复杂度 O(n · 2ⁿ)，空间复杂度 O(n)。
""",
  tests=[([1, 2, 3],), ([0],)],
  known=[[[], [1], [2], [1, 2], [3], [1, 3], [2, 3], [1, 2, 3]], [[], [0]]],
  gen=lambda r, i: (distinct(r, r.randint(1, 10), -10, 10),), ngen=8,
  brute=lambda nums: [list(c) for k in range(len(nums) + 1) for c in itertools.combinations(nums, k)])

PHONE = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl", "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}

P(17, "电话号码的字母组合", "回溯", "中等",
  sig="letterCombinations(digits: str) -> List[str]",
  compare="unordered",
  desc="""
给定一个仅包含数字 `2-9` 的字符串，返回所有它能表示的字母组合，答案可以按任意顺序返回。

数字到字母的映射与手机九宫格按键相同（1 不对应任何字母）：

- `2`: abc　`3`: def　`4`: ghi　`5`: jkl
- `6`: mno　`7`: pqrs　`8`: tuv　`9`: wxyz

如果输入是空字符串，返回空列表。
""",
  cons=["0 ≤ digits.length ≤ 4", "digits[i] 是范围 ['2', '9'] 的一个数字"],
  hints=["回溯：第 i 层决定第 i 个数字选哪个字母。",
         "注意输入为空时要返回 `[]`，而不是 `[\"\"]`。"],
  sol='''
class Solution:
    def letterCombinations(self, digits: str) -> List[str]:
        if not digits:
            return []
        phone = {"2": "abc", "3": "def", "4": "ghi", "5": "jkl",
                 "6": "mno", "7": "pqrs", "8": "tuv", "9": "wxyz"}
        res, path = [], []

        def backtrack(i):
            if i == len(digits):
                res.append("".join(path))
                return
            for ch in phone[digits[i]]:
                path.append(ch)
                backtrack(i + 1)
                path.pop()

        backtrack(0)
        return res
''',
  exp="""
**回溯**：递归的第 `i` 层处理 `digits[i]`，依次尝试它对应的每个字母。到达末尾时把路径拼成字符串加入答案。

也可以用 `itertools.product(*(phone[d] for d in digits))` 一行生成。

- 时间复杂度 O(4ⁿ · n)，空间复杂度 O(n)。
""",
  tests=[("23",), ("",), ("2",), ("79",)],
  known=[["ad", "ae", "af", "bd", "be", "bf", "cd", "ce", "cf"], [], ["a", "b", "c"], None],
  gen=lambda r, i: (rstr(r, r.randint(1, 4), "23456789"),), ngen=8,
  brute=lambda d: ["".join(p) for p in itertools.product(*(PHONE[c] for c in d))] if d else [])


def g39(r, i):
    cands = distinct(r, r.randint(1, 5), 2, 15)
    return cands, r.randint(1, 18 if min(cands) <= 3 else 30)


def b39(cands, target):
    ways = [set() for _ in range(target + 1)]
    ways[0].add(())
    for c in cands:
        for t in range(c, target + 1):
            for w in ways[t - c]:
                ways[t].add(tuple(sorted(w + (c,))))
    return [list(w) for w in ways[target]]


P(39, "组合总和", "回溯", "中等",
  sig="combinationSum(candidates: List[int], target: int) -> List[List[int]]",
  compare="unordered_deep",
  desc="""
给你一个**无重复元素**的正整数数组 `candidates` 和一个目标整数 `target`，找出 `candidates` 中可以使数字和为 `target` 的所有**不同组合**，以列表形式返回。答案和组合内部的顺序都不限。

`candidates` 中的**同一个**数字可以**无限制重复**被选取。如果至少一个数字的被选数量不同，则两种组合是不同的。
""",
  cons=["1 ≤ candidates.length ≤ 30", "2 ≤ candidates[i] ≤ 40", "candidates 的所有元素互不相同", "1 ≤ target ≤ 40"],
  hints=["回溯时为了避免 `[2,3]` 和 `[3,2]` 这样的重复组合，规定只能从当前下标及之后选数。",
         "因为可以重复选，递归时下一层仍从下标 `i`（而不是 `i + 1`）开始。先排序还能在和超过 target 时提前剪枝。"],
  sol='''
class Solution:
    def combinationSum(self, candidates: List[int], target: int) -> List[List[int]]:
        candidates.sort()
        res, path = [], []

        def backtrack(start, remain):
            if remain == 0:
                res.append(path[:])
                return
            for i in range(start, len(candidates)):
                c = candidates[i]
                if c > remain:
                    break                   # 排过序，后面的更大，剪枝
                path.append(c)
                backtrack(i, remain - c)    # 可以重复使用 c，所以还是从 i 开始
                path.pop()

        backtrack(0, target)
        return res
''',
  exp="""
**回溯 + 剪枝**：

- 用 `start` 限制只能选下标不小于它的数，这样每个组合里的数按下标非递减排列，不会出现重复组合。
- 同一个数可以重复选，所以递归时传 `i` 而不是 `i + 1`。
- 先排序：一旦当前数大于剩余目标值，后面的数更大，直接 `break`。

- 时间复杂度取决于答案数量，最坏是指数级；空间复杂度 O(target)（递归深度）。
""",
  tests=[([2, 3, 6, 7], 7), ([2, 3, 5], 8), ([2], 1)],
  known=[[[2, 2, 3], [7]], [[2, 2, 2, 2], [2, 3, 3], [3, 5]], []],
  gen=g39, brute=b39)


def b22(n):
    res = []
    for p in itertools.product("()", repeat=2 * n):
        bal = 0
        for ch in p:
            bal += 1 if ch == "(" else -1
            if bal < 0:
                break
        if bal == 0:
            res.append("".join(p))
    return res


P(22, "括号生成", "回溯", "中等",
  sig="generateParenthesis(n: int) -> List[str]",
  compare="unordered",
  desc="""
数字 `n` 代表生成括号的对数，请设计一个函数，生成所有可能的并且**有效的**括号组合。答案顺序不限。
""",
  cons=["1 ≤ n ≤ 8"],
  hints=["逐个字符地构造：什么时候可以放左括号？什么时候可以放右括号？",
         "左括号数量 `< n` 时可以放左括号；右括号数量 `<` 左括号数量时可以放右括号。这样构造出来的一定合法。"],
  sol='''
class Solution:
    def generateParenthesis(self, n: int) -> List[str]:
        res, path = [], []

        def backtrack(left, right):     # 已用的左、右括号数
            if len(path) == 2 * n:
                res.append("".join(path))
                return
            if left < n:
                path.append("(")
                backtrack(left + 1, right)
                path.pop()
            if right < left:
                path.append(")")
                backtrack(left, right + 1)
                path.pop()

        backtrack(0, 0)
        return res
''',
  exp="""
**带约束的回溯**：只生成合法的前缀，而不是生成所有 2²ⁿ 个字符串再过滤。

- 左括号还没用完（`left < n`）就可以放 `(`；
- 已放的右括号少于左括号（`right < left`）才可以放 `)`，保证任何前缀中右括号都不会比左括号多。

答案个数是第 n 个卡特兰数。

- 时间复杂度 O(4ⁿ / √n)，空间复杂度 O(n)。
""",
  tests=[(3,), (1,), (2,), (4,), (5,), (6,), (7,), (8,)],
  known=[["((()))", "(()())", "(())()", "()(())", "()()()"], ["()"], ["(())", "()()"]],
  ex=2, brute=b22)


def g79(r, i):
    m, n = r.randint(1, 4), r.randint(1, 4)
    alpha = "AB" if i % 2 else "ABCD"
    board = [[r.choice(alpha) for _ in range(n)] for _ in range(m)]
    L = r.randint(1, min(7, m * n))
    if r.random() < 0.6:
        x, y = r.randrange(m), r.randrange(n)
        seen, word = {(x, y)}, board[x][y]
        for _ in range(L - 1):
            nxt = [(a, b) for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
                   if 0 <= a < m and 0 <= b < n and (a, b) not in seen]
            if not nxt:
                break
            x, y = r.choice(nxt)
            seen.add((x, y))
            word += board[x][y]
    else:
        word = rstr(r, L, alpha)
    return board, word


def b79(board, word):
    m, n = len(board), len(board[0])
    states = [((a, b), 1 << (a * n + b)) for a in range(m) for b in range(n) if board[a][b] == word[0]]
    for ch in word[1:]:
        nxt = set()
        for (x, y), mask in states:
            for a, b in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                bit = 1 << (a * n + b) if 0 <= a < m and 0 <= b < n else 0
                if bit and not mask & bit and board[a][b] == ch:
                    nxt.add(((a, b), mask | bit))
        states = list(nxt)
    return bool(states)


BOARD79 = [["C", "A", "T", "S"], ["O", "R", "E", "A"], ["D", "O", "G", "S"]]

P(79, "单词搜索", "回溯", "中等",
  sig="exist(board: List[List[str]], word: str) -> bool",
  desc="""
给定一个 `m × n` 的二维字符网格 `board` 和一个字符串单词 `word`。如果 `word` 存在于网格中，返回 `true`；否则返回 `false`。

单词必须按照字母顺序，通过**相邻**的单元格内的字母构成，「相邻」指水平或竖直方向上相邻。**同一个单元格内的字母不允许被重复使用**。
""",
  cons=["1 ≤ m, n ≤ 6", "1 ≤ word.length ≤ 15", "board 和 word 仅由大小写英文字母组成"],
  hints=["以每个格子为起点做 DFS，第 k 层匹配 `word[k]`。",
         "进入一个格子时把它临时改成特殊字符（如 `'#'`）表示已使用，回溯时再改回来。"],
  sol='''
class Solution:
    def exist(self, board: List[List[str]], word: str) -> bool:
        m, n = len(board), len(board[0])

        def dfs(i, j, k):
            if board[i][j] != word[k]:
                return False
            if k == len(word) - 1:
                return True
            tmp, board[i][j] = board[i][j], "#"     # 标记为已使用
            found = any(
                0 <= a < m and 0 <= b < n and dfs(a, b, k + 1)
                for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1))
            )
            board[i][j] = tmp                       # 回溯，恢复
            return found

        return any(dfs(i, j, 0) for i in range(m) for j in range(n))
''',
  exp="""
**DFS + 回溯**：从每个格子出发尝试匹配。`dfs(i, j, k)` 表示格子 `(i, j)` 是否能匹配 `word[k]`，以及从它出发能否匹配剩下的部分。

- 当前字符不匹配就返回 `false`；匹配到最后一个字符就返回 `true`。
- 把当前格子临时改成 `'#'`，防止同一条路径重复使用；搜索完四个方向后恢复原值。

剪枝技巧：如果 `word` 中某个字母的数量比网格里还多，可以直接返回 `false`；如果单词末尾字母在网格中出现得更少，可以把单词反过来搜。

- 时间复杂度 O(mn · 3ᴸ)，L 为单词长度；空间复杂度 O(L)。
""",
  tests=[(BOARD79, "CORE"), (BOARD79, "TEAS"), (BOARD79, "CARTS"), (BOARD79, "ACA"), ([["a"]], "a")],
  known=[True, True, False, False, True],
  gen=g79, brute=b79)


def b131(s):
    res = []
    n = len(s)
    for mask in range(1 << (n - 1)):
        parts, start = [], 0
        for i in range(n - 1):
            if mask >> i & 1:
                parts.append(s[start:i + 1])
                start = i + 1
        parts.append(s[start:])
        if all(p == p[::-1] for p in parts):
            res.append(parts)
    return res


P(131, "分割回文串", "回溯", "中等",
  sig="partition(s: str) -> List[List[str]]",
  compare="unordered",
  desc="""
给你一个字符串 `s`，请你将 `s` 分割成一些子串，使每个子串都是**回文串**。返回 `s` 所有可能的分割方案，方案之间的顺序不限。
""",
  cons=["1 ≤ s.length ≤ 16", "s 仅由小写英文字母组成"],
  hints=["回溯：从位置 `start` 开始，枚举第一段的结束位置 `end`，如果 `s[start:end+1]` 是回文，就把它放入路径并从 `end + 1` 继续。",
         "可以先用动态规划预处理 `is_pal[i][j]`，避免反复判断回文。"],
  sol='''
class Solution:
    def partition(self, s: str) -> List[List[str]]:
        n = len(s)
        # is_pal[i][j]：s[i..j] 是否是回文
        is_pal = [[True] * n for _ in range(n)]
        for i in range(n - 1, -1, -1):
            for j in range(i + 1, n):
                is_pal[i][j] = s[i] == s[j] and is_pal[i + 1][j - 1]
        res, path = [], []

        def backtrack(start):
            if start == n:
                res.append(path[:])
                return
            for end in range(start, n):
                if is_pal[start][end]:
                    path.append(s[start:end + 1])
                    backtrack(end + 1)
                    path.pop()

        backtrack(0)
        return res
''',
  exp="""
**回溯 + 回文预处理**：

1. 用 DP 预处理 `is_pal[i][j]`：`s[i] == s[j]` 且 `s[i+1..j-1]` 也是回文。注意 i 要从大到小遍历，保证用到的 `is_pal[i+1][j-1]` 已经算好。
2. 回溯时枚举下一段的结尾，只有回文段才继续递归。

- 时间复杂度 O(n · 2ⁿ)，空间复杂度 O(n²)。
""",
  tests=[("aab",), ("a",), ("aaa",), ("abba",)],
  known=[[["a", "a", "b"], ["aa", "b"]], [["a"]], None, None],
  gen=lambda r, i: (rstr(r, r.randint(1, 10), "ab" if i % 2 else "abc"),), ngen=10,
  brute=b131)


def b51(n):
    res = []
    for perm in itertools.permutations(range(n)):
        if len({r + c for r, c in enumerate(perm)}) == n and len({r - c for r, c in enumerate(perm)}) == n:
            res.append(["." * c + "Q" + "." * (n - c - 1) for c in perm])
    return res


P(51, "N 皇后", "回溯", "困难",
  sig="solveNQueens(n: int) -> List[List[str]]",
  compare="unordered",
  desc="""
按照国际象棋的规则，皇后可以攻击与之处在**同一行、同一列或同一斜线**上的棋子。

**n 皇后问题**研究的是如何将 `n` 个皇后放置在 `n × n` 的棋盘上，并且使皇后彼此之间不能相互攻击。

给你一个整数 `n`，返回所有不同的 n 皇后问题的解决方案，顺序不限。每一种解法包含一个不同的棋盘放置方案，其中 `'Q'` 和 `'.'` 分别代表皇后和空位。
""",
  cons=["1 ≤ n ≤ 9"],
  hints=["每一行恰好放一个皇后，所以按行回溯，每行枚举放在哪一列。",
         "用三个集合记录已占用的列、主对角线（`行 - 列` 相同）和副对角线（`行 + 列` 相同），O(1) 判断能否放置。"],
  sol='''
class Solution:
    def solveNQueens(self, n: int) -> List[List[str]]:
        res = []
        cols = [0] * n                      # cols[r]：第 r 行皇后所在的列
        used_col, used_d1, used_d2 = set(), set(), set()

        def backtrack(r):
            if r == n:
                res.append(["." * c + "Q" + "." * (n - c - 1) for c in cols])
                return
            for c in range(n):
                if c in used_col or r - c in used_d1 or r + c in used_d2:
                    continue
                cols[r] = c
                used_col.add(c); used_d1.add(r - c); used_d2.add(r + c)
                backtrack(r + 1)
                used_col.remove(c); used_d1.remove(r - c); used_d2.remove(r + c)

        backtrack(0)
        return res
''',
  exp="""
**按行回溯**：第 `r` 行枚举把皇后放在第 `c` 列，需要检查列和两条对角线是否已被占用：

- 同一条「左上到右下」的对角线上，`行 - 列` 相同；
- 同一条「右上到左下」的对角线上，`行 + 列` 相同。

用三个集合记录，判断和更新都是 O(1)。放满 n 行就生成一个棋盘。

更快的写法可以用整数的二进制位代替集合（位运算 N 皇后）。

- 时间复杂度 O(n!)，空间复杂度 O(n)。
""",
  tests=[(4,), (1,), (2,), (3,), (5,), (6,), (7,), (8,)],
  known=[[[".Q..", "...Q", "Q...", "..Q."], ["..Q.", "Q...", "...Q", ".Q.."]], [["Q"]], []],
  ex=2, brute=b51)

# ================================================================ 二分查找


def g35(r, i):
    nums = sorted(distinct(r, size(r, i, 6, 30, 2000), -10000, 10000))
    t = r.choice(nums) if r.random() < 0.5 else r.randint(-10001, 10001)
    return nums, t


P(35, "搜索插入位置", "二分查找", "简单",
  sig="searchInsert(nums: List[int], target: int) -> int",
  desc="""
给定一个**无重复元素的升序**数组和一个目标值，在数组中找到目标值，并返回其下标。如果目标值不存在于数组中，返回它将会被**按顺序插入**的位置。

请使用时间复杂度为 O(log n) 的算法。
""",
  cons=["1 ≤ nums.length ≤ 10⁴", "-10⁴ ≤ nums[i], target ≤ 10⁴", "nums 为无重复元素的升序数组"],
  hints=["答案就是「第一个大于等于 target 的元素的下标」。",
         "二分查找时，`nums[mid] < target` 说明答案在右边；否则答案在 mid 或它的左边。注意区间开闭要统一。"],
  sol='''
class Solution:
    def searchInsert(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums)           # 在 [lo, hi) 中找第一个 >= target 的位置
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] < target:
                lo = mid + 1
            else:
                hi = mid
        return lo
''',
  exp="""
这道题就是求 **lower_bound**：第一个 `>= target` 的位置。

用左闭右开区间 `[lo, hi)`，初始 `hi = len(nums)`（插入位置可能在最后）。

- `nums[mid] < target`：mid 及左边都不是答案，`lo = mid + 1`；
- 否则 mid 可能就是答案，`hi = mid`。

循环结束时 `lo == hi` 就是答案。Python 中等价于 `bisect.bisect_left(nums, target)`。

- 时间复杂度 O(log n)，空间复杂度 O(1)。
""",
  tests=[([1, 3, 5, 6], 5), ([1, 3, 5, 6], 2), ([1, 3, 5, 6], 7), ([1, 3, 5, 6], 0)],
  known=[2, 1, 4, 0],
  gen=g35, brute=bisect.bisect_left)


def g74(r, i):
    m, n = (r.randint(1, 4), r.randint(1, 4)) if i < 10 else (r.randint(20, 60), r.randint(20, 60))
    vals = sorted(arr(r, m * n, -1000, 1000 if i < 10 else 10000))
    mat = [vals[k * n:(k + 1) * n] for k in range(m)]
    # 题目要求下一行第一个数严格大于上一行最后一个数
    for k in range(1, m):
        if mat[k][0] <= mat[k - 1][-1]:
            shift = mat[k - 1][-1] - mat[k][0] + 1
            for kk in range(k, m):
                mat[kk] = [x + shift for x in mat[kk]]
    t = r.choice(r.choice(mat)) if r.random() < 0.5 else r.randint(mat[0][0] - 3, mat[-1][-1] + 3)
    return mat, t


P(74, "搜索二维矩阵", "二分查找", "中等",
  sig="searchMatrix(matrix: List[List[int]], target: int) -> bool",
  desc="""
给你一个满足下述两条性质的 `m × n` 整数矩阵：

- 每行中的整数从左到右按**非严格递增**顺序排列；
- 每行的第一个整数**大于**前一行的最后一个整数。

给你一个整数 `target`，如果 `target` 在矩阵中，返回 `true`；否则返回 `false`。
""",
  cons=["1 ≤ m, n ≤ 100", "-10⁴ ≤ matrix[i][j], target ≤ 10⁴"],
  hints=["把矩阵按行首尾相接，就是一个有序的一维数组。",
         "对下标 `0 ~ m*n-1` 做二分，一维下标 `k` 对应矩阵中的 `matrix[k // n][k % n]`。"],
  sol='''
class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        m, n = len(matrix), len(matrix[0])
        lo, hi = 0, m * n - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            x = matrix[mid // n][mid % n]   # 一维下标 -> 二维坐标
            if x == target:
                return True
            if x < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return False
''',
  exp="""
矩阵按行展开后是一个整体有序的数组，所以可以直接对 `0 ~ mn-1` 做一次二分查找，用 `divmod(k, n)` 把一维下标换算回行列。

也可以先二分找到目标所在的行，再在这一行里二分，复杂度相同。

- 时间复杂度 O(log(mn))，空间复杂度 O(1)。
""",
  tests=[([[2, 4, 7, 8], [11, 13, 15, 19], [22, 25, 31, 40]], 15), ([[2, 4, 7, 8], [11, 13, 15, 19], [22, 25, 31, 40]], 9),
         ([[1]], 1), ([[1, 3]], 3)],
  known=[True, False, True, True],
  gen=g74, brute=lambda m, t: any(t in row for row in m))


def g34(r, i):
    n = 0 if i == 0 else size(r, i, 8, 40, 3000)
    nums = sorted(arr(r, n, 0, max(1, n // 3)))
    t = r.choice(nums) if nums and r.random() < 0.6 else r.randint(-1, n // 3 + 1)
    return nums, t


def b34(nums, t):
    idx = [i for i, x in enumerate(nums) if x == t]
    return [idx[0], idx[-1]] if idx else [-1, -1]


P(34, "在排序数组中查找元素的第一个和最后一个位置", "二分查找", "中等",
  sig="searchRange(nums: List[int], target: int) -> List[int]",
  desc="""
给你一个按照**非递减顺序**排列的整数数组 `nums`，和一个目标值 `target`。请你找出给定目标值在数组中的**开始位置**和**结束位置**。

如果数组中不存在目标值 `target`，返回 `[-1, -1]`。请设计时间复杂度为 O(log n) 的算法。
""",
  cons=["0 ≤ nums.length ≤ 10⁵", "-10⁹ ≤ nums[i], target ≤ 10⁹", "nums 是一个非递减数组"],
  hints=["开始位置 = 第一个 `>= target` 的位置；结束位置 = 第一个 `>= target + 1` 的位置减 1。",
         "所以只需写一个 lower_bound 函数，调用两次。"],
  sol='''
class Solution:
    def searchRange(self, nums: List[int], target: int) -> List[int]:
        def lower_bound(x):             # 第一个 >= x 的下标
            lo, hi = 0, len(nums)
            while lo < hi:
                mid = (lo + hi) // 2
                if nums[mid] < x:
                    lo = mid + 1
                else:
                    hi = mid
            return lo

        start = lower_bound(target)
        if start == len(nums) or nums[start] != target:
            return [-1, -1]
        return [start, lower_bound(target + 1) - 1]
''',
  exp="""
**两次二分**，复用同一个 `lower_bound`：

- 开始位置：第一个 `>= target` 的下标。如果越界或者这个位置的值不是 `target`，说明不存在。
- 结束位置：第一个 `>= target + 1` 的下标减 1（整数数组才能这样做）。

Python 中等价于 `bisect_left(nums, target)` 和 `bisect_right(nums, target) - 1`。

- 时间复杂度 O(log n)，空间复杂度 O(1)。
""",
  tests=[([5, 7, 7, 8, 8, 10], 8), ([5, 7, 7, 8, 8, 10], 6), ([], 0), ([1], 1)],
  known=[[3, 4], [-1, -1], [-1, -1], [0, 0]],
  gen=g34, brute=b34)


def _rotated(r, i):
    nums = sorted(distinct(r, size(r, i, 8, 40, 3000), -10000, 10000))
    k = r.randrange(len(nums))
    return nums[k:] + nums[:k]


def g33(r, i):
    nums = _rotated(r, i)
    t = r.choice(nums) if r.random() < 0.6 else r.randint(-10001, 10001)
    return nums, t


P(33, "搜索旋转排序数组", "二分查找", "中等",
  sig="search(nums: List[int], target: int) -> int",
  desc="""
整数数组 `nums` 按升序排列，数组中的值**互不相同**。

在传递给函数之前，`nums` 在某个下标 `k` 上进行了**旋转**，变成 `[nums[k], ..., nums[n-1], nums[0], ..., nums[k-1]]`。例如 `[0,1,2,4,5,6,7]` 在下标 3 处旋转后变为 `[4,5,6,7,0,1,2]`。

给你旋转后的数组 `nums` 和一个整数 `target`，如果 `target` 存在于数组中，返回它的下标，否则返回 `-1`。请设计时间复杂度为 O(log n) 的算法。
""",
  cons=["1 ≤ nums.length ≤ 5000", "-10⁴ ≤ nums[i], target ≤ 10⁴", "nums 中的每个值都独一无二"],
  hints=["从中间切开后，左右两半**至少有一半是有序的**。比较 `nums[lo]` 和 `nums[mid]` 就能知道是哪一半。",
         "判断 target 是否落在有序的那一半的范围内：在就去那一半找，不在就去另一半。"],
  sol='''
class Solution:
    def search(self, nums: List[int], target: int) -> int:
        lo, hi = 0, len(nums) - 1
        while lo <= hi:
            mid = (lo + hi) // 2
            if nums[mid] == target:
                return mid
            if nums[lo] <= nums[mid]:               # 左半段 [lo, mid] 有序
                if nums[lo] <= target < nums[mid]:
                    hi = mid - 1
                else:
                    lo = mid + 1
            else:                                   # 右半段 [mid, hi] 有序
                if nums[mid] < target <= nums[hi]:
                    lo = mid + 1
                else:
                    hi = mid - 1
        return -1
''',
  exp="""
**二分时判断哪一半有序**：

- 如果 `nums[lo] <= nums[mid]`，左半段 `[lo, mid]` 是有序的。若 `target` 落在 `[nums[lo], nums[mid])` 里，就去左边找，否则去右边。
- 否则右半段 `[mid, hi]` 有序，同理判断 `target` 是否在 `(nums[mid], nums[hi]]` 里。

注意比较时用 `<=`：当 `lo == mid` 时左半段只有一个元素，也算有序。

- 时间复杂度 O(log n)，空间复杂度 O(1)。
""",
  tests=[([4, 5, 6, 7, 0, 1, 2], 0), ([4, 5, 6, 7, 0, 1, 2], 3), ([1], 0), ([3, 1], 1)],
  known=[4, -1, -1, 1],
  gen=g33, brute=lambda nums, t: nums.index(t) if t in nums else -1)

P(153, "寻找旋转排序数组中的最小值", "二分查找", "中等",
  sig="findMin(nums: List[int]) -> int",
  desc="""
已知一个长度为 `n` 的数组，预先按照升序排列，经过 `1` 到 `n` 次**旋转**后得到输入数组。例如 `[0,1,2,4,5,6,7]` 旋转 4 次后变为 `[4,5,6,7,0,1,2]`，旋转 7 次后变回 `[0,1,2,4,5,6,7]`。（旋转一次是指把最后一个元素移到最前面。）

给你一个元素值**互不相同**的数组 `nums`，它原来是一个升序排列的数组，并按上述情形进行了多次旋转。请你找出并返回数组中的**最小元素**。

你必须设计一个时间复杂度为 O(log n) 的算法。
""",
  cons=["1 ≤ n ≤ 5000", "-5000 ≤ nums[i] ≤ 5000", "nums 中的所有整数互不相同"],
  hints=["和数组的**最后一个元素**比较：最小值右边的数都比最后一个数小（或等于），最小值左边的数都比它大。",
         "`nums[mid] > nums[hi]` 说明最小值在 mid 右边；否则最小值在 mid 或它左边。"],
  sol='''
class Solution:
    def findMin(self, nums: List[int]) -> int:
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] > nums[hi]:
                lo = mid + 1        # 最小值一定在 mid 右边
            else:
                hi = mid            # mid 可能就是最小值
        return nums[lo]
''',
  exp="""
旋转数组由两段递增序列组成，最小值是第二段的开头。用 `nums[hi]` 作为参照：

- `nums[mid] > nums[hi]`：mid 在第一段，最小值在 mid 右边，`lo = mid + 1`；
- 否则 mid 在第二段，最小值是 mid 或在它左边，`hi = mid`。

为什么不和 `nums[lo]` 比较？因为如果数组根本没旋转（完全有序），`nums[mid] > nums[lo]` 会误导你往右走。

- 时间复杂度 O(log n)，空间复杂度 O(1)。
""",
  tests=[([3, 4, 5, 1, 2],), ([4, 5, 6, 7, 0, 1, 2],), ([11, 13, 15, 17],), ([2, 1],)],
  known=[1, 0, 11, 1],
  gen=lambda r, i: (_rotated(r, i),), brute=min)


def g4(r, i):
    m = r.randint(0, 6) if i < 10 else r.randint(200, 1000)
    n = r.randint(0 if m else 1, 6) if i < 10 else r.randint(200, 1000)
    return sorted(arr(r, m, -100, 100)), sorted(arr(r, n, -100, 100))


def b4(a, b):
    c = sorted(a + b)
    k = len(c)
    return c[k // 2] if k % 2 else (c[k // 2 - 1] + c[k // 2]) / 2


P(4, "寻找两个正序数组的中位数", "二分查找", "困难",
  sig="findMedianSortedArrays(nums1: List[int], nums2: List[int]) -> float",
  compare="float",
  desc="""
给定两个大小分别为 `m` 和 `n` 的正序（从小到大）数组 `nums1` 和 `nums2`。请你找出并返回这两个正序数组合并后的**中位数**。

算法的时间复杂度应该为 O(log(m+n))。与正确答案误差在 `10⁻⁵` 以内即视为正确。
""",
  cons=["0 ≤ m, n ≤ 1000", "1 ≤ m + n ≤ 2000", "-10⁶ ≤ nums1[i], nums2[i] ≤ 10⁶"],
  hints=["合并后排序是 O((m+n) log(m+n))，双指针归并到中间是 O(m+n)，都不满足要求。",
         "二分**划分位置**：在较短的数组里选 i 个、在另一个里选 j = (m+n+1)/2 - i 个放在左边，使左边最大值 ≤ 右边最小值。"],
  sol='''
class Solution:
    def findMedianSortedArrays(self, nums1: List[int], nums2: List[int]) -> float:
        a, b = nums1, nums2
        if len(a) > len(b):
            a, b = b, a                 # 保证在较短的数组上二分
        m, n = len(a), len(b)
        half = (m + n + 1) // 2         # 左半部分的元素个数
        lo, hi = 0, m
        while lo <= hi:
            i = (lo + hi) // 2          # a 中放在左边的个数
            j = half - i                # b 中放在左边的个数
            a_left = a[i - 1] if i > 0 else -inf
            a_right = a[i] if i < m else inf
            b_left = b[j - 1] if j > 0 else -inf
            b_right = b[j] if j < n else inf
            if a_left > b_right:
                hi = i - 1              # a 左边放多了
            elif b_left > a_right:
                lo = i + 1              # a 左边放少了
            else:
                left_max = max(a_left, b_left)
                if (m + n) % 2:
                    return float(left_max)
                return (left_max + min(a_right, b_right)) / 2
        return 0.0
''',
  exp="""
**二分划分**：把两个数组各切一刀，分成左右两部分，使得：

1. 左边元素总数 = `(m + n + 1) // 2`（总数为奇数时左边多一个）；
2. 左边所有元素 ≤ 右边所有元素，即 `a[i-1] <= b[j]` 且 `b[j-1] <= a[i]`。

满足后，中位数就是左边最大值（奇数），或左边最大值与右边最小值的平均（偶数）。

在较短的数组 `a` 上二分 `i`：若 `a[i-1] > b[j]`，说明 `a` 左边取多了，`i` 减小；若 `b[j-1] > a[i]`，`i` 增大。越界的位置用 ±∞ 代替。

- 时间复杂度 O(log min(m, n))，空间复杂度 O(1)。
""",
  tests=[([1, 3], [2]), ([1, 2], [3, 4]), ([], [1]), ([0, 0], [0, 0])],
  known=[2.0, 2.5, 1.0, 0.0],
  gen=g4, brute=b4)

# ================================================================ 栈


def g20(r, i):
    n = r.randint(1, 8) if i < 5 else r.randint(10, 30) if i < 10 else r.randint(500, 2000)
    if r.random() < 0.5:
        stack, s = [], ""
        pairs = {"(": ")", "[": "]", "{": "}"}
        while len(s) + len(stack) < n or stack:
            if stack and (len(s) + len(stack) >= n or r.random() < 0.5):
                s += pairs[stack.pop()]
            else:
                c = r.choice("([{")
                stack.append(c)
                s += c
        if r.random() < 0.3:
            k = r.randrange(len(s))
            s = s[:k] + r.choice("()[]{}") + s[k + 1:]
        return (s,)
    return (rstr(r, n, "()[]{}"),)


def b20(s):
    prev = None
    while prev != s:
        prev = s
        s = s.replace("()", "").replace("[]", "").replace("{}", "")
    return s == ""


P(20, "有效的括号", "栈", "简单",
  sig="isValid(s: str) -> bool",
  desc="""
给定一个只包括 `'('`、`')'`、`'{'`、`'}'`、`'['`、`']'` 的字符串 `s`，判断字符串是否有效。

有效字符串需满足：

1. 左括号必须用**相同类型**的右括号闭合；
2. 左括号必须以**正确的顺序**闭合；
3. 每个右括号都有一个对应的相同类型的左括号。
""",
  cons=["1 ≤ s.length ≤ 10⁴", "s 仅由括号 '()[]{}' 组成"],
  hints=["遇到左括号就入栈；遇到右括号时，栈顶必须是与之配对的左括号，否则无效。",
         "最后别忘了检查栈是否为空（例如 `\"((\"`）。"],
  sol='''
class Solution:
    def isValid(self, s: str) -> bool:
        pair = {")": "(", "]": "[", "}": "{"}
        stack = []
        for ch in s:
            if ch in pair:
                if not stack or stack.pop() != pair[ch]:
                    return False
            else:
                stack.append(ch)
        return not stack
''',
  exp="""
**栈**：最后出现的左括号要最先被闭合，正好符合栈「后进先出」的特点。

- 左括号入栈；
- 右括号：栈为空，或者弹出的栈顶不是对应的左括号，就无效；
- 遍历结束后栈必须为空。

小优化：字符串长度为奇数时一定无效。

- 时间复杂度 O(n)，空间复杂度 O(n)。
""",
  tests=[("()",), ("()[]{}",), ("(]",), ("([])",), ("([)]",), ("]",), ("((",)],
  known=[True, True, False, True, False, False, False],
  gen=g20, brute=b20)


def g155(r, i):
    nops = r.randint(5, 15) if i < 10 else r.randint(300, 600)
    ops, args, size_ = ["MinStack"], [[]], 0
    for _ in range(nops):
        if size_ == 0 or r.random() < 0.45:
            ops.append("push")
            args.append([r.randint(-20, 20) if i < 10 else r.randint(-10**4, 10**4)])
            size_ += 1
        else:
            op = r.choice(["pop", "top", "getMin"])
            ops.append(op)
            args.append([])
            if op == "pop":
                size_ -= 1
    return ops, args


def b155(ops, args):
    st, out = [], [None]
    for op, a in zip(ops[1:], args[1:]):
        if op == "push":
            st.append(a[0])
            out.append(None)
        elif op == "pop":
            st.pop()
            out.append(None)
        elif op == "top":
            out.append(st[-1])
        else:
            out.append(min(st))
    return out


P(155, "最小栈", "栈", "中等",
  cls="MinStack",
  starter='''
class MinStack:

    def __init__(self):
        pass

    def push(self, val: int) -> None:
        pass

    def pop(self) -> None:
        pass

    def top(self) -> int:
        pass

    def getMin(self) -> int:
        pass
''',
  desc="""
设计一个支持 `push`、`pop`、`top` 操作，并能在**常数时间**内检索到最小元素的栈。

实现 `MinStack` 类：

- `MinStack()`：初始化堆栈对象。
- `push(val)`：将元素 `val` 推入堆栈。
- `pop()`：删除堆栈顶部的元素。
- `top()`：获取堆栈顶部的元素。
- `getMin()`：获取堆栈中的最小元素。

`pop`、`top` 和 `getMin` 操作总是在**非空栈**上调用。
""",
  cons=["-2³¹ ≤ val ≤ 2³¹ - 1", "最多调用 3 × 10⁴ 次 push、pop、top 和 getMin"],
  hints=["只用一个变量记录最小值是不够的：最小值被 pop 掉以后，怎么知道新的最小值？",
         "再维护一个辅助栈，和主栈同步 push/pop，辅助栈的每个位置存「到这个位置为止的最小值」。"],
  sol='''
class MinStack:

    def __init__(self):
        self.stack = []
        self.mins = []      # mins[i] = stack[0..i] 中的最小值

    def push(self, val: int) -> None:
        self.stack.append(val)
        self.mins.append(min(val, self.mins[-1]) if self.mins else val)

    def pop(self) -> None:
        self.stack.pop()
        self.mins.pop()

    def top(self) -> int:
        return self.stack[-1]

    def getMin(self) -> int:
        return self.mins[-1]
''',
  exp="""
**辅助栈**：`mins` 和 `stack` 一样高，`mins[i]` 记录主栈从栈底到第 i 个元素为止的最小值。

- `push(val)`：`mins` 压入 `min(val, 当前最小值)`；
- `pop()`：两个栈同时弹出，弹出后 `mins` 的栈顶自然就是剩余元素的最小值。

也可以只用一个栈，每个位置存 `(val, 当前最小值)` 元组。

- 所有操作都是 O(1)，空间复杂度 O(n)。
""",
  tests=[(["MinStack", "push", "push", "push", "getMin", "pop", "top", "getMin"], [[], [-2], [0], [-3], [], [], [], []]),
         (["MinStack", "push", "push", "getMin", "pop", "getMin"], [[], [1], [1], [], [], []])],
  known=[[None, None, None, None, -3, None, 0, -2], [None, None, None, 1, None, 1]],
  ex=1, gen=g155, brute=b155)


def _enc(r, depth):
    parts = []
    for _ in range(r.randint(1, 3)):
        if depth > 0 and r.random() < 0.5:
            parts.append("%d[%s]" % (r.randint(1, 4), _enc(r, depth - 1)))
        else:
            parts.append(rstr(r, r.randint(1, 3), "abcxyz"))
    return "".join(parts)


def b394(s):
    while "[" in s:
        s = re.sub(r"(\d+)\[([a-z]*)\]", lambda m: m.group(2) * int(m.group(1)), s)
    return s


P(394, "字符串解码", "栈", "中等",
  sig="decodeString(s: str) -> str",
  desc="""
给定一个经过编码的字符串，返回它解码后的字符串。

编码规则为：`k[encoded_string]`，表示方括号内部的 `encoded_string` 正好重复 `k` 次，`k` 为正整数。编码可以嵌套。

你可以认为输入字符串总是有效的：没有额外的空格，方括号总是符合格式要求。原始数据不包含数字，所有数字只表示重复的次数，例如不会出现 `3a` 或 `2[4]` 这样的输入。
""",
  cons=["1 ≤ s.length ≤ 30", "s 由小写英文字母、数字和方括号 '[]' 组成", "s 中所有整数的取值范围为 [1, 300]"],
  hints=["遇到 `[` 时，要先「暂存」当前已经拼好的字符串和重复次数，开始处理括号内部；遇到 `]` 时再取出来拼接。这正是栈的用途。",
         "注意数字可能有多位，例如 `12[a]`。"],
  sol='''
class Solution:
    def decodeString(self, s: str) -> str:
        stack = []          # 保存 (进入括号前已有的字符串, 重复次数)
        cur, num = "", 0
        for ch in s:
            if ch.isdigit():
                num = num * 10 + int(ch)
            elif ch == "[":
                stack.append((cur, num))
                cur, num = "", 0
            elif ch == "]":
                prev, k = stack.pop()
                cur = prev + cur * k
            else:
                cur += ch
        return cur
''',
  exp="""
**栈**：`cur` 是当前这一层正在构造的字符串，`num` 是正在读取的数字。

- 读到数字：`num = num * 10 + 数字`（支持多位数）。
- 读到 `[`：把 `(cur, num)` 压栈，然后清空，开始构造括号内部。
- 读到 `]`：弹出 `(prev, k)`，当前层的结果是 `prev + cur * k`。
- 读到字母：追加到 `cur`。

也可以用递归：遇到 `[` 就递归解析括号内部，返回解码结果和结束位置。

- 时间复杂度 O(输出长度)，空间复杂度 O(输出长度)。
""",
  tests=[("3[a]2[bc]",), ("3[a2[c]]",), ("2[abc]3[cd]ef",), ("abc3[cd]xyz",), ("10[a]",)],
  known=["aaabcbc", "accaccacc", "abcabccdcdcdef", "abccdcdcdxyz", "aaaaaaaaaa"],
  gen=lambda r, i: (_enc(r, 1 if i < 5 else 3),), brute=b394)


def b739(t):
    res = []
    for i, x in enumerate(t):
        res.append(next((j - i for j in range(i + 1, len(t)) if t[j] > x), 0))
    return res


P(739, "每日温度", "栈", "中等",
  sig="dailyTemperatures(temperatures: List[int]) -> List[int]",
  desc="""
给定一个整数数组 `temperatures`，表示每天的温度，返回一个数组 `answer`，其中 `answer[i]` 是指对于第 `i` 天，下一个**更高温度**出现在几天后。如果气温在这之后都不会升高，请在该位置用 `0` 来代替。
""",
  cons=["1 ≤ temperatures.length ≤ 10⁵", "30 ≤ temperatures[i] ≤ 100"],
  hints=["这是典型的「下一个更大元素」问题。",
         "维护一个**单调递减**的栈存下标。遇到更高的温度时，栈顶那些更低的日子就找到了答案，依次弹出并记录天数差。"],
  sol='''
class Solution:
    def dailyTemperatures(self, temperatures: List[int]) -> List[int]:
        ans = [0] * len(temperatures)
        stack = []      # 还没找到更高温度的日子（下标），对应温度单调递减
        for i, t in enumerate(temperatures):
            while stack and temperatures[stack[-1]] < t:
                j = stack.pop()
                ans[j] = i - j
            stack.append(i)
        return ans
''',
  exp="""
**单调栈**：栈里存「还在等待更高温度」的日子的下标，从栈底到栈顶温度递减。

遍历到第 `i` 天时，只要栈顶那天的温度比今天低，它的答案就是 `i - j`，弹出；然后把今天入栈。遍历结束仍在栈中的日子，答案保持 0。

每个下标最多入栈、出栈一次。

- 时间复杂度 O(n)，空间复杂度 O(n)。
""",
  tests=[([73, 74, 75, 71, 69, 72, 76, 73],), ([30, 40, 50, 60],), ([30, 60, 90],), ([90, 80, 70],)],
  known=[[1, 1, 4, 2, 1, 1, 0, 0], [1, 1, 1, 0], [1, 1, 0], [0, 0, 0]],
  gen=lambda r, i: (arr(r, size(r, i, 8, 40, 2000), 30, 100),),
  brute=b739, bmax=10000)


def b84(h):
    best = 0
    for i in range(len(h)):
        low = h[i]
        for j in range(i, len(h)):
            low = min(low, h[j])
            best = max(best, low * (j - i + 1))
    return best


P(84, "柱状图中最大的矩形", "栈", "困难",
  sig="largestRectangleArea(heights: List[int]) -> int",
  desc="""
给定 `n` 个非负整数，用来表示柱状图中各个柱子的高度。每个柱子彼此相邻，且宽度为 1。

求在该柱状图中，能够勾勒出来的矩形的**最大面积**。
""",
  cons=["1 ≤ heights.length ≤ 10⁵", "0 ≤ heights[i] ≤ 10⁴"],
  hints=["枚举矩形的高度：以 `heights[i]` 为高的最大矩形，向左右延伸到第一个比它矮的柱子为止。",
         "用单调递增栈可以一次求出每根柱子左右两边第一个更矮的位置。在数组两端各加一个高度为 0 的哨兵可以简化代码。"],
  sol='''
class Solution:
    def largestRectangleArea(self, heights: List[int]) -> int:
        h = [0] + heights + [0]         # 两端哨兵
        stack = [0]                     # 单调递增栈（存下标）
        best = 0
        for i in range(1, len(h)):
            while h[i] < h[stack[-1]]:
                top = stack.pop()
                # 以 h[top] 为高：左边界是新的栈顶，右边界是 i（都不含）
                best = max(best, h[top] * (i - stack[-1] - 1))
            stack.append(i)
        return best
''',
  exp="""
**单调栈**：对于每根柱子，以它的高度为矩形高度时，矩形能向左右延伸到「第一根比它矮的柱子」为止。

维护一个高度单调递增的栈。当新柱子 `h[i]` 比栈顶矮时，栈顶柱子 `top` 的右边界就确定了（是 `i`），而它在栈里的下一个元素就是左边第一根比它矮的柱子。于是宽度 = `i - stack[-1] - 1`。

两端各加一根高度为 0 的哨兵：左边的保证栈永远不空，右边的保证最后所有柱子都会被弹出结算。

- 时间复杂度 O(n)，空间复杂度 O(n)。
""",
  tests=[([2, 1, 5, 6, 2, 3],), ([2, 4],), ([0],), ([3, 3, 3],)],
  known=[10, 4, 0, 9],
  gen=lambda r, i: (arr(r, size(r, i, 8, 40, 1500), 0, 10 if i < 10 else 10000),),
  brute=b84, bmax=12000)

# ================================================================ 堆


def g215(r, i):
    n = size(r, i, 8, 40, 2000)
    return arr(r, n, -20 if i < 10 else -10**4, 20 if i < 10 else 10**4), r.randint(1, n)


P(215, "数组中的第K个最大元素", "堆", "中等",
  sig="findKthLargest(nums: List[int], k: int) -> int",
  desc="""
给定整数数组 `nums` 和整数 `k`，请返回数组中第 `k` 个最大的元素。

请注意，你需要找的是数组**排序后**的第 `k` 个最大的元素，而不是第 `k` 个不同的元素。

你必须设计并实现时间复杂度为 O(n) 的算法解决此问题。
""",
  cons=["1 ≤ k ≤ nums.length ≤ 10⁵", "-10⁴ ≤ nums[i] ≤ 10⁴"],
  hints=["小顶堆：维护一个大小为 k 的最小堆，堆顶就是第 k 大，时间 O(n log k)。",
         "快速选择：像快速排序那样分区，但只递归进入答案所在的那一侧，平均 O(n)。用随机 pivot 并把等于 pivot 的元素单独分一组，避免大量重复元素时退化。"],
  sol='''
class Solution:
    def findKthLargest(self, nums: List[int], k: int) -> int:
        # 快速选择：三路划分
        while True:
            pivot = random.choice(nums)
            big = [x for x in nums if x > pivot]
            equal = [x for x in nums if x == pivot]
            if k <= len(big):
                nums = big
            elif k <= len(big) + len(equal):
                return pivot
            else:
                k -= len(big) + len(equal)
                nums = [x for x in nums if x < pivot]
''',
  exp="""
**快速选择（三路划分）**：随机选一个 `pivot`，把数组分成「大于」「等于」「小于」三组：

- 第 k 大在「大于」组里：在这一组中继续找第 k 大；
- 落在「等于」组里：答案就是 `pivot`；
- 否则在「小于」组里找第 `k - 大于数 - 等于数` 大。

每次平均丢掉一半元素，期望时间 O(n)。三路划分保证了大量重复元素时也不会退化。

**堆的做法**：`heapq.nlargest(k, nums)[-1]`，或者手动维护大小为 k 的小顶堆，时间 O(n log k)。

- 快速选择：平均时间 O(n)，空间 O(n)（这种写法会创建新列表；原地分区可做到 O(1)）。
""",
  tests=[([3, 2, 1, 5, 6, 4], 2), ([3, 2, 3, 1, 2, 4, 5, 5, 6], 4), ([1], 1)],
  known=[5, 4, 1],
  gen=g215, brute=lambda nums, k: sorted(nums, reverse=True)[k - 1])


def g347(r, i):
    m = r.randint(1, 5) if i < 10 else r.randint(20, 40)
    vals = distinct(r, m, -1000, 1000)
    freqs = r.sample(range(1, 3 * m + 2), m)
    nums = [v for v, f in zip(vals, freqs) for _ in range(f)]
    r.shuffle(nums)
    return nums, r.randint(1, m)


P(347, "前 K 个高频元素", "堆", "中等",
  sig="topKFrequent(nums: List[int], k: int) -> List[int]",
  compare="sorted",
  desc="""
给你一个整数数组 `nums` 和一个整数 `k`，请你返回其中出现频率**前 `k` 高**的元素。你可以按任意顺序返回答案。

题目保证答案唯一，也就是说，前 `k` 个高频元素的集合是唯一的。

进阶：你所设计算法的时间复杂度必须优于 O(n log n)。
""",
  cons=["1 ≤ nums.length ≤ 10⁵", "-10⁴ ≤ nums[i] ≤ 10⁴", "k 的取值范围是 [1, 数组中不相同的元素的个数]"],
  hints=["先用哈希表统计每个数出现的次数。",
         "然后可以用大小为 k 的小顶堆（O(n log k)），或者「桶排序」：出现次数最多为 n，按次数把数放进对应的桶里，从高到低取（O(n)）。"],
  sol='''
class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        cnt = Counter(nums)
        buckets = [[] for _ in range(len(nums) + 1)]   # buckets[f]：出现 f 次的数
        for x, f in cnt.items():
            buckets[f].append(x)
        res = []
        for f in range(len(nums), 0, -1):
            for x in buckets[f]:
                res.append(x)
                if len(res) == k:
                    return res
        return res
''',
  exp="""
**计数 + 桶排序**：

1. 用 `Counter` 统计频率；
2. 建 `n + 1` 个桶，第 `f` 个桶放出现了 `f` 次的数；
3. 从频率高的桶往低的桶依次取，取够 k 个就结束。

**堆的做法**：`heapq.nlargest(k, cnt.keys(), key=cnt.get)`，时间 O(n log k)。

- 桶排序：时间复杂度 O(n)，空间复杂度 O(n)。
""",
  tests=[([1, 1, 1, 2, 2, 3], 2), ([1], 1), ([4, 4, 5, 5, 5, 6, 7, 7, 7, 7], 2)],
  known=[[1, 2], [1], [5, 7]],
  gen=g347, brute=lambda nums, k: [x for x, _ in Counter(nums).most_common(k)])


def g295(r, i):
    nops = r.randint(4, 12) if i < 10 else r.randint(300, 600)
    ops, args, n = ["MedianFinder"], [[]], 0
    for _ in range(nops):
        if n == 0 or r.random() < 0.6:
            ops.append("addNum")
            args.append([r.randint(-10, 10) if i < 10 else r.randint(-10**5, 10**5)])
            n += 1
        else:
            ops.append("findMedian")
            args.append([])
    return ops, args


def b295(ops, args):
    vals, out = [], [None]
    for op, a in zip(ops[1:], args[1:]):
        if op == "addNum":
            bisect.insort(vals, a[0])
            out.append(None)
        else:
            k = len(vals)
            out.append(float(vals[k // 2]) if k % 2 else (vals[k // 2 - 1] + vals[k // 2]) / 2)
    return out


P(295, "数据流的中位数", "堆", "困难",
  cls="MedianFinder",
  compare="float_list",
  starter='''
class MedianFinder:

    def __init__(self):
        pass

    def addNum(self, num: int) -> None:
        pass

    def findMedian(self) -> float:
        pass
''',
  desc="""
**中位数**是有序整数列表中的中间值。如果列表的大小是偶数，则没有中间值，中位数是两个中间值的平均值。例如 `[2,3,4]` 的中位数是 `3`，`[2,3]` 的中位数是 `2.5`。

实现 `MedianFinder` 类：

- `MedianFinder()`：初始化对象。
- `addNum(num)`：将数据流中的整数 `num` 添加到数据结构中。
- `findMedian()`：返回到目前为止所有元素的中位数。与实际答案误差在 `10⁻⁵` 以内的答案都将被接受。
""",
  cons=["-10⁵ ≤ num ≤ 10⁵", "在调用 findMedian 之前，数据结构中至少有一个元素", "最多调用 5 × 10⁴ 次 addNum 和 findMedian"],
  hints=["把数据分成较小的一半和较大的一半。较小的一半用**大顶堆**，较大的一半用**小顶堆**，中位数就由两个堆顶决定。",
         "Python 的 `heapq` 只有小顶堆，可以存相反数来模拟大顶堆。每次插入后调整，保证两个堆的大小相差不超过 1。"],
  sol='''
class MedianFinder:

    def __init__(self):
        self.low = []       # 较小的一半，大顶堆（存相反数）
        self.high = []      # 较大的一半，小顶堆

    def addNum(self, num: int) -> None:
        # 先放进 low，再把 low 中最大的移到 high，保证 low 的元素都 <= high
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))
        # 保持 len(low) >= len(high)，且最多多一个
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def findMedian(self) -> float:
        if len(self.low) > len(self.high):
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2
''',
  exp="""
**对顶堆**：

- `low`：较小的一半，大顶堆（Python 里存相反数），堆顶是这一半的最大值；
- `high`：较大的一半，小顶堆，堆顶是这一半的最小值。

维持两个不变式：`low` 中所有数 ≤ `high` 中所有数；`len(low)` 等于 `len(high)` 或多 1。

插入时先放进 `low`，再把 `low` 的最大值挪到 `high`（保证第一个不变式），如果 `high` 比 `low` 多了，再挪一个回来（保证第二个不变式）。

中位数：总数为奇数时是 `low` 的堆顶，否则是两个堆顶的平均值。

- `addNum` 时间 O(log n)，`findMedian` 时间 O(1)。
""",
  tests=[(["MedianFinder", "addNum", "addNum", "findMedian", "addNum", "findMedian"], [[], [1], [2], [], [3], []]),
         (["MedianFinder", "addNum", "findMedian", "addNum", "findMedian"], [[], [-1], [], [-2], []])],
  known=[[None, None, None, 1.5, None, 2.0], [None, None, -1.0, None, -1.5]],
  ex=1, gen=g295, brute=b295)
