# 贪心算法 · 动态规划 · 多维动态规划 · 技巧
import itertools
import math
import re
from collections import Counter, deque
from functools import lru_cache

from registry import P, arr, distinct, rstr, size

# ================================================================ 贪心算法


def b121(p):
    return max([0] + [p[j] - p[i] for i in range(len(p)) for j in range(i + 1, len(p))])


P(121, "买卖股票的最佳时机", "贪心算法", "简单",
  sig="maxProfit(prices: List[int]) -> int",
  desc="""
给定一个数组 `prices`，它的第 `i` 个元素 `prices[i]` 表示一支给定股票第 `i` 天的价格。

你只能选择**某一天**买入这只股票，并选择在**未来的某一个不同的日子**卖出。计算你所能获取的最大利润。如果你不能获取任何利润，返回 `0`。
""",
  cons=["1 ≤ prices.length ≤ 10⁵", "0 ≤ prices[i] ≤ 10⁴"],
  hints=["如果在第 i 天卖出，最好的买入时机就是前 i 天中价格最低的那天。",
         "遍历时维护「到目前为止的最低价」，用今天的价格减去它更新答案。"],
  sol='''
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        lowest = inf
        best = 0
        for p in prices:
            lowest = min(lowest, p)         # 今天之前（含今天）的最低价
            best = max(best, p - lowest)    # 今天卖出的最大利润
        return best
''',
  exp="""
**一次遍历**：枚举卖出的日子，买入日一定选在它之前价格最低的那天。所以只需要边遍历边维护历史最低价 `lowest`，用 `p - lowest` 更新最大利润。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([7, 1, 5, 3, 6, 4],), ([7, 6, 4, 3, 1],), ([1],), ([2, 4, 1],)],
  known=[5, 0, 0, 2],
  gen=lambda r, i: (arr(r, size(r, i, 8, 40, 1500), 0, 20 if i < 10 else 10000),),
  brute=b121, bmax=10000)


def b55(nums):
    ok = [False] * len(nums)
    ok[0] = True
    for i, x in enumerate(nums):
        if ok[i]:
            for j in range(i + 1, min(len(nums), i + x + 1)):
                ok[j] = True
    return ok[-1]


P(55, "跳跃游戏", "贪心算法", "中等",
  sig="canJump(nums: List[int]) -> bool",
  desc="""
给你一个非负整数数组 `nums`，你最初位于数组的**第一个下标**。数组中的每个元素代表你在该位置可以跳跃的**最大长度**。

判断你是否能够到达最后一个下标，如果可以，返回 `true`；否则，返回 `false`。
""",
  cons=["1 ≤ nums.length ≤ 10⁴", "0 ≤ nums[i] ≤ 10⁵"],
  hints=["维护一个变量 `reach`：目前能到达的最远下标。",
         "从左到右遍历，如果当前位置 `i > reach`，说明连 `i` 都到不了；否则用 `i + nums[i]` 更新 `reach`。"],
  sol='''
class Solution:
    def canJump(self, nums: List[int]) -> bool:
        reach = 0                       # 目前能到达的最远位置
        for i, x in enumerate(nums):
            if i > reach:
                return False            # 位置 i 根本到不了
            reach = max(reach, i + x)
        return True
''',
  exp="""
**贪心**：只要能到达位置 `i`，就能到达 `i` 之前的所有位置。所以只需维护能到达的最远位置 `reach`。

遍历每个位置：如果 `i > reach`，后面的位置都到不了，返回 `false`；否则用 `i + nums[i]` 更新 `reach`。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([2, 3, 1, 1, 4],), ([3, 2, 1, 0, 4],), ([0],), ([2, 0, 0],), ([1, 0, 1],)],
  known=[True, False, True, True, False],
  gen=lambda r, i: ([r.choice([0, 0, 1, 1, 2, 3]) for _ in range(size(r, i, 8, 40, 2000))],),
  brute=b55, bmax=8000)


def b45(nums):
    n = len(nums)
    dist = [0] + [None] * (n - 1)
    q = deque([0])
    while q:
        u = q.popleft()
        for v in range(u + 1, min(n, u + nums[u] + 1)):
            if dist[v] is None:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist[-1]


def g45(r, i):
    n = size(r, i, 8, 40, 2000)
    nums, reach = [], 0
    for k in range(n):
        v = r.choice([0, 1, 1, 2, 3, 4])
        if v == 0 and k == reach and k < n - 1:
            v = r.randint(1, 4)         # 保证一定能到达终点
        nums.append(v)
        reach = max(reach, k + v)
    return (nums,)


