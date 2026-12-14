# 链表
from registry import P, arr, size

LIST_NODE_HDR = """# 链表节点已内置（不用再定义）：
# class ListNode:
#     def __init__(self, val=0, next=None):
#         self.val = val
#         self.next = next

"""


def g160(r, i):
    big = i >= 10
    a_pre = arr(r, r.randint(0, 40 if big else 5), 1, 9)
    b_pre = arr(r, r.randint(0, 40 if big else 5), 1, 9)
    shared = arr(r, r.randint(0, 40 if big else 5), 1, 9) if r.random() < 0.75 else []
    if not shared:
        a_pre = a_pre or [r.randint(1, 9)]
        b_pre = b_pre or [r.randint(1, 9)]
        return 0, a_pre, b_pre, len(a_pre), len(b_pre)
    return shared[0], a_pre + shared, b_pre + shared, len(a_pre), len(b_pre)


P(160, "相交链表", "链表", "简单",
  kind="intersect",
  sig="getIntersectionNode(headA: ListNode, headB: ListNode) -> Optional[ListNode]",
  inputs=["intersectVal", "listA", "listB", "skipA", "skipB"],
  starter=LIST_NODE_HDR + '''class Solution:
    def getIntersectionNode(self, headA: ListNode, headB: ListNode) -> Optional[ListNode]:
        pass
''',
  desc="""
给你两个单链表的头节点 `headA` 和 `headB`，找出并返回两个链表**相交的起始节点**；如果两个链表不相交，返回 `None`。

「相交」是指从某个节点开始，两个链表**共用同一批节点对象**（不只是值相等）。题目保证整个链式结构中没有环，函数返回后链表必须保持原有结构。

判题时的输入说明：`listA`、`listB` 是两个链表的节点值；`skipA`、`skipB` 表示分别跳过多少个节点后到达相交节点；`intersectVal` 是相交节点的值，为 `0` 表示不相交。这些参数只用来构造链表，你的函数只会收到 `headA` 和 `headB`。输出显示的是你返回节点的值。
""",
  cons=["listA 长度 m，listB 长度 n，1 ≤ m, n ≤ 3 × 10⁴", "1 ≤ Node.val ≤ 10⁵"],
  hints=["值相等不代表是同一个节点，要比较节点对象本身（`is`）。",
         "两个指针分别从 A、B 出发，走到末尾后跳到**另一条**链表的头继续走。它们走过的总长度都是 a + b + c，一定会在相交点（或同时到达 None）相遇。"],
  sol='''
class Solution:
    def getIntersectionNode(self, headA: ListNode, headB: ListNode) -> Optional[ListNode]:
        p, q = headA, headB
        while p is not q:
            p = p.next if p else headB
            q = q.next if q else headA
        return p
''',
  exp="""
设 A 独有部分长 `a`，B 独有部分长 `b`，公共部分长 `c`。

指针 `p` 走完 A 再走 B，`q` 走完 B 再走 A。走到相交点时，`p` 走了 `a + c + b`，`q` 走了 `b + c + a`，两者相等，所以一定同时到达相交点。如果不相交（`c = 0`），它们会同时走到 `None`，循环同样结束。

另一个做法：用集合存下 A 的所有节点，再遍历 B 找第一个在集合里的节点，空间 O(m)。

- 时间复杂度 O(m + n)，空间复杂度 O(1)。
""",
  tests=[(8, [4, 1, 8, 4, 5], [5, 6, 1, 8, 4, 5], 2, 3), (2, [1, 9, 1, 2, 4], [3, 2, 4], 3, 1), (0, [2, 6, 4], [1, 5], 3, 2),
         (3, [3], [3], 0, 0)],
  known=[8, 2, None, 3],
  gen=g160, brute=lambda ival, la, lb, sa, sb: ival if ival else None)


