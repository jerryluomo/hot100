# 哈希 · 双指针 · 滑动窗口 · 子串 · 普通数组 · 矩阵
import itertools
from collections import Counter

from registry import P, arr, rstr, size

# ================================================================ 哈希


def _count_pairs(nums, t):
    c, tot = Counter(nums), 0
    for x in c:
        y = t - x
        if y in c:
            if x < y:
                tot += c[x] * c[y]
            elif x == y:
                tot += c[x] * (c[x] - 1) // 2
    return tot


def g1(r, i):
    while True:
        n = max(2, size(r, i, 6, 40, 2000))
        span = 30 if i < 5 else 10**6
        nums = arr(r, n, -span, span)
        a, b = r.sample(range(n), 2)
        t = nums[a] + nums[b]
        if _count_pairs(nums, t) == 1:
            return nums, t


P(1, "两数之和", "哈希", "简单",
  sig="twoSum(nums: List[int], target: int) -> List[int]",
  compare="sorted",
  desc="""
给你一个整数数组 `nums` 和一个整数 `target`，请在数组中找出**和为 `target` 的两个数**，返回它们的下标。

每组输入恰好只有一个答案，同一个位置的元素不能用两次。返回的两个下标顺序不限。
""",
  cons=["2 ≤ nums.length ≤ 10⁴", "-10⁹ ≤ nums[i], target ≤ 10⁹", "只存在一个有效答案"],
  hints=["暴力枚举所有两两组合是 O(n²)。遍历到 `x` 时，能不能马上知道 `target - x` 之前有没有出现过？",
         "用哈希表记录「值 → 下标」，边遍历边查。"],
  sol='''
class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        seen = {}  # 值 -> 下标
        for i, x in enumerate(nums):
            if target - x in seen:
                return [seen[target - x], i]
            seen[x] = i
        return []
''',
  exp="""
遍历数组，对每个数 `x` 先查哈希表里有没有 `target - x`：有就找到了答案；没有就把 `x` 和它的下标存进去。

**先查再存**，保证不会把同一个元素用两次（比如 `[3,3]`、`target = 6` 也能正确处理）。

- 时间复杂度 O(n)，空间复杂度 O(n)。
""",
  tests=[([2, 7, 11, 15], 9), ([3, 2, 4], 6), ([3, 3], 6), ([-1, -2, -3, -4, -5], -8), ([0, 4, 3, 0], 0)],
  known=[[0, 1], [1, 2], [0, 1], [2, 4], [0, 3]],
  gen=g1)