P(45, "跳跃游戏 II", "贪心算法", "中等",
  sig="jump(nums: List[int]) -> int",
  desc="""
给定一个长度为 `n` 的整数数组 `nums`。初始位置在下标 `0`，`nums[i]` 表示从位置 `i` 向后跳转的**最大长度**。

返回到达下标 `n - 1` 的**最少跳跃次数**。题目保证一定可以到达 `n - 1`。
""",
  cons=["1 ≤ nums.length ≤ 10⁴", "0 ≤ nums[i] ≤ 1000", "题目保证可以到达 nums[n-1]"],
  hints=["可以把问题看成 BFS：第 k 跳能到达的位置是一段连续的区间。",
         "维护当前这一跳能到达的边界 `end` 和下一跳能到达的最远位置 `far`。走到 `end` 时，必须再跳一次，边界更新为 `far`。"],
  sol='''
class Solution:
    def jump(self, nums: List[int]) -> int:
        steps = 0
        end = 0         # 当前跳跃次数下能到达的最远边界
        far = 0         # 再跳一次能到达的最远位置
        for i in range(len(nums) - 1):      # 最后一个位置不用再起跳
            far = max(far, i + nums[i])
            if i == end:                    # 走到边界，必须再跳一次
                steps += 1
                end = far
        return steps
''',
  exp="""
**贪心（按层 BFS）**：用 `steps` 次跳跃能到达的位置是一段连续区间 `[?, end]`。在这个区间内遍历，算出从这些位置再跳一次最远能到的 `far`。当遍历到 `end` 时，就必须多跳一次，新的边界是 `far`。

循环只到 `n - 2`：如果遍历到最后一个位置，会在 `i == end` 时多算一次跳跃。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([2, 3, 1, 1, 4],), ([2, 3, 0, 1, 4],), ([0],), ([1, 2, 1, 1, 1],)],
  known=[2, 2, 0, 3],
  gen=g45, brute=b45, bmax=8000)


def b763(s):
    res, start = [], 0
    for i in range(len(s)):
        if not set(s[start:i + 1]) & set(s[i + 1:]):
            res.append(i + 1 - start)
            start = i + 1
    return res


P(763, "划分字母区间", "贪心算法", "中等",
  sig="partitionLabels(s: str) -> List[int]",
  desc="""
给你一个字符串 `s`。我们要把这个字符串划分为**尽可能多**的片段，同一字母最多出现在一个片段中。

注意，划分结果需要满足：将所有划分结果按顺序连接，得到的字符串仍然是 `s`。返回一个表示每个字符串片段长度的列表。
""",
  cons=["1 ≤ s.length ≤ 500", "s 仅由小写英文字母组成"],
  hints=["先记录每个字母**最后一次**出现的位置。",
         "从左往右扫描，维护当前片段必须延伸到的最远位置 `end`（片段中所有字母最后出现位置的最大值）。当 `i == end` 时，就可以在这里切一刀。"],
  sol='''
class Solution:
    def partitionLabels(self, s: str) -> List[int]:
        last = {ch: i for i, ch in enumerate(s)}    # 每个字母最后出现的位置
        res = []
        start = end = 0
        for i, ch in enumerate(s):
            end = max(end, last[ch])
            if i == end:                # 当前片段里的字母都不会再出现了
                res.append(end - start + 1)
                start = i + 1
        return res
''',
  exp="""
**贪心**：一个片段一旦包含了字母 `c`，就必须延伸到 `c` 最后一次出现的位置。

1. 预处理每个字母最后出现的下标 `last`。
2. 扫描时不断用 `last[ch]` 扩展当前片段的右边界 `end`。
3. 当 `i == end` 时，片段里所有字母都不会在后面出现了，在这里切开能让片段尽可能多。

- 时间复杂度 O(n)，空间复杂度 O(字符集大小)。
""",
  tests=[("abacdcdeffe",), ("eccbbbbdec",), ("abc",), ("zz",)],
  known=[[3, 4, 4], [10], [1, 1, 1], [2]],
  gen=lambda r, i: (rstr(r, size(r, i, 8, 40, 500), "abcdefghij"[:r.randint(2, 10)]),),
  brute=b763)

# ================================================================ 动态规划

P(70, "爬楼梯", "动态规划", "简单",
  sig="climbStairs(n: int) -> int",
  desc="""
假设你正在爬楼梯，需要 `n` 阶你才能到达楼顶。每次你可以爬 `1` 或 `2` 个台阶。你有多少种不同的方法可以爬到楼顶呢？
""",
  cons=["1 ≤ n ≤ 45"],
  hints=["到达第 n 阶的最后一步，要么是从第 n-1 阶爬 1 阶，要么是从第 n-2 阶爬 2 阶。",
         "所以 `f(n) = f(n-1) + f(n-2)`，就是斐波那契数列。只需要两个变量滚动计算。"],
  sol='''
class Solution:
    def climbStairs(self, n: int) -> int:
        a, b = 1, 1             # f(0), f(1)
        for _ in range(n - 1):
            a, b = b, a + b
        return b
''',
  exp="""
**动态规划**：设 `f(i)` 为爬到第 `i` 阶的方法数。最后一步要么跨 1 阶（来自 `i-1`），要么跨 2 阶（来自 `i-2`），所以

`f(i) = f(i-1) + f(i-2)`，`f(0) = f(1) = 1`。

只依赖前两项，用两个变量滚动即可。直接写递归而不加记忆化会是指数级复杂度。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[(2,), (3,), (1,), (5,), (10,), (30,), (44,), (45,)],
  known=[2, 3, 1, 8, 89],
  ex=2, brute=lambda n: round(((1 + 5 ** 0.5) / 2) ** (n + 1) / 5 ** 0.5))

P(118, "杨辉三角", "动态规划", "简单",
  sig="generate(numRows: int) -> List[List[int]]",
  desc="""
给定一个非负整数 `numRows`，生成**杨辉三角**的前 `numRows` 行。

在杨辉三角中，每一行的首尾都是 1，中间的每个数是它左上方和右上方的数的和。
""",
  cons=["1 ≤ numRows ≤ 30"],
  hints=["第 i 行有 i + 1 个数，首尾为 1。",
         "第 i 行的第 j 个数 = 第 i-1 行的第 j-1 个数 + 第 j 个数。"],
  sol='''
class Solution:
    def generate(self, numRows: int) -> List[List[int]]:
        res = [[1]]
        for _ in range(numRows - 1):
            prev = res[-1]
            row = [1] + [prev[j - 1] + prev[j] for j in range(1, len(prev))] + [1]
            res.append(row)
        return res
''',
  exp="""
逐行生成：新的一行首尾是 1，中间第 `j` 个数等于上一行第 `j-1` 和第 `j` 个数之和。

小技巧：把上一行错开一位相加也可以：`[a + b for a, b in zip([0] + prev, prev + [0])]`。

- 时间复杂度 O(numRows²)，空间复杂度 O(1)（不算输出）。
""",
  tests=[(5,), (1,), (2,), (10,), (30,)],
  known=[[[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1]], [[1]]],
  ex=2, brute=lambda n: [[math.comb(i, j) for j in range(i + 1)] for i in range(n)])


def b198(nums):
    @lru_cache(None)
    def f(i):
        return 0 if i >= len(nums) else max(f(i + 1), nums[i] + f(i + 2))
    return f(0)