P(206, "反转链表", "链表", "简单",
  sig="reverseList(head: Optional[ListNode]) -> Optional[ListNode]",
  desc="""
给你单链表的头节点 `head`，请反转这个链表，并返回反转后链表的头节点。

进阶：链表可以迭代反转，也可以递归反转，你能用两种方法都写出来吗？
""",
  cons=["节点数目范围 [0, 5000]", "-5000 ≤ Node.val ≤ 5000"],
  hints=["用 `prev` 和 `cur` 两个指针，逐个把 `cur.next` 指向 `prev`。",
         "改指针之前先用一个变量保存 `cur.next`，否则就找不到后面的节点了。"],
  sol='''
class Solution:
    def reverseList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        prev, cur = None, head
        while cur:
            nxt = cur.next      # 先记住下一个节点
            cur.next = prev     # 反转指针
            prev, cur = cur, nxt
        return prev
''',
  exp="""
**迭代**：`prev` 指向已经反转好的部分的头，`cur` 是待处理的节点。每一步把 `cur.next` 改为 `prev`，然后两个指针一起前进。最后 `prev` 就是新的头节点。

**递归**写法：

```
def reverseList(self, head):
    if head is None or head.next is None:
        return head
    new_head = self.reverseList(head.next)
    head.next.next = head
    head.next = None
    return new_head
```

递归深度等于链表长度，链表很长时可能超过 Python 的递归层数限制。

- 迭代：时间 O(n)，空间 O(1)。
""",
  tests=[([1, 2, 3, 4, 5],), ([1, 2],), ([],)],
  known=[[5, 4, 3, 2, 1], [2, 1], []],
  gen=lambda r, i: (arr(r, size(r, i, 8, 40, 500), -50, 50),),
  brute=lambda vals: vals[::-1])


def g234(r, i):
    n = size(r, i, 6, 30, 1000)
    half = arr(r, n // 2, 0, 3)
    mid = arr(r, n % 2, 0, 3)
    vals = half + mid + half[::-1]
    if r.random() < 0.4 and vals:
        vals[r.randrange(len(vals))] = r.randint(0, 3)
    return (vals,)


P(234, "回文链表", "链表", "简单",
  sig="isPalindrome(head: Optional[ListNode]) -> bool",
  desc="""
给你一个单链表的头节点 `head`，判断该链表是否为**回文链表**（正着读和反着读完全一样）。是返回 `true`，否则返回 `false`。

进阶：你能否用 O(n) 时间复杂度和 O(1) 空间复杂度解决这道题？
""",
  cons=["节点数目范围 [1, 10⁵]", "0 ≤ Node.val ≤ 9"],
  hints=["最简单的做法：把值复制到数组里，再判断数组是否回文（O(n) 空间）。",
         "O(1) 空间：用快慢指针找到中点，反转后半段链表，然后和前半段逐个比较。"],
  sol='''
class Solution:
    def isPalindrome(self, head: Optional[ListNode]) -> bool:
        # 1. 快慢指针找中点：slow 停在后半段的起点
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        # 2. 反转后半段
        prev = None
        while slow:
            slow.next, prev, slow = prev, slow, slow.next
        # 3. 前后两半逐个比较
        p, q = head, prev
        while q:
            if p.val != q.val:
                return False
            p, q = p.next, q.next
        return True
''',
  exp="""
**O(1) 空间做法**分三步：

1. 快慢指针：`fast` 每次走两步、`slow` 每次走一步。`fast` 走到末尾时，`slow` 正好在后半段的起点（奇数长度时在正中间，中间那个节点不影响回文判断）。
2. 把从 `slow` 开始的后半段反转。
3. 用两个指针分别从头、从反转后的后半段开头往后比较。

（严格来说，函数返回前最好把后半段再反转回来，恢复原链表。）

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([1, 2, 2, 1],), ([1, 2],), ([1],), ([1, 2, 3, 2, 1],)],
  known=[True, False, True, True],
  gen=g234, brute=lambda vals: vals == vals[::-1])


def g_cycle(r, i):
    n = size(r, i, 6, 30, 1000) if i != 0 else 0
    vals = arr(r, n, -100, 100)
    pos = r.randrange(n) if n and r.random() < 0.6 else -1
    return vals, pos


CYCLE_NOTE = """判题时的输入说明：`head` 是链表各节点的值；`pos` 表示链表尾节点的 `next` 连接到第几个节点（下标从 0 开始），`pos = -1` 表示没有环。`pos` 只用来构造链表，不会传给你的函数。"""

P(141, "环形链表", "链表", "简单",
  kind="cycle_bool",
  sig="hasCycle(head: Optional[ListNode]) -> bool",
  inputs=["head", "pos"],
  starter=LIST_NODE_HDR + '''class Solution:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        pass
''',
  desc="""
给你一个链表的头节点 `head`，判断链表中是否有环。

如果链表中有某个节点，可以通过连续跟踪 `next` 指针再次到达它，那么链表中存在环。有环返回 `true`，否则返回 `false`。

""" + CYCLE_NOTE + """

进阶：你能用 O(1) 的内存解决这个问题吗？""",
  cons=["节点数目范围 [0, 10⁴]", "-10⁵ ≤ Node.val ≤ 10⁵", "pos 为 -1 或者链表中的一个有效下标"],
  hints=["用集合记录访问过的节点，再次遇到就说明有环（O(n) 空间）。",
         "快慢指针（Floyd 判圈）：快指针每次走两步、慢指针每次走一步，如果有环它们一定会相遇。"],
  sol='''
class Solution:
    def hasCycle(self, head: Optional[ListNode]) -> bool:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
            if slow is fast:
                return True
        return False
''',
  exp="""
**快慢指针**：如果没有环，快指针会先走到 `None`；如果有环，两个指针都会进入环里，快指针每一步都比慢指针多走一格，相当于在环上追赶，一定会追上。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([3, 2, 0, -4], 1), ([1, 2], 0), ([1], -1), ([], -1)],
  known=[True, True, False, False],
  gen=g_cycle, brute=lambda vals, pos: pos != -1)