def g49(r, i):
    n = size(r, i, 6, 30, 400)
    bases = [rstr(r, r.randint(0, 5), "abcde") for _ in range(max(1, n // 3))]
    strs = []
    for _ in range(n):
        b = list(r.choice(bases))
        r.shuffle(b)
        strs.append("".join(b))
    return (strs,)


def b49(strs):
    groups = {}
    for s in strs:
        groups.setdefault(tuple(sorted(Counter(s).items())), []).append(s)
    return list(groups.values())


P(49, "字母异位词分组", "哈希", "中等",
  sig="groupAnagrams(strs: List[str]) -> List[List[str]]",
  compare="unordered_deep",
  desc="""
给你一个字符串数组 `strs`，请把其中的**字母异位词**分到同一组。

字母异位词是指两个字符串包含的字母种类和数量完全相同，只是排列顺序不同，例如 `"eat"` 和 `"tea"`。

各组的先后顺序、组内字符串的顺序都不限。
""",
  cons=["1 ≤ strs.length ≤ 10⁴", "0 ≤ strs[i].length ≤ 100", "strs[i] 只包含小写字母"],
  hints=["两个字符串互为异位词 ⇔ 把它们的字母排序后完全相同。",
         "用「排序后的字符串」作为哈希表的键，把原字符串放进对应的列表里。也可以用 26 个字母的计数元组作为键。"],
  sol='''
class Solution:
    def groupAnagrams(self, strs: List[str]) -> List[List[str]]:
        groups = defaultdict(list)
        for s in strs:
            groups["".join(sorted(s))].append(s)
        return list(groups.values())
''',
  exp="""
异位词排序之后一定相同，所以把排序后的字符串当作哈希表的键，同一个键下的字符串就是一组。

- 时间复杂度 O(n·k log k)，k 是字符串最大长度；改用 26 位计数元组做键可以做到 O(n·k)。
- 空间复杂度 O(n·k)。
""",
  tests=[(["eat", "tea", "tan", "ate", "nat", "bat"],), ([""],), (["a"],), (["abc", "bca", "cab", "xyz", "zyx", "q"],)],
  known=[[["bat"], ["nat", "tan"], ["ate", "eat", "tea"]], [[""]], [["a"]], [["abc", "bca", "cab"], ["xyz", "zyx"], ["q"]]],
  gen=g49, brute=b49)


def b128(nums):
    s = sorted(set(nums))
    best = cur = 0
    for i, x in enumerate(s):
        cur = cur + 1 if i and s[i - 1] == x - 1 else 1
        best = max(best, cur)
    return best


P(128, "最长连续序列", "哈希", "中等",
  sig="longestConsecutive(nums: List[int]) -> int",
  desc="""
给定一个未排序的整数数组 `nums`，找出**数值连续**的最长序列的长度（这些数在原数组里不要求相邻）。

请设计并实现时间复杂度为 O(n) 的算法。
""",
  cons=["0 ≤ nums.length ≤ 10⁵", "-10⁹ ≤ nums[i] ≤ 10⁹"],
  hints=["先把所有数放进集合，就能 O(1) 判断某个数是否存在。",
         "只从每段连续序列的**起点**（`x - 1` 不在集合里的 `x`）开始往后数，这样每个数最多被访问两次。"],
  sol='''
class Solution:
    def longestConsecutive(self, nums: List[int]) -> int:
        s = set(nums)
        best = 0
        for x in s:
            if x - 1 not in s:          # x 是一段连续序列的起点
                y = x
                while y + 1 in s:
                    y += 1
                best = max(best, y - x + 1)
        return best
''',
  exp="""
排序可以做到 O(n log n)，要 O(n) 就得用哈希集合。

关键是**只从起点开始数**：如果 `x - 1` 也在集合里，说明 `x` 不是起点，跳过。这样内层 `while` 在整个过程中总共只会走 n 步。

- 时间复杂度 O(n)，空间复杂度 O(n)。
""",
  tests=[([100, 4, 200, 1, 3, 2],), ([0, 3, 7, 2, 5, 8, 4, 6, 0, 1],), ([1, 0, 1, 2],), ([],), ([5],)],
  known=[4, 9, 3, 0, 1],
  gen=lambda r, i: (arr(r, size(r, i, 8, 40, 3000), -size(r, i, 8, 40, 3000), size(r, i, 8, 40, 3000)),),
  brute=b128)

# ================================================================ 双指针

P(283, "移动零", "双指针", "简单",
  sig="moveZeroes(nums: List[int]) -> None",
  inplace="nums",
  desc="""
给定一个数组 `nums`，把所有 `0` 移动到数组的末尾，同时保持非零元素原来的相对顺序。

必须**原地**修改数组，不能复制出一个新数组，函数也不需要返回值。
""",
  cons=["1 ≤ nums.length ≤ 10⁴", "-2³¹ ≤ nums[i] ≤ 2³¹ - 1"],
  hints=["用一个指针 `j` 表示「下一个非零元素应该放的位置」。",
         "遍历时遇到非零元素就和 `nums[j]` 交换，然后 `j += 1`。"],
  sol='''
class Solution:
    def moveZeroes(self, nums: List[int]) -> None:
        j = 0  # 下一个非零元素该放的位置
        for i in range(len(nums)):
            if nums[i] != 0:
                nums[i], nums[j] = nums[j], nums[i]
                j += 1
''',
  exp="""
快慢双指针：`i` 扫描整个数组，`j` 指向已经整理好的非零区的末尾。遇到非零元素就交换到 `j` 的位置。

因为非零元素是按出现顺序依次放到 `j` 的，所以相对顺序不变；交换过去的 0 会被不断推到后面。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([0, 1, 0, 3, 12],), ([0],), ([1, 2, 3],), ([0, 0, 1],)],
  known=[[1, 3, 12, 0, 0], [0], [1, 2, 3], [1, 0, 0]],
  gen=lambda r, i: ([0 if r.random() < 0.4 else r.randint(-9, 9) for _ in range(size(r, i, 8, 40, 2000))],),
  brute=lambda nums: [x for x in nums if x] + [0] * nums.count(0))


def b11(h):
    return max((j - i) * min(h[i], h[j]) for i in range(len(h)) for j in range(i + 1, len(h)))


P(11, "盛最多水的容器", "双指针", "中等",
  sig="maxArea(height: List[int]) -> int",
  desc="""
给定长度为 `n` 的整数数组 `height`。第 `i` 条竖线的两个端点是 `(i, 0)` 和 `(i, height[i])`。

从中选两条线，它们和 x 轴一起构成一个容器。求容器最多能装多少水（容器不能倾斜）。

水量 = 两线间距 × 较短那条线的高度。
""",
  cons=["2 ≤ n ≤ 10⁵", "0 ≤ height[i] ≤ 10⁴"],
  hints=["从最宽的情况（左右两端）开始考虑。",
         "每次移动**较短**的那条边：移动较长的边，宽度变小、高度上限却不会变大，不可能更优。"],
  sol='''
class Solution:
    def maxArea(self, height: List[int]) -> int:
        i, j = 0, len(height) - 1
        best = 0
        while i < j:
            best = max(best, (j - i) * min(height[i], height[j]))
            if height[i] < height[j]:
                i += 1
            else:
                j -= 1
        return best
''',
  exp="""
左右双指针从两端向中间收缩，每一步计算当前面积，然后**移动较短的一边**。

为什么可以丢掉较短的那条线？假设 `height[i] < height[j]`，以 `i` 为一端的所有容器里，`j` 已经是最远的一个了；再往里换另一端，宽度变小、高度仍不超过 `height[i]`，面积不可能更大。所以 `i` 可以直接淘汰。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([1, 8, 6, 2, 5, 4, 8, 3, 7],), ([1, 1],), ([4, 3, 2, 1, 4],), ([1, 2, 1],)],
  known=[49, 1, 16, 2],
  gen=lambda r, i: (arr(r, max(2, size(r, i, 8, 50, 1500)), 0, 100 if i < 10 else 10000),),
  brute=b11, bmax=20000)


def b15(nums):
    return [list(t) for t in {tuple(sorted(c)) for c in itertools.combinations(nums, 3) if sum(c) == 0}]


P(15, "三数之和", "双指针", "中等",
  sig="threeSum(nums: List[int]) -> List[List[int]]",
  compare="unordered_deep",
  desc="""
给你一个整数数组 `nums`，找出所有和为 `0` 的三元组 `[nums[i], nums[j], nums[k]]`，其中 `i`、`j`、`k` 互不相同。

答案中**不能包含重复的三元组**。三元组之间、三元组内部的顺序都不限。
""",
  cons=["3 ≤ nums.length ≤ 3000", "-10⁵ ≤ nums[i] ≤ 10⁵"],
  hints=["先排序。固定第一个数 `nums[i]`，问题就变成在它右边找两个数和为 `-nums[i]`。",
         "有序数组里找两数之和可以用左右双指针。去重：相同的数作为第一个数只处理一次，找到答案后左右指针也要跳过相同的值。"],
  sol='''
class Solution:
    def threeSum(self, nums: List[int]) -> List[List[int]]:
        nums.sort()
        n = len(nums)
        res = []
        for i in range(n - 2):
            if nums[i] > 0:
                break
            if i > 0 and nums[i] == nums[i - 1]:
                continue                      # 第一个数去重
            lo, hi = i + 1, n - 1
            while lo < hi:
                s = nums[i] + nums[lo] + nums[hi]
                if s < 0:
                    lo += 1
                elif s > 0:
                    hi -= 1
                else:
                    res.append([nums[i], nums[lo], nums[hi]])
                    while lo < hi and nums[lo] == nums[lo + 1]:
                        lo += 1
                    while lo < hi and nums[hi] == nums[hi - 1]:
                        hi -= 1
                    lo += 1
                    hi -= 1
        return res
''',
  exp="""
**排序 + 双指针**：

1. 排序后枚举第一个数 `nums[i]`；如果它和前一个数相同就跳过（避免重复三元组）。
2. 在 `i` 右边用 `lo`、`hi` 两个指针找和为 `-nums[i]` 的两个数：和小了 `lo` 右移，和大了 `hi` 左移。
3. 找到一组后，把 `lo`、`hi` 都跳过相同的值再继续。

小优化：`nums[i] > 0` 时后面不可能凑出 0，可以直接结束。

- 时间复杂度 O(n²)，空间复杂度 O(log n)（排序）。
""",
  tests=[([-1, 0, 1, 2, -1, -4],), ([0, 1, 1],), ([0, 0, 0],), ([0, 0, 0, 0],), ([-2, 0, 1, 1, 2],)],
  known=[[[-1, -1, 2], [-1, 0, 1]], [], [[0, 0, 0]], [[0, 0, 0]], [[-2, 0, 2], [-2, 1, 1]]],
  gen=lambda r, i: (arr(r, max(3, size(r, i, 8, 40, 160)), -10 if i < 10 else -60, 10 if i < 10 else 60),),
  brute=b15, bmax=100000)


def b42(h):
    return sum(max(0, min(max(h[:i + 1]), max(h[i:])) - h[i]) for i in range(len(h)))


P(42, "接雨水", "双指针", "困难",
  sig="trap(height: List[int]) -> int",
  desc="""
给定 `n` 个非负整数，表示一排宽度为 1 的柱子的高度。下雨之后，这些柱子之间能接住多少雨水？
""",
  cons=["1 ≤ n ≤ 2 × 10⁴", "0 ≤ height[i] ≤ 10⁵"],
  hints=["位置 `i` 上方能存的水 = min(左边最高, 右边最高) - height[i]（不小于 0）。",
         "预处理左右最高值数组是 O(n) 空间；用左右双指针，哪边的最高值更小就先结算哪边，可以做到 O(1) 空间。"],
  sol='''
class Solution:
    def trap(self, height: List[int]) -> int:
        i, j = 0, len(height) - 1
        left_max = right_max = 0
        water = 0
        while i < j:
            left_max = max(left_max, height[i])
            right_max = max(right_max, height[j])
            if left_max < right_max:
                water += left_max - height[i]   # 左边的瓶颈更低，i 处的水位确定了
                i += 1
            else:
                water += right_max - height[j]
                j -= 1
        return water
''',
  exp="""
每个位置能存的水由「左边最高」和「右边最高」中**较小**的那个决定。

双指针做法：维护 `left_max`（`i` 左侧含自身的最高）和 `right_max`。如果 `left_max < right_max`，那么 `i` 右边一定存在不低于 `right_max` 的柱子，`i` 处的水位就是 `left_max`，可以直接结算并右移 `i`；反之结算 `j`。

其他做法：预处理前后缀最大值数组（O(n) 空间），或单调栈按层计算。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1],), ([4, 2, 0, 3, 2, 5],), ([1],), ([5, 4, 1, 2],)],
  known=[6, 9, 0, 1],
  gen=lambda r, i: (arr(r, size(r, i, 8, 50, 1500), 0, 10 if i < 10 else 1000),),
  brute=b42, bmax=20000)

# ================================================================ 滑动窗口


def b3(s):
    best = 0
    for i in range(len(s)):
        seen = set()
        for j in range(i, len(s)):
            if s[j] in seen:
                break
            seen.add(s[j])
        best = max(best, len(seen))
    return best


P(3, "无重复字符的最长子串", "滑动窗口", "中等",
  sig="lengthOfLongestSubstring(s: str) -> int",
  desc="""
给定一个字符串 `s`，找出其中**不含重复字符**的最长子串的长度。

注意是子串（必须连续），不是子序列。
""",
  cons=["0 ≤ s.length ≤ 5 × 10⁴", "s 由英文字母、数字、符号和空格组成"],
  hints=["维护一个窗口 `[left, i]`，保证窗口里没有重复字符。",
         "记录每个字符最后一次出现的下标；遇到重复字符时，把 `left` 直接跳到它上次出现位置的下一位。"],
  sol='''
class Solution:
    def lengthOfLongestSubstring(self, s: str) -> int:
        last = {}       # 字符 -> 最后出现的下标
        left = 0
        best = 0
        for i, ch in enumerate(s):
            if ch in last and last[ch] >= left:
                left = last[ch] + 1
            last[ch] = i
            best = max(best, i - left + 1)
        return best
''',
  exp="""
**滑动窗口**：右端 `i` 每次前进一格；如果新字符在窗口里已经出现过（它上次的位置 ≥ `left`），就把左端移到那个位置的下一格。

注意判断 `last[ch] >= left`：字符上次出现在窗口左边时，不需要移动 `left`（例如 `"abba"`）。

- 时间复杂度 O(n)，空间复杂度 O(字符集大小)。
""",
  tests=[("abcabcbb",), ("bbbbb",), ("pwwkew",), ("",), (" ",), ("dvdf",), ("abba",)],
  known=[3, 1, 3, 0, 1, 3, 2],
  gen=lambda r, i: (rstr(r, size(r, i, 8, 40, 800), r.choice(["ab", "abc", "abcdefg", "abcxyz0123 !"])),),
  brute=b3, bmax=10000)


def g438(r, i):
    alpha = "abc" if i % 2 else "ab"
    return rstr(r, size(r, i, 8, 40, 2000), alpha), rstr(r, r.randint(1, 4 if i < 10 else 6), alpha)


def b438(s, p):
    m, cp = len(p), Counter(p)
    return [i for i in range(len(s) - m + 1) if Counter(s[i:i + m]) == cp]


P(438, "找到字符串中所有字母异位词", "滑动窗口", "中等",
  sig="findAnagrams(s: str, p: str) -> List[int]",
  compare="sorted",
  desc="""
给定两个字符串 `s` 和 `p`，找出 `s` 中所有是 `p` 的**异位词**的子串，返回这些子串的起始下标。返回顺序不限。

异位词：字母种类和数量都相同、只是顺序可能不同的字符串。
""",
  cons=["1 ≤ s.length, p.length ≤ 3 × 10⁴", "s 和 p 仅包含小写字母"],
  hints=["异位词的长度一定等于 `len(p)`，所以用一个**固定长度**的窗口在 `s` 上滑动。",
         "维护窗口内 26 个字母的计数，每次滑动只更新进来和出去的两个字母，再和 `p` 的计数比较。"],
  sol='''
class Solution:
    def findAnagrams(self, s: str, p: str) -> List[int]:
        m = len(p)
        if m > len(s):
            return []
        need = [0] * 26
        win = [0] * 26
        for ch in p:
            need[ord(ch) - 97] += 1
        res = []
        for i, ch in enumerate(s):
            win[ord(ch) - 97] += 1
            if i >= m:
                win[ord(s[i - m]) - 97] -= 1   # 移出窗口左端
            if i >= m - 1 and win == need:
                res.append(i - m + 1)
        return res
''',
  exp="""
固定长度为 `len(p)` 的滑动窗口。窗口右移一格时，新字符计数 +1，离开窗口的字符计数 -1，然后比较两个长度为 26 的计数数组。

- 时间复杂度 O(26·n)，空间复杂度 O(26)。
- 进一步优化：维护「有多少个字母的计数不相等」，可以把每步比较降到 O(1)。
""",
  tests=[("cbaebabacd", "abc"), ("abab", "ab"), ("a", "ab"), ("baa", "aa")],
  known=[[0, 6], [0, 1, 2], [], [1]],
  gen=g438, brute=b438, bmax=100000)

# ================================================================ 子串


def b560(nums, k):
    return sum(1 for i in range(len(nums)) for j in range(i + 1, len(nums) + 1) if sum(nums[i:j]) == k)


P(560, "和为 K 的子数组", "子串", "中等",
  sig="subarraySum(nums: List[int], k: int) -> int",
  desc="""
给你一个整数数组 `nums` 和一个整数 `k`，统计并返回数组中**和为 `k` 的连续子数组**的个数。
""",
  cons=["1 ≤ nums.length ≤ 2 × 10⁴", "-1000 ≤ nums[i] ≤ 1000", "-10⁷ ≤ k ≤ 10⁷"],
  hints=["子数组 `nums[j+1..i]` 的和 = `pre[i] - pre[j]`，其中 `pre` 是前缀和。",
         "遍历时用哈希表记录每个前缀和出现的次数，查找 `pre[i] - k` 出现过几次。注意数组里有负数，不能用滑动窗口。"],
  sol='''
class Solution:
    def subarraySum(self, nums: List[int], k: int) -> int:
        count = defaultdict(int)
        count[0] = 1        # 空前缀
        pre = 0
        ans = 0
        for x in nums:
            pre += x
            ans += count[pre - k]
            count[pre] += 1
        return ans
''',
  exp="""
**前缀和 + 哈希表**：以 `i` 结尾、和为 `k` 的子数组个数，等于之前有多少个前缀和恰好等于 `pre - k`。

初始化 `count[0] = 1`，代表「一个元素都不选」的空前缀，这样从下标 0 开始的子数组也能被统计到。

因为有负数，窗口和不具备单调性，滑动窗口不适用。

- 时间复杂度 O(n)，空间复杂度 O(n)。
""",
  tests=[([1, 1, 1], 2), ([1, 2, 3], 3), ([1, -1, 0], 0), ([3], 3)],
  known=[2, 2, 3, 1],
  gen=lambda r, i: (arr(r, size(r, i, 8, 40, 300), -3, 3), r.randint(-4, 4)),
  brute=b560, bmax=100000)


def b239(nums, k):
    return [max(nums[i:i + k]) for i in range(len(nums) - k + 1)]


def g239(r, i):
    n = size(r, i, 8, 40, 3000)
    return arr(r, n, -10 if i < 10 else -10**4, 10 if i < 10 else 10**4), r.randint(1, n if i < 10 else min(n, 200))


P(239, "滑动窗口最大值", "子串", "困难",
  sig="maxSlidingWindow(nums: List[int], k: int) -> List[int]",
  desc="""
给你一个整数数组 `nums`，有一个大小为 `k` 的窗口从数组最左侧移动到最右侧，每次向右移动一位，你只能看到窗口里的 `k` 个数。

返回每个窗口中的最大值组成的数组。
""",
  cons=["1 ≤ nums.length ≤ 10⁵", "1 ≤ k ≤ nums.length"],
  hints=["如果一个数的右边出现了比它更大的数，那它以后再也不可能成为窗口最大值。",
         "用一个双端队列存下标，保持对应的值**单调递减**：新元素进来前，把队尾比它小的都弹掉；队头超出窗口就弹出。队头就是当前最大值。"],
  sol='''
class Solution:
    def maxSlidingWindow(self, nums: List[int], k: int) -> List[int]:
        q = deque()     # 存下标，对应的值单调递减
        res = []
        for i, x in enumerate(nums):
            while q and nums[q[-1]] <= x:
                q.pop()
            q.append(i)
            if q[0] <= i - k:       # 队头已经滑出窗口
                q.popleft()
            if i >= k - 1:
                res.append(nums[q[0]])
        return res
''',
  exp="""
**单调队列**：队列里存下标，从队头到队尾对应的值递减。

- 新元素 `x` 入队前，把队尾所有 `≤ x` 的元素弹出——它们比 `x` 早离开窗口又不比 `x` 大，永远不会再当最大值。
- 队头下标如果已经不在窗口里，就从队头弹出。
- 队头始终是当前窗口的最大值。

每个下标最多入队、出队各一次。

- 时间复杂度 O(n)，空间复杂度 O(k)。
""",
  tests=[([1, 3, -1, -3, 5, 3, 6, 7], 3), ([1], 1), ([9, 8, 7, 6], 2), ([1, 3, 1, 2, 0, 5], 3)],
  known=[[3, 3, 5, 5, 6, 7], [1], [9, 8, 7], [3, 3, 2, 5]],
  gen=g239, brute=b239, bmax=100000)


def g76(r, i):
    alpha = "abcd" if i % 3 else "aAbB"
    return rstr(r, size(r, i, 8, 40, 300), alpha), rstr(r, r.randint(1, 5), alpha[:3])


def b76(s, t):
    need = Counter(t)
    best = ""
    for i in range(len(s)):
        have = Counter()
        for j in range(i, len(s)):
            have[s[j]] += 1
            if not (need - have):
                if not best or j - i + 1 < len(best):
                    best = s[i:j + 1]
                break
    return best


P(76, "最小覆盖子串", "子串", "困难",
  sig="minWindow(s: str, t: str) -> str",
  compare="min_window",
  desc="""
给你两个字符串 `s` 和 `t`，返回 `s` 中**涵盖 `t` 所有字符**的最短子串。`t` 中重复的字符，子串里也要有不少于那么多个。

如果不存在这样的子串，返回空字符串 `""`。如果有多个长度相同的最短子串，返回任意一个都算对。
""",
  cons=["1 ≤ s.length, t.length ≤ 10⁵", "s 和 t 由英文字母组成"],
  hints=["滑动窗口：右端不断扩张，直到窗口覆盖了 `t`；然后尽量收缩左端，同时记录最短答案。",
         "用一个变量 `missing` 记录还缺多少个字符，可以 O(1) 判断窗口是否已经覆盖 `t`。"],
  sol='''
class Solution:
    def minWindow(self, s: str, t: str) -> str:
        need = Counter(t)
        missing = len(t)        # 还差多少个字符没覆盖
        left = 0
        best = (0, 0)           # 最短窗口 [start, end)
        for right, ch in enumerate(s, 1):
            if need[ch] > 0:
                missing -= 1
            need[ch] -= 1
            if missing == 0:
                # 收缩左端：去掉多余的字符
                while need[s[left]] < 0:
                    need[s[left]] += 1
                    left += 1
                if best == (0, 0) or right - left < best[1] - best[0]:
                    best = (left, right)
                # 左端字符移出窗口，窗口重新变成「缺一个」
                need[s[left]] += 1
                missing += 1
                left += 1
        return s[best[0]:best[1]]
''',
  exp="""
**滑动窗口 + 计数**：

- `need[c]` 表示窗口还需要多少个字符 `c`（可以为负，表示多余）；`missing` 是总共还缺的字符数。
- 右端扩张：如果 `need[ch] > 0`，说明这个字符是有用的，`missing -= 1`。
- 当 `missing == 0` 时窗口已覆盖 `t`：先把左端多余的字符（`need < 0`）全部移出，此时窗口最短，更新答案；再把左端一个必需字符移出，继续向右寻找下一个可行窗口。

- 时间复杂度 O(|s| + |t|)，空间复杂度 O(字符集大小)。
""",
  tests=[("ADOBECODEBANC", "ABC"), ("a", "a"), ("a", "aa"), ("ab", "b")],
  known=["BANC", "a", "", "b"],
  gen=g76, brute=b76, bmax=5000)

# ================================================================ 普通数组


def b53(nums):
    return max(sum(nums[i:j + 1]) for i in range(len(nums)) for j in range(i, len(nums)))


P(53, "最大子数组和", "普通数组", "中等",
  sig="maxSubArray(nums: List[int]) -> int",
  desc="""
给你一个整数数组 `nums`，找出一个**和最大的连续子数组**（至少包含一个元素），返回它的和。
""",
  cons=["1 ≤ nums.length ≤ 10⁵", "-10⁴ ≤ nums[i] ≤ 10⁴"],
  hints=["设 `cur` 为以当前元素结尾的最大子数组和。",
         "如果之前的 `cur` 是负数，接上它只会更小，不如从当前元素重新开始：`cur = max(cur, 0) + x`。"],
  sol='''
class Solution:
    def maxSubArray(self, nums: List[int]) -> int:
        best = cur = nums[0]
        for x in nums[1:]:
            cur = max(cur, 0) + x   # 以 x 结尾的最大子数组和
            best = max(best, cur)
        return best
''',
  exp="""
**动态规划（Kadane 算法）**：`cur` 表示以当前元素结尾的最大子数组和。

- 如果前面的 `cur < 0`，接上它反而更小，所以从当前元素重新开始；否则接上。
- 答案是所有 `cur` 中的最大值。

- 时间复杂度 O(n)，空间复杂度 O(1)。也可以用分治法做到 O(n log n)。
""",
  tests=[([-2, 1, -3, 4, -1, 2, 1, -5, 4],), ([1],), ([5, 4, -1, 7, 8],), ([-3, -2, -5],)],
  known=[6, 1, 23, -2],
  gen=lambda r, i: (arr(r, size(r, i, 8, 40, 2000), -10, 10),),
  brute=b53, bmax=2000)


def g56(r, i):
    n = size(r, i, 6, 30, 500)
    span = 20 if i < 10 else 3000
    res = []
    for _ in range(n):
        a = r.randint(0, span)
        res.append([a, a + r.randint(0, 5 if i < 10 else 30)])
    return (res,)


def b56(intervals):
    pts = set()
    for a, b in intervals:
        pts.update(range(2 * a, 2 * b + 1))
    res, run = [], None
    for x in sorted(pts):
        if run and x == run[1] + 1:
            run[1] = x
        else:
            if run:
                res.append([run[0] // 2, run[1] // 2])
            run = [x, x]
    res.append([run[0] // 2, run[1] // 2])
    return res


P(56, "合并区间", "普通数组", "中等",
  sig="merge(intervals: List[List[int]]) -> List[List[int]]",
  compare="sorted",
  desc="""
数组 `intervals` 表示若干个区间，其中 `intervals[i] = [start, end]`。请合并所有**重叠**的区间，返回一个互不重叠的区间数组，它恰好覆盖输入中的所有区间。

端点相接也算重叠，例如 `[1,4]` 和 `[4,5]` 合并为 `[1,5]`。返回的区间顺序不限。
""",
  cons=["1 ≤ intervals.length ≤ 10⁴", "0 ≤ start ≤ end ≤ 10⁴"],
  hints=["先按左端点排序，可以合并的区间一定是连续的一段。",
         "依次处理：如果当前区间的左端点 ≤ 结果中最后一个区间的右端点，就合并（更新右端点为两者最大值），否则作为新区间加入。"],
  sol='''
class Solution:
    def merge(self, intervals: List[List[int]]) -> List[List[int]]:
        intervals.sort(key=lambda x: x[0])
        res = []
        for a, b in intervals:
            if res and a <= res[-1][1]:
                res[-1][1] = max(res[-1][1], b)
            else:
                res.append([a, b])
        return res
''',
  exp="""
按左端点排序后，从左到右扫描：

- 当前区间和结果里最后一个区间重叠（`a <= res[-1][1]`），就把最后一个区间的右端点扩展到 `max(res[-1][1], b)`。注意要取最大值，因为当前区间可能完全被包含。
- 否则，当前区间单独成为一个新区间。

- 时间复杂度 O(n log n)，空间复杂度 O(log n)（排序）。
""",
  tests=[([[1, 3], [2, 6], [8, 10], [15, 18]],), ([[1, 4], [4, 5]],), ([[1, 4], [0, 4]],), ([[1, 4], [2, 3]],)],
  known=[[[1, 6], [8, 10], [15, 18]], [[1, 5]], [[0, 4]], [[1, 4]]],
  gen=g56, brute=b56, bmax=100000)


def g189(r, i):
    n = size(r, i, 8, 40, 2000)
    return arr(r, n, -100, 100), r.randint(0, 2 * n + 3)


def b189(nums, k):
    k %= len(nums)
    return nums[len(nums) - k:] + nums[:len(nums) - k]


P(189, "轮转数组", "普通数组", "中等",
  sig="rotate(nums: List[int], k: int) -> None",
  inplace="nums",
  desc="""
给定一个整数数组 `nums`，把数组中的元素**向右轮转** `k` 个位置，其中 `k` 是非负数（可能大于数组长度）。

请**原地**修改数组。进阶：能否只用 O(1) 的额外空间？
""",
  cons=["1 ≤ nums.length ≤ 10⁵", "0 ≤ k ≤ 10⁵"],
  hints=["先 `k %= n`。向右轮转 k 位，相当于把末尾 k 个元素搬到前面。",
         "三次翻转：先整体翻转，再分别翻转前 k 个和后 n-k 个。"],
  sol='''
class Solution:
    def rotate(self, nums: List[int], k: int) -> None:
        n = len(nums)
        k %= n

        def reverse(i, j):
            while i < j:
                nums[i], nums[j] = nums[j], nums[i]
                i += 1
                j -= 1

        reverse(0, n - 1)
        reverse(0, k - 1)
        reverse(k, n - 1)
''',
  exp="""
**三次翻转**：以 `[1,2,3,4,5,6,7]`、`k = 3` 为例：

1. 整体翻转：`[7,6,5,4,3,2,1]`
2. 翻转前 k 个：`[5,6,7,4,3,2,1]`
3. 翻转后 n-k 个：`[5,6,7,1,2,3,4]`

Python 也可以写 `nums[:] = nums[-k:] + nums[:-k]`（注意 `k = 0` 时要特殊处理），但这会用 O(n) 额外空间。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([1, 2, 3, 4, 5, 6, 7], 3), ([-1, -100, 3, 99], 2), ([1, 2], 5), ([1], 0)],
  known=[[5, 6, 7, 1, 2, 3, 4], [3, 99, -1, -100], [2, 1], [1]],
  gen=g189, brute=b189)


def g238(r, i):
    n = max(2, size(r, i, 8, 30, 1000))
    if i < 10:
        return (arr(r, n, -3, 3),)
    nums = [r.choice([1, -1]) for _ in range(n)]
    for _ in range(15):
        nums[r.randrange(n)] = r.choice([2, -2, 3])
    if i == 11:
        nums[r.randrange(n)] = 0
    return (nums,)


def b238(nums):
    res = []
    for i in range(len(nums)):
        p = 1
        for j, x in enumerate(nums):
            if j != i:
                p *= x
        res.append(p)
    return res


P(238, "除自身以外数组的乘积", "普通数组", "中等",
  sig="productExceptSelf(nums: List[int]) -> List[int]",
  desc="""
给你一个整数数组 `nums`，返回数组 `answer`，其中 `answer[i]` 等于 `nums` 中除 `nums[i]` 之外其余所有元素的乘积。

题目保证任意前缀、后缀元素的乘积都在 32 位整数范围内。请**不要使用除法**，并在 O(n) 时间内完成。
""",
  cons=["2 ≤ nums.length ≤ 10⁵", "-30 ≤ nums[i] ≤ 30"],
  hints=["`answer[i]` = `i` 左边所有数的乘积 × `i` 右边所有数的乘积。",
         "先从左到右填前缀积，再从右到左乘上后缀积，后缀积只需要一个变量，这样除了答案数组外只用 O(1) 空间。"],
  sol='''
class Solution:
    def productExceptSelf(self, nums: List[int]) -> List[int]:
        n = len(nums)
        ans = [1] * n
        for i in range(1, n):
            ans[i] = ans[i - 1] * nums[i - 1]   # 左边所有数的乘积
        right = 1
        for i in range(n - 1, -1, -1):
            ans[i] *= right                     # 再乘上右边所有数的乘积
            right *= nums[i]
        return ans
''',
  exp="""
**前缀积 × 后缀积**：

1. 第一遍从左到右，`ans[i]` 存 `nums[0..i-1]` 的乘积。
2. 第二遍从右到左，用变量 `right` 累计 `nums[i+1..n-1]` 的乘积，乘到 `ans[i]` 上。

不用除法的好处是能自然处理数组里有 0 的情况。

- 时间复杂度 O(n)，额外空间 O(1)（不算输出数组）。
""",
  tests=[([1, 2, 3, 4],), ([-1, 1, 0, -3, 3],), ([2, 3],), ([0, 0],)],
  known=[[24, 12, 8, 6], [0, 0, 9, 0, 0], [3, 2], [0, 0]],
  gen=g238, brute=b238, bmax=8000)


def g41(r, i):
    n = size(r, i, 8, 40, 3000)
    if i % 3 == 0:
        nums = list(range(1, n + 1))
        r.shuffle(nums)
        nums[r.randrange(n)] = r.choice([0, -1, n + 5, 1])
        return (nums,)
    return (arr(r, n, -3, n + 2),)


def b41(nums):
    s = set(nums)
    k = 1
    while k in s:
        k += 1
    return k


P(41, "缺失的第一个正数", "普通数组", "困难",
  sig="firstMissingPositive(nums: List[int]) -> int",
  desc="""
给你一个未排序的整数数组 `nums`，找出其中**没有出现的最小正整数**。

请实现时间复杂度为 O(n) 并且只使用常数级别额外空间的解法。
""",
  cons=["1 ≤ nums.length ≤ 10⁵", "-2³¹ ≤ nums[i] ≤ 2³¹ - 1"],
  hints=["长度为 n 的数组，答案一定在 `[1, n+1]` 范围内。",
         "把数组自己当哈希表：通过交换，把值 `x`（1 ≤ x ≤ n）放到下标 `x-1` 的位置。最后第一个 `nums[i] != i+1` 的位置就是答案。"],
  sol='''
class Solution:
    def firstMissingPositive(self, nums: List[int]) -> int:
        n = len(nums)
        for i in range(n):
            # 把 nums[i] 换到它「应该在」的位置，直到换不动为止
            while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:
                j = nums[i] - 1
                nums[i], nums[j] = nums[j], nums[i]
        for i in range(n):
            if nums[i] != i + 1:
                return i + 1
        return n + 1
''',
  exp="""
**原地哈希**：答案只可能是 `1 ~ n+1`。我们希望值 `x` 待在下标 `x-1` 上。

遍历每个位置，只要 `nums[i]` 在 `[1, n]` 范围内、且目标位置上还不是它，就交换过去。每次交换都会让一个数归位，所以总交换次数不超过 n。

整理完后，第一个 `nums[i] != i + 1` 的位置说明 `i + 1` 缺失；如果都对上了，答案是 `n + 1`。

注意交换时要先算出 `j = nums[i] - 1`，避免 Python 多重赋值时下标被提前改掉。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([1, 2, 0],), ([3, 4, -1, 1],), ([7, 8, 9, 11, 12],), ([1],)],
  known=[3, 2, 1, 2],
  gen=g41, brute=b41)

# ================================================================ 矩阵


def g73(r, i):
    m, n = (r.randint(1, 6), r.randint(1, 6)) if i < 10 else (r.randint(20, 40), r.randint(20, 40))
    p = 0.15 if i < 10 else 0.01
    return ([[0 if r.random() < p else r.randint(1, 9) for _ in range(n)] for _ in range(m)],)


def b73(matrix):
    rows = {i for i, row in enumerate(matrix) if 0 in row}
    cols = {j for row in matrix for j, x in enumerate(row) if x == 0}
    return [[0 if i in rows or j in cols else x for j, x in enumerate(row)] for i, row in enumerate(matrix)]


P(73, "矩阵置零", "矩阵", "中等",
  sig="setZeroes(matrix: List[List[int]]) -> None",
  inplace="matrix",
  desc="""
给定一个 `m × n` 的矩阵，如果某个元素为 `0`，就把它所在的**整行和整列**都设为 `0`。请**原地**修改矩阵。

进阶：O(m + n) 额外空间的做法很直接，你能想出只用常数空间的做法吗？
""",
  cons=["1 ≤ m, n ≤ 200", "-2³¹ ≤ matrix[i][j] ≤ 2³¹ - 1"],
  hints=["不能边扫描边置零，否则新产生的 0 会被误认为原来的 0。先记录哪些行、哪些列需要清零。",
         "常数空间：用第一行和第一列来当标记数组，再用两个变量单独记录第一行、第一列本身是否要清零。"],
  sol='''
class Solution:
    def setZeroes(self, matrix: List[List[int]]) -> None:
        m, n = len(matrix), len(matrix[0])
        first_row = any(matrix[0][j] == 0 for j in range(n))
        first_col = any(matrix[i][0] == 0 for i in range(m))
        # 用第一行、第一列记录其余部分的清零标记
        for i in range(1, m):
            for j in range(1, n):
                if matrix[i][j] == 0:
                    matrix[i][0] = 0
                    matrix[0][j] = 0
        for i in range(1, m):
            for j in range(1, n):
                if matrix[i][0] == 0 or matrix[0][j] == 0:
                    matrix[i][j] = 0
        if first_row:
            for j in range(n):
                matrix[0][j] = 0
        if first_col:
            for i in range(m):
                matrix[i][0] = 0
''',
  exp="""
最直接的做法：用两个集合记录需要清零的行号和列号，第二遍扫描时置零，额外空间 O(m + n)。

**常数空间做法**：借用第一行和第一列当标记。

1. 先用两个布尔变量记下第一行、第一列原本有没有 0。
2. 扫描其余元素，若 `matrix[i][j] == 0`，就把 `matrix[i][0]` 和 `matrix[0][j]` 设为 0。
3. 根据第一行、第一列的标记，把其余元素置零。
4. 最后根据两个布尔变量处理第一行和第一列。

- 时间复杂度 O(mn)，空间复杂度 O(1)。
""",
  tests=[([[1, 1, 1], [1, 0, 1], [1, 1, 1]],), ([[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]],), ([[1]],), ([[1, 0]],)],
  known=[[[1, 0, 1], [0, 0, 0], [1, 0, 1]], [[0, 0, 0, 0], [0, 4, 5, 0], [0, 3, 1, 0]], [[1]], [[0, 0]]],
  gen=g73, brute=b73)


def g_mat(r, i):
    m, n = (r.randint(1, 5), r.randint(1, 5)) if i < 10 else (r.randint(10, 20), r.randint(10, 20))
    return ([[r.randint(-50, 50) for _ in range(n)] for _ in range(m)],)


def b54(matrix):
    res = []
    matrix = [list(row) for row in matrix]
    while matrix:
        res += matrix.pop(0)
        matrix = [list(row) for row in zip(*matrix)][::-1]
    return res


P(54, "螺旋矩阵", "矩阵", "中等",
  sig="spiralOrder(matrix: List[List[int]]) -> List[int]",
  desc="""
给你一个 `m` 行 `n` 列的矩阵 `matrix`，请按照**顺时针螺旋**顺序（从左上角开始，先向右、再向下、再向左、再向上，一圈一圈往里走）返回矩阵中的所有元素。
""",
  cons=["1 ≤ m, n ≤ 10", "-100 ≤ matrix[i][j] ≤ 100"],
  hints=["维护上、下、左、右四条边界，每走完一条边就把对应的边界向内收缩。",
         "注意只剩一行或一列时，不要重复走回来：走下边和左边之前要检查边界是否还有效。"],
  sol='''
class Solution:
    def spiralOrder(self, matrix: List[List[int]]) -> List[int]:
        top, bottom = 0, len(matrix) - 1
        left, right = 0, len(matrix[0]) - 1
        res = []
        while top <= bottom and left <= right:
            for j in range(left, right + 1):        # 上边：向右
                res.append(matrix[top][j])
            for i in range(top + 1, bottom + 1):    # 右边：向下
                res.append(matrix[i][right])
            if top < bottom and left < right:
                for j in range(right - 1, left - 1, -1):   # 下边：向左
                    res.append(matrix[bottom][j])
                for i in range(bottom - 1, top, -1):       # 左边：向上
                    res.append(matrix[i][left])
            top, bottom, left, right = top + 1, bottom - 1, left + 1, right - 1
        return res
''',
  exp="""
**按层模拟**：用 `top / bottom / left / right` 表示当前这一圈的边界，每圈依次走上边、右边、下边、左边，然后四条边界都向内收缩一格。

当这一圈只剩一行（`top == bottom`）或一列（`left == right`）时，走完上边和右边就结束了，不能再走下边和左边，否则会重复。

另一个思路：每次取出第一行，再把剩下的矩阵逆时针旋转 90°，重复直到为空。

- 时间复杂度 O(mn)，空间复杂度 O(1)（不算输出）。
""",
  tests=[([[1, 2, 3], [4, 5, 6], [7, 8, 9]],), ([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]],), ([[1]],), ([[1], [2], [3]],)],
  known=[[1, 2, 3, 6, 9, 8, 7, 4, 5], [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7], [1], [1, 2, 3]],
  gen=g_mat, brute=b54)


def g48(r, i):
    n = r.randint(1, 6) if i < 10 else r.randint(15, 20)
    return ([[r.randint(-100, 100) for _ in range(n)] for _ in range(n)],)


P(48, "旋转图像", "矩阵", "中等",
  sig="rotate(matrix: List[List[int]]) -> None",
  inplace="matrix",
  desc="""
给定一个 `n × n` 的二维矩阵 `matrix` 表示一张图像，请把图像**顺时针旋转 90 度**。

必须**原地**旋转，也就是直接修改输入的矩阵，不要另外创建一个矩阵来做旋转。
""",
  cons=["1 ≤ n ≤ 20", "-1000 ≤ matrix[i][j] ≤ 1000"],
  hints=["顺时针旋转 90° = 先沿主对角线转置（`matrix[i][j]` 和 `matrix[j][i]` 交换），再把每一行左右翻转。",
         "也可以一圈一圈地，每次四个元素一组轮换位置。"],
  sol='''
class Solution:
    def rotate(self, matrix: List[List[int]]) -> None:
        n = len(matrix)
        for i in range(n):              # 沿主对角线转置
            for j in range(i + 1, n):
                matrix[i][j], matrix[j][i] = matrix[j][i], matrix[i][j]
        for row in matrix:              # 每行左右翻转
            row.reverse()
''',
  exp="""
观察坐标变化：顺时针旋转 90° 后，原来的 `matrix[i][j]` 会到 `matrix[j][n-1-i]`。

这个变换可以拆成两步：
1. **转置**：`(i, j) → (j, i)`
2. **左右翻转每一行**：`(j, i) → (j, n-1-i)`

两步都可以原地完成。

- 时间复杂度 O(n²)，空间复杂度 O(1)。
""",
  tests=[([[1, 2, 3], [4, 5, 6], [7, 8, 9]],), ([[5, 1, 9, 11], [2, 4, 8, 10], [13, 3, 6, 7], [15, 14, 12, 16]],), ([[1]],)],
  known=[[[7, 4, 1], [8, 5, 2], [9, 6, 3]], [[15, 13, 2, 5], [14, 3, 4, 1], [12, 6, 8, 9], [16, 7, 10, 11]], [[1]]],
  gen=g48, brute=lambda m: [list(row) for row in zip(*m[::-1])])


def g240(r, i):
    m, n = (r.randint(1, 5), r.randint(1, 5)) if i < 10 else (r.randint(30, 60), r.randint(30, 60))
    mat = [[0] * n for _ in range(m)]
    for a in range(m):
        for b in range(n):
            base = max(mat[a - 1][b] if a else -20, mat[a][b - 1] if b else -20)
            mat[a][b] = base + r.randint(1, 3)
    if r.random() < 0.5:
        t = mat[r.randrange(m)][r.randrange(n)]
    else:
        t = r.randint(-25, mat[-1][-1] + 5)
    return mat, t


P(240, "搜索二维矩阵 II", "矩阵", "中等",
  sig="searchMatrix(matrix: List[List[int]], target: int) -> bool",
  desc="""
在一个 `m × n` 的矩阵中查找目标值 `target`。这个矩阵满足：

- 每一行的元素从左到右升序排列；
- 每一列的元素从上到下升序排列。

找到返回 `true`，否则返回 `false`。
""",
  cons=["1 ≤ m, n ≤ 300", "-10⁹ ≤ matrix[i][j], target ≤ 10⁹"],
  hints=["从**右上角**出发：它是所在行的最大值、所在列的最小值。",
         "当前值比 target 大，这一列下面只会更大，左移；比 target 小，这一行左边只会更小，下移。"],
  sol='''
class Solution:
    def searchMatrix(self, matrix: List[List[int]], target: int) -> bool:
        i, j = 0, len(matrix[0]) - 1      # 从右上角出发
        while i < len(matrix) and j >= 0:
            x = matrix[i][j]
            if x == target:
                return True
            if x > target:
                j -= 1      # 这一列往下都更大，排除这一列
            else:
                i += 1      # 这一行往左都更小，排除这一行
        return False
''',
  exp="""
**从右上角开始的「Z 字形」查找**：右上角的元素是它这一行最大的、这一列最小的。

- 如果它比 `target` 大，整列都比 `target` 大，排除这一列（左移）；
- 如果它比 `target` 小，整行都比 `target` 小，排除这一行（下移）。

每一步排除一行或一列，最多走 m + n 步。

- 时间复杂度 O(m + n)，空间复杂度 O(1)。
""",
  tests=[([[1, 3, 6, 10], [2, 5, 9, 13], [4, 8, 12, 15], [7, 11, 14, 16]], 9),
         ([[1, 3, 6, 10], [2, 5, 9, 13], [4, 8, 12, 15], [7, 11, 14, 16]], 17), ([[-5]], -5), ([[1, 4], [2, 5]], 3)],
  known=[True, False, True, False],
  gen=g240, brute=lambda m, t: any(t in row for row in m))