P(198, "打家劫舍", "动态规划", "中等",
  sig="rob(nums: List[int]) -> int",
  desc="""
沿街有一排房屋，`nums[i]` 表示第 `i` 间房屋里存放的现金。

如果同一晚有**相邻**的两间房屋被闯入，就会触发警报。在不触发警报的前提下，求一晚上最多能拿到多少现金。
""",
  cons=["1 ≤ nums.length ≤ 100", "0 ≤ nums[i] ≤ 400"],
  hints=["对于第 i 间房，只有两种选择：拿（那就不能拿第 i-1 间）或不拿。",
         "`dp[i] = max(dp[i-1], dp[i-2] + nums[i])`，只依赖前两项。"],
  sol='''
class Solution:
    def rob(self, nums: List[int]) -> int:
        prev2, prev1 = 0, 0     # dp[i-2], dp[i-1]
        for x in nums:
            prev2, prev1 = prev1, max(prev1, prev2 + x)
        return prev1
''',
  exp="""
**动态规划**：`dp[i]` 表示只考虑前 `i` 间房时能拿到的最大金额。

- 不拿第 `i` 间：`dp[i-1]`；
- 拿第 `i` 间：那第 `i-1` 间就不能拿，`dp[i-2] + nums[i]`。

`dp[i] = max(dp[i-1], dp[i-2] + nums[i])`，用两个变量滚动。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([1, 2, 3, 1],), ([2, 7, 9, 3, 1],), ([5],), ([2, 1, 1, 2],)],
  known=[4, 12, 5, 4],
  gen=lambda r, i: (arr(r, size(r, i, 8, 40, 100), 0, 400),),
  brute=b198)


def b279(n):
    if math.isqrt(n) ** 2 == n:
        return 1
    m = n
    while m % 4 == 0:
        m //= 4
    if m % 8 == 7:
        return 4
    if any(math.isqrt(n - a * a) ** 2 == n - a * a for a in range(1, math.isqrt(n) + 1)):
        return 2
    return 3


P(279, "完全平方数", "动态规划", "中等",
  sig="numSquares(n: int) -> int",
  desc="""
给你一个整数 `n`，返回和为 `n` 的**完全平方数**的最少数量。

完全平方数是一个整数，其值等于另一个整数的平方，例如 `1`、`4`、`9` 和 `16` 都是完全平方数，而 `3` 和 `11` 不是。
""",
  cons=["1 ≤ n ≤ 10⁴"],
  hints=["这是一个完全背包问题：物品是所有不超过 n 的完全平方数，每个可以用无限次，求凑出 n 的最少物品数。",
         "`dp[i] = min(dp[i - j*j]) + 1`，其中 `j*j <= i`。"],
  sol='''
class Solution:
    def numSquares(self, n: int) -> int:
        squares = [j * j for j in range(1, isqrt(n) + 1)]
        dp = [0] + [inf] * n
        for i in range(1, n + 1):
            for s in squares:
                if s > i:
                    break
                dp[i] = min(dp[i], dp[i - s] + 1)
        return dp[n]
''',
  exp="""
**完全背包 DP**：`dp[i]` 表示和为 `i` 的完全平方数的最少个数。最后一个用的平方数是 `s`，那么前面的部分最少用 `dp[i - s]` 个：

`dp[i] = min(dp[i - s] + 1)`，对所有 `s = j² <= i` 取最小。

数学解法（拉格朗日四平方和定理）：答案一定不超过 4，并且 `n = 4ᵃ(8b + 7)` 时恰好为 4，可以 O(√n) 判断。

- DP：时间复杂度 O(n√n)，空间复杂度 O(n)。
""",
  tests=[(12,), (13,), (1,), (7,), (100,)],
  known=[3, 2, 1, 4, 1],
  gen=lambda r, i: (r.randint(1, 50) if i < 6 else r.randint(50, 1000) if i < 10 else r.randint(5000, 10000),),
  brute=b279)


def g322(r, i):
    coins = distinct(r, r.randint(1, 4), 1, 20 if i < 10 else 60)
    return coins, r.randint(0, 40) if i < 8 else r.randint(100, 3000)


def b322(coins, amount):
    dist = {0: 0}
    q = deque([0])
    while q:
        u = q.popleft()
        if u == amount:
            return dist[u]
        for c in coins:
            v = u + c
            if v <= amount and v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return -1


P(322, "零钱兑换", "动态规划", "中等",
  sig="coinChange(coins: List[int], amount: int) -> int",
  desc="""
给你一个整数数组 `coins`，表示不同面额的硬币；以及一个整数 `amount`，表示总金额。

计算并返回可以凑成总金额所需的**最少的硬币个数**。如果没有任何一种硬币组合能组成总金额，返回 `-1`。你可以认为每种硬币的数量是无限的。
""",
  cons=["1 ≤ coins.length ≤ 12", "1 ≤ coins[i] ≤ 2³¹ - 1", "0 ≤ amount ≤ 10⁴"],
  hints=["贪心（先用大面额）不一定对，例如 `coins = [1,3,4]`、`amount = 6`：贪心得到 4+1+1，最优是 3+3。",
         "完全背包：`dp[x] = min(dp[x - c] + 1)`，`dp[0] = 0`，凑不出的金额记为无穷大。"],
  sol='''
class Solution:
    def coinChange(self, coins: List[int], amount: int) -> int:
        dp = [0] + [inf] * amount       # dp[x]：凑出 x 的最少硬币数
        for x in range(1, amount + 1):
            for c in coins:
                if c <= x and dp[x - c] + 1 < dp[x]:
                    dp[x] = dp[x - c] + 1
        return dp[amount] if dp[amount] != inf else -1
''',
  exp="""
**完全背包 DP**：`dp[x]` 表示凑出金额 `x` 所需的最少硬币数。枚举最后一枚硬币 `c`：

`dp[x] = min(dp[x - c] + 1)`，对所有 `c <= x` 取最小值。

初始 `dp[0] = 0`，其余为无穷大；最后 `dp[amount]` 仍为无穷大说明凑不出来。

也可以看成从 0 出发、每步加一枚硬币的 BFS 最短路。

- 时间复杂度 O(amount × len(coins))，空间复杂度 O(amount)。
""",
  tests=[([1, 2, 5], 11), ([2], 3), ([1], 0), ([3, 7], 10), ([1, 3, 4], 6)],
  known=[3, -1, 0, 2, 2],
  gen=g322, brute=b322)


def g139(r, i):
    alpha = "ab" if i % 2 else "abc"
    words = sorted({rstr(r, r.randint(1, 3), alpha) for _ in range(r.randint(1, 5))})
    if r.random() < 0.6:
        s = "".join(r.choice(words) for _ in range(r.randint(1, 6 if i < 10 else 12)))
    else:
        s = rstr(r, r.randint(1, 10 if i < 10 else 20), alpha)
    return s, words


def b139(s, words):
    return re.fullmatch("(?:%s)*" % "|".join(map(re.escape, words)), s) is not None


P(139, "单词拆分", "动态规划", "中等",
  sig="wordBreak(s: str, wordDict: List[str]) -> bool",
  desc="""
给你一个字符串 `s` 和一个字符串列表 `wordDict` 作为字典。如果可以利用字典中出现的一个或多个单词拼接出 `s`，则返回 `true`。

不要求字典中出现的单词全部都使用，并且字典中的单词可以**重复使用**。
""",
  cons=["1 ≤ s.length ≤ 300", "1 ≤ wordDict.length ≤ 1000", "1 ≤ wordDict[i].length ≤ 20", "s 和 wordDict[i] 仅由小写英文字母组成", "wordDict 中的所有字符串互不相同"],
  hints=["`dp[i]` 表示 `s` 的前 i 个字符能否被拆分。",
         "`dp[i] = True` 当且仅当存在 j，使得 `dp[j]` 为真且 `s[j:i]` 在字典中。把字典放进集合以 O(1) 查找。"],
  sol='''
class Solution:
    def wordBreak(self, s: str, wordDict: List[str]) -> bool:
        words = set(wordDict)
        max_len = max(map(len, words))
        n = len(s)
        dp = [True] + [False] * n       # dp[i]：s[:i] 能否被拆分
        for i in range(1, n + 1):
            for j in range(max(0, i - max_len), i):
                if dp[j] and s[j:i] in words:
                    dp[i] = True
                    break
        return dp[n]
''',
  exp="""
**动态规划**：`dp[i]` 表示前缀 `s[:i]` 能否拆分成字典里的单词，`dp[0] = True`（空串）。

对每个 `i`，枚举最后一个单词的起点 `j`：如果 `dp[j]` 为真并且 `s[j:i]` 在字典中，那么 `dp[i]` 为真。

优化：最后一个单词的长度不超过字典中最长单词的长度，所以 `j` 只需从 `i - max_len` 开始枚举。

- 时间复杂度 O(n · L)，L 为最长单词长度（不计切片开销）；空间复杂度 O(n)。
""",
  tests=[("sunflower", ["sun", "flower"]), ("pineapplepie", ["pine", "apple", "pineapple", "pie"]), ("aaab", ["a", "aa"]),
         ("dogsandcats", ["dog", "dogs", "sand", "and", "cats", "cat"])],
  known=[True, True, False, True],
  gen=g139, brute=b139)


def b300(nums):
    dp = [1] * len(nums)
    for i in range(len(nums)):
        for j in range(i):
            if nums[j] < nums[i]:
                dp[i] = max(dp[i], dp[j] + 1)
    return max(dp)


P(300, "最长递增子序列", "动态规划", "中等",
  sig="lengthOfLIS(nums: List[int]) -> int",
  desc="""
给你一个整数数组 `nums`，找到其中**最长严格递增子序列**的长度。

子序列是由数组派生而来的序列：删除（或不删除）数组中的元素，而不改变其余元素的顺序。例如 `[3,6,2,7]` 是 `[0,3,1,6,2,2,7]` 的子序列。

进阶：你能将算法的时间复杂度降低到 O(n log n) 吗？
""",
  cons=["1 ≤ nums.length ≤ 2500", "-10⁴ ≤ nums[i] ≤ 10⁴"],
  hints=["O(n²) DP：`dp[i]` 表示以 `nums[i]` 结尾的最长递增子序列长度。",
         "O(n log n)：维护数组 `tails`，`tails[k]` 是长度为 k+1 的递增子序列的**最小结尾**。每来一个数，用二分找到第一个 ≥ 它的位置替换掉（或追加到末尾）。"],
  sol='''
class Solution:
    def lengthOfLIS(self, nums: List[int]) -> int:
        tails = []      # tails[k]：长度为 k+1 的递增子序列的最小结尾
        for x in nums:
            k = bisect_left(tails, x)
            if k == len(tails):
                tails.append(x)
            else:
                tails[k] = x
        return len(tails)
''',
  exp="""
**DP（O(n²)）**：`dp[i] = max(dp[j] + 1)`，其中 `j < i` 且 `nums[j] < nums[i]`。

**贪心 + 二分（O(n log n)）**：要让递增子序列尽可能长，就希望它的结尾尽可能小。`tails[k]` 记录长度为 `k+1` 的递增子序列能拥有的最小结尾，这个数组本身是严格递增的。

对每个数 `x`：用 `bisect_left` 找到第一个 `>= x` 的位置 `k`。如果 `k` 等于长度，说明 `x` 比所有结尾都大，可以接在最长的后面；否则用 `x` 替换 `tails[k]`，让长度为 `k+1` 的子序列结尾更小。

注意 `tails` 不一定是真实存在的某个子序列，但它的长度就是答案。

- 时间复杂度 O(n log n)，空间复杂度 O(n)。
""",
  tests=[([10, 9, 2, 5, 3, 7, 101, 18],), ([0, 1, 0, 3, 2, 3],), ([7, 7, 7, 7, 7, 7, 7],)],
  known=[4, 4, 1],
  gen=lambda r, i: (arr(r, size(r, i, 8, 40, 1500), -20 if i < 10 else -10**4, 20 if i < 10 else 10**4),),
  brute=b300, bmax=10000)


def g152(r, i):
    n = size(r, i, 8, 30, 500)
    if i < 10:
        return (arr(r, n, -3, 3),)
    nums = [r.choice([1, -1, 1, -1, 0]) for _ in range(n)]
    for _ in range(18):
        nums[r.randrange(n)] = r.choice([2, -2])
    return (nums,)


def b152(nums):
    best = nums[0]
    for i in range(len(nums)):
        p = 1
        for j in range(i, len(nums)):
            p *= nums[j]
            best = max(best, p)
    return best


P(152, "乘积最大子数组", "动态规划", "中等",
  sig="maxProduct(nums: List[int]) -> int",
  desc="""
给你一个整数数组 `nums`，请你找出数组中**乘积最大的非空连续子数组**，并返回该子数组所对应的乘积。

测试用例的答案是一个 32 位整数。
""",
  cons=["1 ≤ nums.length ≤ 2 × 10⁴", "-10 ≤ nums[i] ≤ 10", "nums 的任何子数组的乘积都保证是 32 位整数"],
  hints=["和最大子数组和不同：一个很小的负数乘上一个负数，可能变成最大的正数。",
         "同时维护以当前元素结尾的**最大乘积**和**最小乘积**。遇到负数时两者会交换角色。"],
  sol='''
class Solution:
    def maxProduct(self, nums: List[int]) -> int:
        hi = lo = best = nums[0]    # 以当前元素结尾的最大、最小乘积
        for x in nums[1:]:
            candidates = (x, hi * x, lo * x)
            hi, lo = max(candidates), min(candidates)
            best = max(best, hi)
        return best
''',
  exp="""
**DP：同时维护最大和最小**。以 `x` 结尾的子数组，乘积只可能来自三种情况：

- 只有 `x` 自己（从 `x` 重新开始，例如前面是 0）；
- 前面的最大乘积 × `x`；
- 前面的最小乘积 × `x`（`x` 为负时，最小的负数乘以它会变成最大的正数）。

新的 `hi`、`lo` 分别取这三个值的最大和最小。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([2, 3, -2, 4],), ([-2, 0, -1],), ([-2],), ([-2, 3, -4],)],
  known=[6, 0, -2, 24],
  gen=g152, brute=b152, bmax=5000)