P(142, "环形链表 II", "链表", "中等",
  kind="cycle_node",
  sig="detectCycle(head: Optional[ListNode]) -> Optional[ListNode]",
  inputs=["head", "pos"],
  starter=LIST_NODE_HDR + '''class Solution:
    def detectCycle(self, head: Optional[ListNode]) -> Optional[ListNode]:
        pass
''',
  desc="""
给定一个链表的头节点 `head`，返回链表**开始入环的第一个节点**；如果链表无环，返回 `None`。不允许修改链表。

""" + CYCLE_NOTE + """ 输出显示的是你返回的节点在链表中的**下标**，返回 `None` 时显示 `-1`。

进阶：你能用 O(1) 的额外空间解决吗？""",
  cons=["节点数目范围 [0, 10⁴]", "-10⁵ ≤ Node.val ≤ 10⁵", "pos 为 -1 或者链表中的一个有效下标"],
  hints=["先用快慢指针判断有没有环，并找到相遇点。",
         "相遇后，让一个指针回到 head，两个指针都改成每次走一步，再次相遇的位置就是入环点。"],
  sol='''
class Solution:
    def detectCycle(self, head: Optional[ListNode]) -> Optional[ListNode]:
        slow = fast = head
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
            if slow is fast:            # 相遇，说明有环
                p = head
                while p is not slow:    # 头和相遇点同时出发
                    p = p.next
                    slow = slow.next
                return p
        return None
''',
  exp="""
设 head 到入环点距离为 `a`，入环点到相遇点为 `b`，环长为 `L`。

相遇时慢指针走了 `a + b`，快指针走了 `a + b + kL`（多绕了 k 圈）。快指针速度是慢指针的两倍，所以 `2(a + b) = a + b + kL`，即 `a = kL - b = (k-1)L + (L - b)`。

`L - b` 恰好是从相遇点继续走到入环点的距离。所以让一个指针从 head 出发、另一个从相遇点出发，每次各走一步，走 `a` 步后它们会在入环点相遇。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([3, 2, 0, -4], 1), ([1, 2], 0), ([1], -1), ([1, 2, 3, 4, 5, 6], 3)],
  known=[1, 0, -1, 3],
  gen=g_cycle, brute=lambda vals, pos: pos)


def g21(r, i):
    a = sorted(arr(r, size(r, i, 5, 25, 300) - 1, -100, 100))
    b = sorted(arr(r, size(r, i, 5, 25, 300) - 1, -100, 100))
    return a, b


P(21, "合并两个有序链表", "链表", "简单",
  sig="mergeTwoLists(list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]",
  desc="""
将两个**升序**链表合并为一个新的**升序**链表并返回。新链表由拼接给定的两个链表的所有节点组成。
""",
  cons=["两个链表的节点数目范围是 [0, 50]", "-100 ≤ Node.val ≤ 100", "list1 和 list2 均按非递减顺序排列"],
  hints=["创建一个哑节点（dummy）作为新链表的头，可以省去很多边界判断。",
         "每次比较两个链表的头，把较小的接到新链表末尾；最后把还没走完的那条直接接上。"],
  sol='''
class Solution:
    def mergeTwoLists(self, list1: Optional[ListNode], list2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = tail = ListNode()
        while list1 and list2:
            if list1.val <= list2.val:
                tail.next, list1 = list1, list1.next
            else:
                tail.next, list2 = list2, list2.next
            tail = tail.next
        tail.next = list1 or list2      # 接上剩下的部分
        return dummy.next
''',
  exp="""
**哑节点 + 双指针**：`tail` 指向新链表的末尾，每次把两个链表头中较小的那个接上去。一条走完后，另一条剩下的部分本身有序，直接整段接上。

递归写法也很简洁：较小的头节点的 `next` 等于「它的后续」和「另一条链表」合并的结果。

- 时间复杂度 O(m + n)，空间复杂度 O(1)。
""",
  tests=[([1, 2, 4], [1, 3, 4]), ([], []), ([], [0])],
  known=[[1, 1, 2, 3, 4, 4], [], [0]],
  gen=g21, brute=lambda a, b: sorted(a + b))


def _digits(r, n):
    if n == 1:
        return [r.randint(0, 9)]
    return arr(r, n - 1, 0, 9) + [r.randint(1, 9)]


def b2(l1, l2):
    def num(ds):
        return int("".join(map(str, ds[::-1])))
    return [int(c) for c in str(num(l1) + num(l2))[::-1]]


P(2, "两数相加", "链表", "中等",
  sig="addTwoNumbers(l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]",
  desc="""
给你两个**非空**链表，表示两个非负整数。数字按**逆序**存储（个位在链表头），每个节点只存一位数字。

请把两个数相加，并以同样的形式返回表示和的链表。除了数字 0 之外，这两个数都不会以 0 开头。
""",
  cons=["每个链表的节点数在 [1, 100] 范围内", "0 ≤ Node.val ≤ 9"],
  hints=["因为是逆序存储，从链表头开始就是从个位开始，正好可以模拟竖式加法。",
         "用变量 `carry` 记录进位。两条链表都走完后，如果还有进位，别忘了再补一个节点。"],
  sol='''
class Solution:
    def addTwoNumbers(self, l1: Optional[ListNode], l2: Optional[ListNode]) -> Optional[ListNode]:
        dummy = tail = ListNode()
        carry = 0
        while l1 or l2 or carry:
            s = carry
            if l1:
                s += l1.val
                l1 = l1.next
            if l2:
                s += l2.val
                l2 = l2.next
            carry, digit = divmod(s, 10)
            tail.next = ListNode(digit)
            tail = tail.next
        return dummy.next
''',
  exp="""
**模拟竖式加法**：同时遍历两条链表，每一位的和 = 两个数字 + 进位。新节点存 `s % 10`，进位更新为 `s // 10`。

循环条件写成 `while l1 or l2 or carry`，可以统一处理「两条链表长度不同」和「最高位还有进位」两种情况。

- 时间复杂度 O(max(m, n))，空间复杂度 O(1)（不算输出）。
""",
  tests=[([2, 4, 3], [5, 6, 4]), ([0], [0]), ([9, 9, 9, 9, 9, 9, 9], [9, 9, 9, 9])],
  known=[[7, 0, 8], [0], [8, 9, 9, 9, 0, 0, 0, 1]],
  gen=lambda r, i: (_digits(r, size(r, i, 5, 20, 100)), _digits(r, size(r, i, 5, 20, 100))),
  brute=b2)


def g19(r, i):
    n = size(r, i, 5, 30, 300)
    return arr(r, n, 0, 100), r.randint(1, n)


def b19(vals, k):
    vals = list(vals)
    del vals[len(vals) - k]
    return vals


P(19, "删除链表的倒数第 N 个结点", "链表", "中等",
  sig="removeNthFromEnd(head: Optional[ListNode], n: int) -> Optional[ListNode]",
  desc="""
给你一个链表，删除链表的**倒数第 `n` 个**节点，并返回链表的头节点。题目保证 `n` 不超过链表长度。

进阶：你能尝试只扫描一遍链表吗？
""",
  cons=["链表中节点数目为 sz，1 ≤ sz ≤ 30", "0 ≤ Node.val ≤ 100", "1 ≤ n ≤ sz"],
  hints=["删除节点需要找到它的**前一个**节点。为了统一处理删除头节点的情况，在头前面加一个哑节点。",
         "快慢指针：快指针先走 n 步，然后两者一起走，快指针到达末尾时，慢指针正好停在待删除节点的前一个。"],
  sol='''
class Solution:
    def removeNthFromEnd(self, head: Optional[ListNode], n: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        fast = slow = dummy
        for _ in range(n):
            fast = fast.next
        while fast.next:            # fast 到最后一个节点时停下
            fast = fast.next
            slow = slow.next
        slow.next = slow.next.next  # slow 是待删除节点的前一个
        return dummy.next
''',
  exp="""
**快慢指针 + 哑节点**：让 `fast` 先走 `n` 步，此时 `fast` 和 `slow` 之间相隔 n 个节点。然后两者同步前进，当 `fast` 停在最后一个节点时，`slow` 恰好是倒数第 `n + 1` 个节点，也就是待删除节点的前驱。

哑节点保证了删除头节点（`n` 等于链表长度）时也不需要特殊处理。

- 时间复杂度 O(L)，只扫描一遍；空间复杂度 O(1)。
""",
  tests=[([1, 2, 3, 4, 5], 2), ([1], 1), ([1, 2], 1), ([1, 2], 2)],
  known=[[1, 2, 3, 5], [], [1], [2]],
  gen=g19, brute=b19)


def b24(vals):
    out = list(vals)
    for i in range(0, len(out) - 1, 2):
        out[i], out[i + 1] = out[i + 1], out[i]
    return out


P(24, "两两交换链表中的节点", "链表", "中等",
  sig="swapPairs(head: Optional[ListNode]) -> Optional[ListNode]",
  desc="""
给你一个链表，**两两交换**其中相邻的节点，并返回交换后链表的头节点。

你必须真正交换节点，不能只修改节点内部的值。
""",
  cons=["链表中节点的数目在范围 [0, 100] 内", "0 ≤ Node.val ≤ 100"],
  hints=["用哑节点指向头，`prev` 指向待交换的一对节点之前的那个节点。",
         "设这一对是 `a`、`b`：依次让 `prev.next = b`、`a.next = b.next`、`b.next = a`，然后 `prev` 移到 `a`。"],
  sol='''
class Solution:
    def swapPairs(self, head: Optional[ListNode]) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        prev = dummy
        while prev.next and prev.next.next:
            a, b = prev.next, prev.next.next
            prev.next = b
            a.next = b.next
            b.next = a
            prev = a
        return dummy.next
''',
  exp="""
用哑节点简化头节点的处理。每次取出 `prev` 后面的两个节点 `a → b`，改成 `prev → b → a → (原来 b 的后继)`，然后把 `prev` 移到 `a`（交换后它是这一对里靠后的那个）。

递归写法：`swapPairs(head)` 中，新头是 `head.next`，`head.next` 等于对第三个节点开始的部分递归的结果。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([1, 2, 3, 4],), ([],), ([1],), ([1, 2, 3],)],
  known=[[2, 1, 4, 3], [], [1], [2, 1, 3]],
  gen=lambda r, i: (arr(r, size(r, i, 6, 30, 100), 0, 100),),
  brute=b24)


def g25(r, i):
    n = size(r, i, 8, 40, 500)
    return arr(r, n, 0, 1000), r.randint(1, min(n, 6) if i < 10 else n)


def b25(vals, k):
    out = []
    for s in range(0, len(vals), k):
        chunk = vals[s:s + k]
        out += chunk[::-1] if len(chunk) == k else chunk
    return out


P(25, "K 个一组翻转链表", "链表", "困难",
  sig="reverseKGroup(head: Optional[ListNode], k: int) -> Optional[ListNode]",
  desc="""
给你链表的头节点 `head`，每 `k` 个节点一组进行翻转，返回修改后的链表。

`k` 是正整数，不超过链表的长度。如果最后剩余的节点数不足 `k` 个，就保持它们原有的顺序。

你不能只改变节点内部的值，需要实际交换节点。进阶：你能只用 O(1) 的额外空间吗？
""",
  cons=["链表中的节点数目为 n", "1 ≤ k ≤ n ≤ 5000", "0 ≤ Node.val ≤ 1000"],
  hints=["先数一数从当前位置往后够不够 k 个节点，不够就结束。",
         "够的话，像「反转链表」那样把这 k 个节点反转，再把反转后的这一段接回前后两部分。用 `prev` 记录上一组的尾巴。"],
  sol='''
class Solution:
    def reverseKGroup(self, head: Optional[ListNode], k: int) -> Optional[ListNode]:
        dummy = ListNode(0, head)
        group_prev = dummy              # 上一组的最后一个节点
        while True:
            # 检查后面是否还有 k 个节点
            kth = group_prev
            for _ in range(k):
                kth = kth.next
                if kth is None:
                    return dummy.next
            group_next = kth.next
            # 反转 [group_prev.next, kth] 这一段
            prev, cur = group_next, group_prev.next
            while cur is not group_next:
                cur.next, prev, cur = prev, cur, cur.next
            first = group_prev.next     # 反转前的第一个，现在是这一组的最后一个
            group_prev.next = kth
            group_prev = first
''',
  exp="""
按组处理，每组做三件事：

1. 从 `group_prev`（上一组的尾节点）往后数 k 个，找到这一组的最后一个节点 `kth`；不足 k 个就直接返回。
2. 反转这一段。技巧：把 `prev` 初始化为 `kth.next`（下一组的头），这样反转完这一段自然就接上了后面。
3. 把上一组的尾巴 `group_prev.next` 指向 `kth`（这一组新的头），然后 `group_prev` 更新为这一组原来的第一个节点（现在的尾巴）。

- 时间复杂度 O(n)，空间复杂度 O(1)。
""",
  tests=[([1, 2, 3, 4, 5], 2), ([1, 2, 3, 4, 5], 3), ([1], 1), ([1, 2, 3, 4], 4)],
  known=[[2, 1, 4, 3, 5], [3, 2, 1, 4, 5], [1], [4, 3, 2, 1]],
  gen=g25, brute=b25)