def b416(nums):
    total = sum(nums)
    if total % 2:
        return False
    sums = {0}
    for x in nums:
        sums |= {s + x for s in sums}
    return total // 2 in sums


def g416(r, i):
    if i < 10:
        return (arr(r, r.randint(1, 12), 1, 20),)
    return (arr(r, r.randint(50, 150), 1, 100),)


P(416, "分割等和子集", "动态规划", "中等",
  sig="canPartition(nums: List[int]) -> bool",
  desc="""
给你一个**只包含正整数**的**非空**数组 `nums`。请你判断是否可以将这个数组分割成两个子集，使得两个子集的元素和相等。
""",
  cons=["1 ≤ nums.length ≤ 200", "1 ≤ nums[i] ≤ 100"],
  hints=["总和为奇数时肯定不行。否则问题变成：能否选出一些数，使它们的和恰好等于总和的一半。",
         "这是 0-1 背包：`dp[s]` 表示能否凑出和 `s`。每个数只能用一次，所以内层循环要**从大到小**遍历 s。"],
  sol='''
class Solution:
    def canPartition(self, nums: List[int]) -> bool:
        total = sum(nums)
        if total % 2:
            return False
        target = total // 2
        dp = [True] + [False] * target      # dp[s]：能否凑出和 s
        for x in nums:
            for s in range(target, x - 1, -1):  # 倒序，保证每个数只用一次
                if dp[s - x]:
                    dp[s] = True
        return dp[target]
''',
  exp="""
**0-1 背包**：两个子集和相等 ⇔ 能选出一部分数，和恰好为 `total / 2`。

`dp[s]` 表示能否用已处理过的数凑出 `s`。处理新数 `x` 时：`dp[s] = dp[s] or dp[s - x]`。内层循环必须从大到小，否则 `dp[s - x]` 可能已经在本轮被更新过，相当于把 `x` 用了多次。

Python 还可以用一个大整数当位集合：`bits |= bits << x`，最后检查第 `target` 位。

- 时间复杂度 O(n × target)，空间复杂度 O(target)。
""",
  tests=[([1, 5, 11, 5],), ([1, 2, 3, 5],), ([2, 2],), ([1],)],
  known=[True, False, True, False],
  gen=g416, brute=b416)