def g138(r, i):
    n = size(r, i, 5, 20, 300) if i else 0
    return ([[r.randint(-100, 100), r.randrange(n) if r.random() < 0.7 else None] for _ in range(n)],)


P(138, "随机链表的复制", "链表", "中等",
  kind="random_list",
  sig="copyRandomList(head: Optional[Node]) -> Optional[Node]",
  inputs=["head"],
  starter='''# 节点已内置（不用再定义）：
# class Node:
#     def __init__(self, x: int, next: 'Node' = None, random: 'Node' = None):
#         self.val = int(x)
#         self.next = next
#         self.random = random

class Solution:
    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':
        pass
''',
  desc="""
给你一个长度为 `n` 的链表，每个节点除了 `next` 指针之外，还有一个 `random` 指针，它可以指向链表中的任何节点，也可以是 `None`。

请构造这个链表的**深拷贝**：新链表由 `n` 个**全新**的节点组成，每个新节点的值与对应的原节点相同，新节点的 `next` 和 `random` 也都指向新链表中对应的节点，使新链表能表示和原链表完全相同的结构。**新链表中的任何指针都不能指向原链表中的节点**，原链表也要保持不变。

判题时的输入输出说明：链表写成 `[val, random_index]` 的数组，`random_index` 是 `random` 指向的节点的下标，`null` 表示不指向任何节点。
""",
  cons=["0 ≤ n ≤ 1000", "-10⁴ ≤ Node.val ≤ 10⁴", "Node.random 为 None 或指向链表中的节点"],
  hints=["难点在于复制 `random` 时，它指向的节点可能还没被复制出来。",
         "用哈希表记录「原节点 → 新节点」：第一遍只创建所有新节点，第二遍再连接 `next` 和 `random`。"],
  sol='''
class Solution:
    def copyRandomList(self, head: 'Optional[Node]') -> 'Optional[Node]':
        mp = {None: None}           # 原节点 -> 新节点
        cur = head
        while cur:
            mp[cur] = Node(cur.val)
            cur = cur.next
        cur = head
        while cur:
            mp[cur].next = mp[cur.next]
            mp[cur].random = mp[cur.random]
            cur = cur.next
        return mp[head]
''',
  exp="""
**哈希表映射**：

1. 第一遍遍历，为每个原节点创建一个值相同的新节点，记录在 `mp[原节点] = 新节点` 里。
2. 第二遍遍历，`新.next = mp[原.next]`，`新.random = mp[原.random]`。把 `None` 也放进映射表里可以省掉判空。

O(1) 额外空间的做法：把每个新节点插在对应原节点后面（A → A' → B → B'），这样 `A'.random = A.random.next`；最后再把两条链表拆开（记得恢复原链表）。

- 时间复杂度 O(n)，空间复杂度 O(n)。
""",
  tests=[([[7, None], [13, 0], [11, 4], [10, 2], [1, 0]],), ([[1, 1], [2, 1]],), ([[3, None], [3, 0], [3, None]],), ([],)],
  known=[[[7, None], [13, 0], [11, 4], [10, 2], [1, 0]], [[1, 1], [2, 1]], [[3, None], [3, 0], [3, None]], []],
  gen=g138, brute=lambda data: data)