def b32(s):
    def valid(t):
        bal = 0
        for ch in t:
            bal += 1 if ch == "(" else -1
            if bal < 0:
                return False
        return bal == 0
    return max([0] + [j - i for i in range(len(s)) for j in range(i + 2, len(s) + 1, 2) if valid(s[i:j])])


P(32, "最长有效括号", "动态规划", "困难",
  sig="longestValidParentheses(s: str) -> int",
  desc="""
给你一个只包含 `'('` 和 `')'` 的字符串，找出最长有效（格式正确且连续）括号子串的长度。
""",
  cons=["0 ≤ s.length ≤ 3 × 10⁴", "s[i] 为 '(' 或 ')'"],
  hints=["用栈存下标：栈底始终放「最后一个没有被匹配的右括号的下标」，作为计算长度的参照。",
         "遇到 `(` 入栈；遇到 `)` 先弹出栈顶，如果栈空了，就把当前下标放进去当新的参照，否则当前有效长度 = `i - 栈顶`。"],
  sol='''
class Solution:
    def longestValidParentheses(self, s: str) -> int:
        stack = [-1]        # 栈底：最后一个没被匹配的位置
        best = 0
        for i, ch in enumerate(s):
            if ch == "(":
                stack.append(i)
            else:
                stack.pop()
                if not stack:
                    stack.append(i)     # 这个 ')' 无法匹配，作为新的分界点
                else:
                    best = max(best, i - stack[-1])
        return best
''',
  exp="""
**栈**：栈底保存一个「分界点」——最后一个无法匹配的位置（初始为 -1）。

- 遇到 `(`：把下标入栈。
- 遇到 `)`：弹出栈顶（尝试和一个 `(` 匹配）。
  - 如果弹完栈空了，说明这个 `)` 没有可匹配的左括号，把它的下标作为新的分界点入栈；
  - 否则，从栈顶之后到 `i` 都是有效的，长度为 `i - stack[-1]`。

**DP 做法**：`dp[i]` 表示以 `s[i]` 结尾的最长有效括号长度，分 `s[i-1] == '('` 和 `s[i-1] == ')'` 两种情况转移。

**双向计数**：从左到右数左右括号，相等时更新答案，右括号多了就清零；再从右到左做一遍。空间 O(1)。

- 时间复杂度 O(n)，空间复杂度 O(n)。
""",
  tests=[("(()",), (")()())",), ("",), ("()(())",), ("()(()",)],
  known=[2, 4, 0, 6, 2],
  gen=lambda r, i: (rstr(r, size(r, i, 8, 40, 3000), "()"),),
  brute=b32, bmax=200)

# ================================================================ 多维动态规划

P(62, "不同路径", "多维动态规划", "中等",
  sig="uniquePaths(m: int, n: int) -> int",
  desc="""
一个机器人位于一个 `m × n` 网格的左上角。机器人每次只能**向下**或者**向右**移动一步，它试图到达网格的右下角。

问总共有多少条不同的路径？
""",
  cons=["1 ≤ m, n ≤ 100", "题目数据保证答案小于等于 2 × 10⁹"],
  hints=["到达格子 `(i, j)` 只能从上方 `(i-1, j)` 或左方 `(i, j-1)` 过来。",
         "`dp[i][j] = dp[i-1][j] + dp[i][j-1]`，第一行和第一列都是 1。可以压缩成一维数组。"],
  sol='''
class Solution:
    def uniquePaths(self, m: int, n: int) -> int:
        dp = [1] * n            # 第一行全是 1
        for _ in range(1, m):
            for j in range(1, n):
                dp[j] += dp[j - 1]      # 上方（旧的 dp[j]）+ 左方（新的 dp[j-1]）
        return dp[-1]
''',
  exp="""
**动态规划**：`dp[i][j] = dp[i-1][j] + dp[i][j-1]`，边界上（第一行、第一列）只有一条路。

空间优化成一维：按行更新，`dp[j]` 在更新前存的是上一行的值（上方），`dp[j-1]` 已经是本行的新值（左方）。

**组合数学**：一共要走 `m-1` 步向下、`n-1` 步向右，答案是 `C(m+n-2, m-1)`，即 `math.comb(m + n - 2, m - 1)`。

- 时间复杂度 O(mn)，空间复杂度 O(n)。
""",
  tests=[(3, 7), (3, 2), (1, 1), (7, 3), (10, 10), (23, 12), (1, 100), (17, 17)],
  known=[28, 3, 1, 28],
  ex=2, brute=lambda m, n: math.comb(m + n - 2, m - 1))


def g64(r, i):
    m, n = (r.randint(1, 5), r.randint(1, 5)) if i < 10 else (r.randint(50, 100), r.randint(50, 100))
    return ([[r.randint(0, 9) for _ in range(n)] for _ in range(m)],)


def b64(grid):
    m, n = len(grid), len(grid[0])
    best = None
    for downs in itertools.combinations(range(m + n - 2), m - 1):
        i = j = 0
        total = grid[0][0]
        for step in range(m + n - 2):
            if step in downs:
                i += 1
            else:
                j += 1
            total += grid[i][j]
        best = total if best is None else min(best, total)
    return best


P(64, "最小路径和", "多维动态规划", "中等",
  sig="minPathSum(grid: List[List[int]]) -> int",
  desc="""
给定一个包含非负整数的 `m × n` 网格 `grid`，请找出一条从左上角到右下角的路径，使得路径上的数字总和为最小。

说明：每次只能**向下**或者**向右**移动一步。
""",
  cons=["1 ≤ m, n ≤ 200", "0 ≤ grid[i][j] ≤ 200"],
  hints=["到达 `(i, j)` 的最小路径和 = `grid[i][j]` + min(到达上方的最小和, 到达左方的最小和)。",
         "第一行只能从左边来，第一列只能从上边来。可以直接在 grid 上原地修改，或者用一维数组。"],
  sol='''
class Solution:
    def minPathSum(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        dp = [inf] * n
        dp[0] = 0
        for i in range(m):
            dp[0] += grid[i][0]
            for j in range(1, n):
                dp[j] = min(dp[j], dp[j - 1]) + grid[i][j]   # 上方 / 左方
        return dp[-1]
''',
  exp="""
**动态规划**：`dp[i][j]` 表示从左上角走到 `(i, j)` 的最小路径和：

`dp[i][j] = grid[i][j] + min(dp[i-1][j], dp[i][j-1])`

用一维数组按行滚动：更新前的 `dp[j]` 是上方的值，`dp[j-1]` 是本行左边刚算出的值。第一行时把 `dp` 初始化为无穷大（除了 `dp[0]`），就不用单独处理边界。

- 时间复杂度 O(mn)，空间复杂度 O(n)。
""",
  tests=[([[1, 3, 1], [1, 5, 1], [4, 2, 1]],), ([[1, 2, 3], [4, 5, 6]],), ([[5]],)],
  known=[7, 12, 5],
  gen=g64, brute=b64, bmax=400)