P(148, "排序链表", "链表", "中等",
  sig="sortList(head: Optional[ListNode]) -> Optional[ListNode]",
  desc="""
给你链表的头节点 `head`，请将其按**升序**排列并返回排序后的链表。

进阶：你可以在 O(n log n) 时间复杂度和常数级空间复杂度下完成吗？
""",
  cons=["链表中节点的数目在范围 [0, 5 × 10⁴] 内", "-10⁵ ≤ Node.val ≤ 10⁵"],
  hints=["链表上最适合的 O(n log n) 排序是**归并排序**：找中点切成两半，分别排序，再合并两个有序链表。",
         "用快慢指针找中点；合并就是「合并两个有序链表」那道题。"],
  sol='''
class Solution:
    def sortList(self, head: Optional[ListNode]) -> Optional[ListNode]:
        if head is None or head.next is None:
            return head
        # 快慢指针找中点，并从中间断开
        slow, fast = head, head.next
        while fast and fast.next:
            slow = slow.next
            fast = fast.next.next
        mid, slow.next = slow.next, None
        left = self.sortList(head)
        right = self.sortList(mid)
        # 合并两个有序链表
        dummy = tail = ListNode()
        while left and right:
            if left.val <= right.val:
                tail.next, left = left, left.next
            else:
                tail.next, right = right, right.next
            tail = tail.next
        tail.next = left or right
        return dummy.next
''',
  exp="""
**自顶向下归并排序**：

1. 用快慢指针找到中点，把链表断成两半（`fast` 从 `head.next` 出发，保证两个节点时也能正确切开）。
2. 递归排序两半。
3. 合并两个有序链表。

递归深度是 O(log n)。如果要严格 O(1) 空间，可以用**自底向上**的归并：先两两合并长度为 1 的段，再合并长度为 2、4、8……的段。

- 时间复杂度 O(n log n)，空间复杂度 O(log n)（递归栈）。
""",
  tests=[([4, 2, 1, 3],), ([-1, 5, 3, 4, 0],), ([],)],
  known=[[1, 2, 3, 4], [-1, 0, 3, 4, 5], []],
  gen=lambda r, i: (arr(r, size(r, i, 8, 40, 2000), -1000, 1000),),
  brute=sorted)