def b5(s):
    best = ""
    for i in range(len(s)):
        for j in range(i + len(best) + 1, len(s) + 1):
            t = s[i:j]
            if t == t[::-1]:
                best = t
    return best


P(5, "最长回文子串", "多维动态规划", "中等",
  sig="longestPalindrome(s: str) -> str",
  compare="palindrome",
  desc="""
给你一个字符串 `s`，找到 `s` 中最长的**回文子串**。如果有多个长度相同的最长回文子串，返回其中任意一个都算正确。
""",
  cons=["1 ≤ s.length ≤ 1000", "s 仅由数字和英文字母组成"],
  hints=["回文串是对称的：可以枚举回文中心，向两边扩展。",
         "中心有两种：单个字符（奇数长度）和两个字符之间（偶数长度），一共 2n - 1 个中心。"],
  sol='''
class Solution:
    def longestPalindrome(self, s: str) -> str:
        def expand(l, r):
            while l >= 0 and r < len(s) and s[l] == s[r]:
                l -= 1
                r += 1
            return l + 1, r             # 回文区间 [l+1, r)

        start, end = 0, 1
        for i in range(len(s)):
            for l, r in (expand(i, i), expand(i, i + 1)):   # 奇数、偶数长度
                if r - l > end - start:
                    start, end = l, r
        return s[start:end]
''',
  exp="""
**中心扩展**：每个回文串都有一个中心。枚举所有 `2n - 1` 个中心（n 个字符 + n-1 个空隙），从中心向两边扩展，直到两边字符不相等。

**动态规划**：`dp[i][j]` 表示 `s[i..j]` 是否回文，`dp[i][j] = s[i] == s[j] and dp[i+1][j-1]`。按子串长度从小到大填表，时间和空间都是 O(n²)。

更快的 Manacher 算法可以做到 O(n)，但面试中一般不要求。

- 中心扩展：时间复杂度 O(n²)，空间复杂度 O(1)。
""",
  tests=[("babad",), ("cbbd",), ("a",), ("racecarxyz",), ("ac",)],
  known=["bab", "bb", "a", "racecar", "a"],
  gen=lambda r, i: (rstr(r, size(r, i, 8, 40, 800), "ab" if i % 2 else "abc"),),
  brute=b5, bmax=200)


def b1143(a, b):
    @lru_cache(None)
    def f(i, j):
        if i == len(a) or j == len(b):
            return 0
        if a[i] == b[j]:
            return 1 + f(i + 1, j + 1)
        return max(f(i + 1, j), f(i, j + 1))
    return f(0, 0)


P(1143, "最长公共子序列", "多维动态规划", "中等",
  sig="longestCommonSubsequence(text1: str, text2: str) -> int",
  desc="""
给定两个字符串 `text1` 和 `text2`，返回这两个字符串的**最长公共子序列**的长度。如果不存在公共子序列，返回 `0`。

一个字符串的**子序列**是指这样一个新的字符串：它是由原字符串在不改变字符的相对顺序的情况下删除某些字符（也可以不删除任何字符）后组成的新字符串。例如 `"ace"` 是 `"abcde"` 的子序列。
""",
  cons=["1 ≤ text1.length, text2.length ≤ 1000", "text1 和 text2 仅由小写英文字符组成"],
  hints=["`dp[i][j]` 表示 `text1` 前 i 个字符和 `text2` 前 j 个字符的最长公共子序列长度。",
         "如果 `text1[i-1] == text2[j-1]`，`dp[i][j] = dp[i-1][j-1] + 1`；否则 `dp[i][j] = max(dp[i-1][j], dp[i][j-1])`。"],
  sol='''
class Solution:
    def longestCommonSubsequence(self, text1: str, text2: str) -> int:
        m, n = len(text1), len(text2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if text1[i - 1] == text2[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1] + 1
                else:
                    dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
        return dp[m][n]
''',
  exp="""
**二维 DP**：`dp[i][j]` 是 `text1[:i]` 和 `text2[:j]` 的最长公共子序列长度。

- 最后一个字符相同：它一定可以作为公共子序列的最后一个字符，`dp[i][j] = dp[i-1][j-1] + 1`；
- 不同：至少有一个字符用不上，`dp[i][j] = max(dp[i-1][j], dp[i][j-1])`。

多开一行一列（下标从 1 开始）可以省去边界判断。还可以压缩成两行或一行。

- 时间复杂度 O(mn)，空间复杂度 O(mn)。
""",
  tests=[("abcde", "ace"), ("abc", "abc"), ("abc", "def"), ("bsbininm", "jmjkbkjkv")],
  known=[3, 3, 0, 1],
  gen=lambda r, i: (rstr(r, size(r, i, 8, 30, 300), "abcd"), rstr(r, size(r, i, 8, 30, 300), "abcd")),
  brute=b1143, bmax=200)


def b72(a, b):
    @lru_cache(None)
    def f(i, j):
        if i == len(a):
            return len(b) - j
        if j == len(b):
            return len(a) - i
        if a[i] == b[j]:
            return f(i + 1, j + 1)
        return 1 + min(f(i + 1, j), f(i, j + 1), f(i + 1, j + 1))
    return f(0, 0)


P(72, "编辑距离", "多维动态规划", "中等",
  sig="minDistance(word1: str, word2: str) -> int",
  desc="""
给你两个单词 `word1` 和 `word2`，请返回将 `word1` 转换成 `word2` 所使用的**最少操作数**。

你可以对一个单词进行如下三种操作：

- 插入一个字符
- 删除一个字符
- 替换一个字符
""",
  cons=["0 ≤ word1.length, word2.length ≤ 500", "word1 和 word2 由小写英文字母组成"],
  hints=["`dp[i][j]` 表示把 `word1` 的前 i 个字符变成 `word2` 的前 j 个字符的最少操作数。",
         "末尾字符相同时 `dp[i][j] = dp[i-1][j-1]`；否则是 1 + min(删除 `dp[i-1][j]`，插入 `dp[i][j-1]`，替换 `dp[i-1][j-1]`)。"],
  sol='''
class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        m, n = len(word1), len(word2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for i in range(m + 1):
            dp[i][0] = i            # 删光
        for j in range(n + 1):
            dp[0][j] = j            # 全部插入
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if word1[i - 1] == word2[j - 1]:
                    dp[i][j] = dp[i - 1][j - 1]
                else:
                    dp[i][j] = 1 + min(dp[i - 1][j],      # 删除 word1[i-1]
                                       dp[i][j - 1],      # 插入 word2[j-1]
                                       dp[i - 1][j - 1])  # 替换
        return dp[m][n]
''',
  exp="""
**二维 DP**：`dp[i][j]` 表示 `word1[:i]` 变成 `word2[:j]` 的最少操作数。

- 边界：`dp[i][0] = i`（删掉 i 个字符），`dp[0][j] = j`（插入 j 个字符）。
- 末尾字符相同：不需要操作，`dp[i][j] = dp[i-1][j-1]`。
- 不同：考虑对 `word1` 的最后一步操作：
  - 删除 `word1[i-1]`：`dp[i-1][j] + 1`
  - 插入 `word2[j-1]`：`dp[i][j-1] + 1`
  - 把 `word1[i-1]` 替换成 `word2[j-1]`：`dp[i-1][j-1] + 1`

- 时间复杂度 O(mn)，空间复杂度 O(mn)（可以压缩到 O(n)）。
""",
  tests=[("kitten", "sitting"), ("sunday", "saturday"), ("", "abc"), ("horse", "ros"), ("abc", "abc")],
  known=[3, 3, 3, 3, 0],
  gen=lambda r, i: (rstr(r, size(r, i, 6, 25, 200) - 1, "abc"), rstr(r, size(r, i, 6, 25, 200) - 1, "abc")),
  brute=b72, bmax=150)

# ================================================================ 技巧


def g136(r, i):
    m = size(r, i, 5, 30, 1500)
    vals = distinct(r, m, -30000, 30000)
    nums = vals[1:] * 2 + vals[:1]
    r.shuffle(nums)
    return (nums,)


P(136, "只出现一次的数字", "技巧", "简单",
  sig="singleNumber(nums: List[int]) -> int",
  desc="""
给你一个**非空**整数数组 `nums`，除了某个元素只出现一次以外，其余每个元素均出现两次。找出那个只出现了一次的元素。

你必须设计并实现线性时间复杂度的算法来解决此问题，且该算法只使用常量额外空间。
""",
  cons=["1 ≤ nums.length ≤ 3 × 10⁴", "-3 × 10⁴ ≤ nums[i] ≤ 3 × 10⁴", "除了某个元素只出现一次以外，其余每个元素均出现两次"],
  hints=["异或运算有两个性质：`a ^ a = 0`，`a ^ 0 = a`，并且满足交换律和结合律。",
         "把所有数异或起来，成对出现的数会互相抵消。"],
  sol='''
class Solution:
    def singleNumber(self, nums: List[int]) -> int:
        res = 0
        for x in nums:
            res ^= x
        return res
''',
  exp="""
**异或**：`x ^ x = 0`，`x ^ 0 = x`，且异或满足交换律和结合律。所以把所有数异或在一起，出现两次的数两两抵消成 0，剩下的就是只出现一次的数。负数同样适用。

一行写法：`functools.reduce(operator.xor, nums)`。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([2, 2, 1],), ([4, 1, 2, 1, 2],), ([1],)],
  known=[1, 4, 1],
  gen=g136, brute=lambda nums: next(x for x, c in Counter(nums).items() if c == 1))


def g169(r, i):
    n = size(r, i, 7, 40, 3000)
    maj = r.randint(-100, 100)
    k = n // 2 + 1 + r.randint(0, n // 4)
    nums = [maj] * k + [r.randint(-100, 100) for _ in range(n - k)]
    r.shuffle(nums)
    return (nums,)


P(169, "多数元素", "技巧", "简单",
  sig="majorityElement(nums: List[int]) -> int",
  desc="""
给定一个大小为 `n` 的数组 `nums`，返回其中的**多数元素**。多数元素是指在数组中出现次数**大于** `⌊n/2⌋` 的元素。

你可以假设数组是非空的，并且给定的数组总是存在多数元素。

进阶：尝试设计时间复杂度为 O(n)、空间复杂度为 O(1) 的算法解决此问题。
""",
  cons=["1 ≤ n ≤ 5 × 10⁴", "-10⁹ ≤ nums[i] ≤ 10⁹"],
  hints=["哈希表计数或排序后取中间元素都可以，但不满足 O(1) 空间或 O(n) 时间。",
         "摩尔投票：维护候选人和票数。遇到相同的数票数 +1，不同的数票数 -1，票数为 0 时换候选人。多数元素的票数一定抵消不完。"],
  sol='''
class Solution:
    def majorityElement(self, nums: List[int]) -> int:
        candidate, votes = None, 0
        for x in nums:
            if votes == 0:
                candidate = x
            votes += 1 if x == candidate else -1
        return candidate
''',
  exp="""
**摩尔投票法**：把多数元素看成一方，其他所有元素看成另一方，两两「同归于尽」。因为多数元素的数量超过一半，最后剩下的一定是它。

实现：维护 `candidate` 和 `votes`。票数为 0 时把当前元素设为候选人；遇到相同元素票数加 1，否则减 1。

其他做法：排序后 `nums[n // 2]` 一定是多数元素（O(n log n)）；或者用 `Counter` 计数（O(n) 空间）。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([3, 2, 3],), ([2, 2, 1, 1, 1, 2, 2],), ([1],)],
  known=[3, 2, 1],
  gen=g169, brute=lambda nums: Counter(nums).most_common(1)[0][0])

P(75, "颜色分类", "技巧", "中等",
  sig="sortColors(nums: List[int]) -> None",
  inplace="nums",
  desc="""
给定一个包含红色、白色和蓝色、共 `n` 个元素的数组 `nums`，**原地**对它们进行排序，使得相同颜色的元素相邻，并按照红色、白色、蓝色的顺序排列。

我们使用整数 `0`、`1` 和 `2` 分别表示红色、白色和蓝色。请不要使用库内置的 sort 函数。

进阶：你能想出一个仅使用常数空间的**一趟扫描**算法吗？
""",
  cons=["1 ≤ n ≤ 300", "nums[i] 为 0、1 或 2"],
  hints=["两趟扫描：先数出 0、1、2 各有多少个，再按数量回填。",
         "一趟扫描（荷兰国旗问题）：用三个指针，`p0` 是下一个 0 该放的位置，`p2` 是下一个 2 该放的位置，`i` 扫描。遇到 2 和 `p2` 交换后，`i` 不要前进。"],
  sol='''
class Solution:
    def sortColors(self, nums: List[int]) -> None:
        p0, i, p2 = 0, 0, len(nums) - 1
        # [0, p0) 全是 0；[p0, i) 全是 1；(p2, n) 全是 2
        while i <= p2:
            if nums[i] == 0:
                nums[i], nums[p0] = nums[p0], nums[i]
                p0 += 1
                i += 1
            elif nums[i] == 2:
                nums[i], nums[p2] = nums[p2], nums[i]
                p2 -= 1             # 换过来的数还没检查，i 不动
            else:
                i += 1
''',
  exp="""
**荷兰国旗问题（三指针）**：维护三个区域：

- `[0, p0)` 都是 0；
- `[p0, i)` 都是 1；
- `(p2, n-1]` 都是 2；
- `[i, p2]` 是还没处理的部分。

遇到 0 就和 `p0` 交换（换过来的一定是 1，所以 `i` 可以前进）；遇到 2 就和 `p2` 交换，但换过来的数还没检查过，`i` 不能前进；遇到 1 直接前进。

- 时间复杂度 O(n)，一趟扫描；空间复杂度 O(1)。
""",
  tests=[([2, 0, 2, 1, 1, 0],), ([2, 0, 1],), ([0],), ([1, 1],)],
  known=[[0, 0, 1, 1, 2, 2], [0, 1, 2], [0], [1, 1]],
  gen=lambda r, i: (arr(r, size(r, i, 8, 40, 300), 0, 2),),
  brute=sorted)