def g23(r, i):
    k = r.randint(0, 4) if i < 5 else r.randint(1, 8) if i < 10 else r.randint(20, 50)
    return ([sorted(arr(r, r.randint(0, 6 if i < 10 else 30), -100, 100)) for _ in range(k)],)


P(23, "合并 K 个升序链表", "链表", "困难",
  sig="mergeKLists(lists: List[Optional[ListNode]]) -> Optional[ListNode]",
  desc="""
给你一个链表数组，每个链表都已经按升序排列。请把所有链表合并到一个升序链表中，返回合并后的链表。
""",
  cons=["k == lists.length，0 ≤ k ≤ 10⁴", "0 ≤ lists[i].length ≤ 500", "-10⁴ ≤ lists[i][j] ≤ 10⁴", "所有链表的节点总数不超过 10⁴"],
  hints=["每次都要从 k 个链表头中选出最小的那个——这正是**最小堆**擅长的事。",
         "Python 的 `heapq` 比较元组时，如果值相同会继续比较第二个元素，而 ListNode 不能比较大小，所以要在中间放一个序号。也可以用分治，两两合并。"],
  sol='''
class Solution:
    def mergeKLists(self, lists: List[Optional[ListNode]]) -> Optional[ListNode]:
        heap = []
        for i, node in enumerate(lists):
            if node:
                heapq.heappush(heap, (node.val, i, node))
        dummy = tail = ListNode()
        while heap:
            _, i, node = heapq.heappop(heap)
            tail.next = node
            tail = node
            if node.next:
                heapq.heappush(heap, (node.next.val, i, node.next))
        return dummy.next
''',
  exp="""
**最小堆**：堆里始终保存每个链表当前的头节点。每次弹出最小的节点接到结果末尾，再把它的下一个节点放进堆。

注意堆中元素写成 `(值, 链表序号, 节点)`：值相同时会比较序号，避免去比较两个 `ListNode`（会报错）。

另一种做法是**分治合并**：像归并排序一样两两合并，复杂度同样是 O(N log k)。

- 时间复杂度 O(N log k)，N 是节点总数；空间复杂度 O(k)。
""",
  tests=[([[1, 4, 5], [1, 3, 4], [2, 6]],), ([],), ([[]],)],
  known=[[1, 1, 2, 3, 4, 4, 5, 6], [], []],
  gen=g23, brute=lambda lists: sorted(x for l in lists for x in l))


def g146(r, i):
    cap = r.randint(1, 3 if i < 6 else 8)
    nops = r.randint(5, 15) if i < 10 else r.randint(300, 600)
    keys = 4 if i < 10 else 20
    ops, args = ["LRUCache"], [[cap]]
    for _ in range(nops):
        if r.random() < 0.5:
            ops.append("put")
            args.append([r.randint(1, keys), r.randint(0, 100)])
        else:
            ops.append("get")
            args.append([r.randint(1, keys)])
    return ops, args