def b31(nums):
    perms = sorted(set(itertools.permutations(nums)))
    k = perms.index(tuple(nums))
    return list(perms[(k + 1) % len(perms)])


P(31, "下一个排列", "技巧", "中等",
  sig="nextPermutation(nums: List[int]) -> None",
  inplace="nums",
  desc="""
整数数组的一个**排列**就是将其所有成员以序列或线性顺序排列。整数数组的**下一个排列**是指其整数的下一个**字典序更大**的排列：把它所有的排列按字典序从小到大排好后，紧跟在它后面的那一个。如果不存在更大的排列，那么数组必须重排为字典序最小的排列（即升序排列）。

例如：`[1,2,3]` 的下一个排列是 `[1,3,2]`；`[2,3,1]` 的下一个排列是 `[3,1,2]`；`[3,2,1]` 的下一个排列是 `[1,2,3]`。

给你一个整数数组 `nums`，找出它的下一个排列。必须**原地**修改，只允许使用额外常数空间。
""",
  cons=["1 ≤ nums.length ≤ 100", "0 ≤ nums[i] ≤ 100"],
  hints=["从后往前找第一个「下降」的位置 `i`，即 `nums[i] < nums[i+1]`。它后面的部分是非递增的，已经是这部分的最大排列了。",
         "再从后往前找第一个比 `nums[i]` 大的数 `nums[j]`，交换它们，最后把 `i` 后面的部分反转成升序。"],
  sol='''
class Solution:
    def nextPermutation(self, nums: List[int]) -> None:
        n = len(nums)
        i = n - 2
        while i >= 0 and nums[i] >= nums[i + 1]:
            i -= 1                      # 找到第一个 nums[i] < nums[i+1]
        if i >= 0:
            j = n - 1
            while nums[j] <= nums[i]:
                j -= 1                  # 从后往前第一个比 nums[i] 大的数
            nums[i], nums[j] = nums[j], nums[i]
        # 把 i 之后的部分（原本是非递增的）反转成升序
        lo, hi = i + 1, n - 1
        while lo < hi:
            nums[lo], nums[hi] = nums[hi], nums[lo]
            lo += 1
            hi -= 1
''',
  exp="""
想让排列「变大一点点」，就要尽量改动靠后的位置。

1. 从右往左找第一个 `nums[i] < nums[i+1]` 的位置 `i`。`i` 右边是非递增的，已经无法再变大，所以必须增大 `nums[i]`。如果找不到 `i`，说明整个数组是最大排列，直接整体反转。
2. 在 `i` 右边找一个**比 `nums[i]` 大的最小的数**。因为右边非递增，从右往左第一个大于 `nums[i]` 的就是它。交换两者。
3. 交换后 `i` 右边仍然是非递增的，把它反转成升序，得到最小的后缀。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([1, 2, 3],), ([3, 2, 1],), ([1, 1, 5],), ([1, 3, 2],), ([2, 3, 1],)],
  known=[[1, 3, 2], [1, 2, 3], [1, 5, 1], [2, 1, 3], [3, 1, 2]],
  gen=lambda r, i: (arr(r, r.randint(1, 7) if i < 10 else r.randint(50, 100), 0, 3 if i % 2 else 9),),
  brute=b31, bmax=30)


def g287(r, i):
    n = size(r, i, 6, 40, 3000)
    nums = list(range(1, n + 1))
    dup = r.randint(1, n)
    extra = r.randint(1, max(1, n // 3)) if r.random() < 0.4 else 1
    nums.append(dup)
    others = [k for k in range(len(nums)) if nums[k] != dup]
    for k in r.sample(others, min(extra - 1, len(others))):
        nums[k] = dup
    r.shuffle(nums)
    return (nums,)


P(287, "寻找重复数", "技巧", "中等",
  sig="findDuplicate(nums: List[int]) -> int",
  readonly="nums",
  desc="""
给定一个包含 `n + 1` 个整数的数组 `nums`，其数字都在 `[1, n]` 范围内（包括 `1` 和 `n`），可知至少存在一个重复的整数。

假设 `nums` 只有**一个重复的整数**（它可能重复出现多次），返回这个重复的数。

你设计的解决方案必须**不修改**数组 `nums`，且只用常量级 O(1) 的额外空间（判题程序会检查数组是否被修改）。
""",
  cons=["1 ≤ n ≤ 10⁵", "nums.length == n + 1", "1 ≤ nums[i] ≤ n", "nums 中只有一个整数出现两次或多次，其余整数均只出现一次"],
  hints=["把下标 i 看成链表节点，`nums[i]` 看成它的 next 指针：`i → nums[i]`。因为有重复值，必然有两个节点指向同一个节点，形成环。",
         "环的入口就是重复的数。用「环形链表 II」的快慢指针方法找入口。"],
  sol='''
class Solution:
    def findDuplicate(self, nums: List[int]) -> int:
        # 把 i -> nums[i] 看作链表，从 0 出发；重复的数就是环的入口
        slow = fast = 0
        while True:
            slow = nums[slow]
            fast = nums[nums[fast]]
            if slow == fast:
                break
        p = 0
        while p != slow:
            p = nums[p]
            slow = nums[slow]
        return p
''',
  exp="""
**快慢指针（Floyd 判圈）**：把数组看成一个函数 `f(i) = nums[i]`，从下标 0 出发不断跳：`0 → nums[0] → nums[nums[0]] → …`。

- 所有值都在 `[1, n]` 内，所以永远不会跳回 0，也不会越界；
- 重复的数 `d` 被至少两个下标指向，所以 `d` 是环的入口。

接下来就和「环形链表 II」完全一样：快慢指针相遇后，一个指针回到起点，两个指针同速前进，再次相遇的位置就是入口。

**二分答案**也可以：对值域 `[1, n]` 二分，统计 `<= mid` 的数的个数，如果超过 `mid`，重复数就在左半边。时间 O(n log n)。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([1, 3, 4, 2, 2],), ([3, 1, 3, 4, 2],), ([3, 3, 3, 3, 3],)],
  known=[2, 3, 3],
  gen=g287, brute=lambda nums: Counter(nums).most_common(1)[0][0])