def b146(ops, args):
    cap = args[0][0]
    items = []  # [key, value]，越靠后越新
    out = [None]
    for op, a in zip(ops[1:], args[1:]):
        if op == "get":
            hit = [it for it in items if it[0] == a[0]]
            if hit:
                items.remove(hit[0])
                items.append(hit[0])
                out.append(hit[0][1])
            else:
                out.append(-1)
        else:
            items = [it for it in items if it[0] != a[0]] + [[a[0], a[1]]]
            if len(items) > cap:
                items.pop(0)
            out.append(None)
    return out


P(146, "LRU 缓存", "链表", "中等",
  cls="LRUCache",
  starter='''
class LRUCache:

    def __init__(self, capacity: int):
        pass

    def get(self, key: int) -> int:
        pass

    def put(self, key: int, value: int) -> None:
        pass
''',
  desc="""
请设计并实现一个满足 **LRU（最近最少使用）** 规则的缓存类 `LRUCache`：

- `LRUCache(capacity)`：以正整数 `capacity` 作为容量初始化缓存。
- `get(key)`：如果 `key` 存在于缓存中，返回它的值，否则返回 `-1`。
- `put(key, value)`：如果 `key` 已经存在，更新它的值；否则插入这组键值对。如果插入后键的数量超过了 `capacity`，就删除**最久没有被使用**的那个键。

`get` 和 `put` 都算作对这个键的一次「使用」。两个操作的平均时间复杂度都必须是 O(1)。
""",
  cons=["1 ≤ capacity ≤ 3000", "0 ≤ key ≤ 10⁴", "0 ≤ value ≤ 10⁵", "最多调用 2 × 10⁵ 次 get 和 put"],
  hints=["哈希表能 O(1) 查找，但记不住使用顺序；链表能 O(1) 调整顺序，但查找慢。把两者结合起来。",
         "用**双向链表**按使用时间排列节点（越靠近头越新），哈希表存「key → 链表节点」。用两个哨兵节点 head、tail 可以省去边界判断。"],
  sol='''
class DNode:
    def __init__(self, key=0, val=0):
        self.key, self.val = key, val
        self.prev = self.next = None


class LRUCache:

    def __init__(self, capacity: int):
        self.cap = capacity
        self.map = {}                       # key -> DNode
        self.head, self.tail = DNode(), DNode()   # 哨兵：head 后面最新，tail 前面最旧
        self.head.next, self.tail.prev = self.tail, self.head

    def _remove(self, node):
        node.prev.next, node.next.prev = node.next, node.prev

    def _add_front(self, node):
        node.prev, node.next = self.head, self.head.next
        self.head.next.prev = node
        self.head.next = node

    def get(self, key: int) -> int:
        node = self.map.get(key)
        if node is None:
            return -1
        self._remove(node)
        self._add_front(node)
        return node.val

    def put(self, key: int, value: int) -> None:
        node = self.map.get(key)
        if node:
            node.val = value
            self._remove(node)
        else:
            node = DNode(key, value)
            self.map[key] = node
            if len(self.map) > self.cap:
                old = self.tail.prev        # 最久没用的
                self._remove(old)
                del self.map[old.key]
        self._add_front(node)
''',
  exp="""
**哈希表 + 双向链表**：

- 双向链表按使用时间排序，`head` 之后是最近使用的，`tail` 之前是最久没用的。
- 哈希表从 key 直接找到链表节点，所以「把某个节点挪到最前面」是 O(1) 的：先从原位置摘下，再插到 `head` 后面。
- 超出容量时，删除 `tail.prev`，并从哈希表中删掉它的 key（所以节点里要存 key）。

Python 里也可以直接用 `collections.OrderedDict`：`move_to_end(key)` 标记为最新，`popitem(last=False)` 弹出最旧的。不过面试时通常希望你能手写双向链表。

- `get` 和 `put` 都是 O(1)，空间复杂度 O(capacity)。
""",
  tests=[(["LRUCache", "put", "put", "get", "put", "get", "put", "get", "get", "get"],
          [[2], [1, 10], [2, 20], [1], [3, 30], [2], [4, 40], [1], [3], [4]]),
         (["LRUCache", "put", "get", "put", "get", "get"], [[1], [2, 1], [2], [3, 2], [2], [3]])],
  known=[[None, None, None, 10, None, -1, None, -1, 30, 40], [None, None, 1, None, -1, 2]],
  ex=1,
  gen=g146, brute=b146)
