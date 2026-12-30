"""Original linked-list, LIFO and FIFO reference algorithms."""

import hashlib
import heapq
from collections import Counter, OrderedDict, deque


def chain_values(values, next, head):
    out = []
    while head != -1:
        out.append(values[head])
        head = next[head]
    return out


def erase_successor(next, head, predecessor):
    links = next[:]
    if predecessor == -1:
        head = links[head] if head != -1 else -1
    elif links[predecessor] != -1:
        links[predecessor] = links[links[predecessor]]
    out = []
    while head != -1:
        out.append(head)
        head = links[head]
    return out


def kth_end(values, next, head, k):
    fast = slow = head
    for _ in range(k):
        if fast == -1:
            return None
        fast = next[fast]
    while fast != -1:
        slow, fast = next[slow], next[fast]
    return values[slow] if slow != -1 else None


def unique_chain(values):
    out = []
    for value in values:
        if not out or value != out[-1]:
            out.append(value)
    return out


def binary_chain(bits):
    answer = 0
    for bit in bits:
        answer = 2 * answer + bit
    return answer


def reverse_segment(values, left, right):
    links = list(range(1, len(values))) + [-1] if values else []
    links.append(0 if values else -1)
    before = len(values)
    for _ in range(left):
        before = links[before]
    tail = links[before]
    for _ in range(right - left - 1):
        moved = links[tail]
        links[tail] = links[moved]
        links[moved] = links[before]
        links[before] = moved
    out, node = [], links[len(values)]
    while node != -1:
        out.append(values[node])
        node = links[node]
    return out


def cycle_info(next, head):
    slow = fast = head
    while fast != -1 and next[fast] != -1:
        slow, fast = next[slow], next[next[fast]]
        if slow == fast:
            entry = head
            while entry != slow:
                entry, slow = next[entry], next[slow]
            length, node = 1, next[entry]
            while node != entry:
                length, node = length + 1, next[node]
            return [entry, length]
    return [-1, 0]


def stable_partition(values, pivot):
    buckets = [[], [], []]
    for identity, value in enumerate(values):
        buckets[(value > pivot) - (value < pivot) + 1].append(identity)
    return buckets[0] + buckets[1] + buckets[2]


def add_forward(a, b):
    a, b, out, carry = a[:], b[:], [], 0
    while a or b or carry:
        carry += (a.pop() if a else 0) + (b.pop() if b else 0)
        out.append(carry % 10)
        carry //= 10
    return out[::-1] or [0]


def cyclic_intersection(next, a, b):
    # Constant auxiliary state: no visited-node set.
    ea, _ = cycle_info(next, a)
    eb, _ = cycle_info(next, b)
    if (ea == -1) != (eb == -1):
        return -1
    if ea != eb:
        node = next[ea]
        while node != ea and node != eb:
            node = next[node]
        return ea if node == eb else -1

    def distance(node, stop):
        count = 0
        while node != stop:
            count, node = count + 1, next[node]
        return count

    da, db = distance(a, ea), distance(b, eb)
    while da > db:
        a, da = next[a], da - 1
    while db > da:
        b, db = next[b], db - 1
    while a != b:
        a, b = next[a], next[b]
    return a


def alias_merge(values, next, heads):
    # Source chains may share suffixes. Emit each identity once, ordered by (value,id).
    heap, seen, answer = [], set(), []
    for node in heads:
        if node != -1 and node not in seen:
            seen.add(node)
            heapq.heappush(heap, (values[node], node))
    while heap:
        value, node = heapq.heappop(heap)
        answer.append(node)
        node = next[node]
        if node != -1 and node not in seen:
            seen.add(node)
            heapq.heappush(heap, (values[node], node))
    return answer


def expiring_lru(capacity, events):
    order, expiry, total, output, serial = OrderedDict(), [], 0, [], 0
    for event in events:
        now, operation, *args = event
        while expiry and expiry[0][0] <= now:
            _, token, key = heapq.heappop(expiry)
            if key in order and order[key][3] == token:
                total -= order.pop(key)[1]
        if operation == "get":
            key = args[0]
            if key in order:
                order.move_to_end(key)
                output.append(order[key][0])
            else:
                output.append(None)
        elif operation == "resize":
            capacity = args[0]
        else:
            key, value, weight, ttl = args
            if key in order:
                total -= order.pop(key)[1]
            serial += 1
            if weight <= capacity and ttl > 0:
                order[key] = (value, weight, now + ttl, serial)
                total += weight
                heapq.heappush(expiry, (now + ttl, serial, key))
        while total > capacity:
            _, removed = order.popitem(last=False)
            total -= removed[1]
    return {"reads": output, "lru": list(order)}


def persistent_rope(values, operations):
    # Immutable implicit treap. Every copied path preserves old roots.
    serial = 0

    def size(node):
        return node[4] if node else 0

    def node(value, priority, left=None, right=None):
        return (value, priority, left, right, 1 + size(left) + size(right))

    def fresh(value):
        nonlocal serial
        serial += 1
        # Deterministic pseudo-random priority, independently paired with identity.
        return node(value, (int.from_bytes(hashlib.sha256(str(serial).encode()).digest()[:8], "big"), serial))

    def merge(a, b):
        if not a or not b:
            return a or b
        if a[1] < b[1]:
            return node(a[0], a[1], a[2], merge(a[3], b))
        return node(b[0], b[1], merge(a, b[2]), b[3])

    def split(root, count):
        if not root:
            return None, None
        if size(root[2]) >= count:
            a, b = split(root[2], count)
            return a, node(root[0], root[1], b, root[3])
        a, b = split(root[3], count - size(root[2]) - 1)
        return node(root[0], root[1], root[2], a), b

    root = None
    for value in values:
        root = merge(root, fresh(value))
    versions, answer = [root], []
    for operation in operations:
        kind, version, *args = operation
        root = versions[version]
        if kind == "at":
            rank = args[0]
            while root:
                left = size(root[2])
                if rank == left:
                    answer.append(root[0])
                    break
                root, rank = (root[2], rank) if rank < left else (root[3], rank - left - 1)
        elif kind == "insert":
            position, value = args
            a, b = split(root, position)
            versions.append(merge(merge(a, fresh(value)), b))
        else:
            left, right = args
            a, b = split(root, left)
            _, c = split(b, right - left)
            versions.append(merge(a, c))
    return answer


def splice_order(size, operations):
    # Rank-based cut/paste via an implicit treap, without copying a whole sequence.
    nodes = [
        [i, None, None, 1, int.from_bytes(hashlib.sha256(str(i).encode()).digest()[:8], "big")] for i in range(size)
    ]

    def count(n):
        return n[3] if n is not None else 0

    def fix(n):
        n[3] = 1 + count(n[1]) + count(n[2])
        return n

    def merge(a, b):
        if a is None or b is None:
            return a if a is not None else b
        if (a[4], a[0]) < (b[4], b[0]):
            a[2] = merge(a[2], b)
            return fix(a)
        b[1] = merge(a, b[1])
        return fix(b)

    def split(n, k):
        if n is None:
            return None, None
        if count(n[1]) >= k:
            a, n[1] = split(n[1], k)
            return a, fix(n)
        n[2], b = split(n[2], k - count(n[1]) - 1)
        return fix(n), b

    root = None
    for n in nodes:
        root = merge(root, n)
    for left, right, position in operations:
        a, b = split(root, left)
        middle, c = split(b, right - left)
        root = merge(a, c)
        a, b = split(root, position)
        root = merge(merge(a, middle), b)
    out, pending = [], []
    while root is not None or pending:
        while root is not None:
            pending.append(root)
            root = root[1]
        root = pending.pop()
        out.append(root[0])
        root = root[2]
    return out


def backspace(text):
    stack = []
    for c in text:
        if c == "#":
            if stack:
                stack.pop()
        else:
            stack.append(c)
    return "".join(stack)


def base_digits(number, base):
    if number == 0:
        return "0"
    sign, number, stack = "-" if number < 0 else "", abs(number), []
    while number:
        number, digit = divmod(number, base)
        stack.append("0123456789ABCDEF"[digit])
    return sign + "".join(reversed(stack))


def postfix(tokens):
    stack = []
    for token in tokens:
        if token in ["+", "-", "*"]:
            b, a = stack.pop(), stack.pop()
            stack.append(a + b if token == "+" else a - b if token == "-" else a * b)
        else:
            stack.append(int(token))
    return stack[0]


def undo_actions(actions):
    stack, redo = [], []
    for action in actions:
        if action == ["undo"]:
            if stack:
                redo.append(stack.pop())
        elif action == ["redo"]:
            if redo:
                stack.append(redo.pop())
        else:
            stack.append(action[1])
            redo.clear()
    return stack


def stack_schedule(pushed, popped):
    stack, j = [], 0
    for value in pushed:
        stack.append(value)
        while stack and j < len(popped) and stack[-1] == popped[j]:
            stack.pop()
            j += 1
    return j == len(popped) and not stack


def warmer_days(temperatures):
    stack, out = [], [0] * len(temperatures)
    for i, value in enumerate(temperatures):
        while stack and temperatures[stack[-1]] < value:
            j = stack.pop()
            out[j] = i - j
        stack.append(i)
    return out


def circular_smaller(values):
    n, stack, out = len(values), [], [-1] * len(values)
    for step in range(2 * n):
        i = step % n
        while stack and values[stack[-1]] > values[i]:
            out[stack.pop()] = i
        if step < n:
            stack.append(i)
    return out


def postfix_tree(tokens):
    nodes, stack = [], []
    for token in tokens:
        if token in ["+", "-", "*"]:
            right, left = stack.pop(), stack.pop()
            nodes.append([token, left, right])
        else:
            nodes.append([token, -1, -1])
        stack.append(len(nodes) - 1)
    return nodes


def matrix_rectangle(grid):
    heights, best = [0] * (len(grid[0]) if grid else 0), 0
    for row in grid:
        heights = [h + 1 if v else 0 for h, v in zip(heights, row)]
        stack = []
        for i, h in enumerate(heights + [0]):
            left = i
            while stack and stack[-1][1] > h:
                start, old = stack.pop()
                best = max(best, old * (i - start))
                left = start
            if not stack or stack[-1][1] < h:
                stack.append((left, h))
    return best


def weighted_ranges(values):
    def contribution(sign):
        stack, total = [], 0
        for i in range(len(values) + 1):
            while stack and (i == len(values) or sign * values[stack[-1]] >= sign * values[i]):
                j = stack.pop()
                left = j - (stack[-1] if stack else -1)
                right = i - j
                # Sum of lengths for all left*right choices.
                total += values[j] * left * right * (left + right) // 2
            stack.append(i)
        return total

    return contribution(-1) - contribution(1)


def wide_rain(heights, widths):
    stack, x, total = [], [0], 0
    for width in widths:
        x.append(x[-1] + width)
    for i, height in enumerate(heights):
        while stack and heights[stack[-1]] < height:
            bottom = stack.pop()
            if not stack:
                break
            left = stack[-1]
            total += (min(height, heights[left]) - heights[bottom]) * (x[i] - x[left + 1])
        stack.append(i)
    return total


def quota_subsequence(text, quota):
    remaining, used, stack = Counter(text), Counter(), []
    for c in text:
        remaining[c] -= 1
        if used[c] == quota.get(c, 0):
            continue
        while stack and stack[-1] > c and used[stack[-1]] - 1 + remaining[stack[-1]] >= quota.get(stack[-1], 0):
            used[stack.pop()] -= 1
        stack.append(c)
        used[c] += 1
    return "".join(stack)


def boolean_flip(expression):
    # Fully parenthesized expression; pair stores minimum edit cost for values 0 and 1.
    stack = []
    for token in expression:
        if token in "01":
            stack.append((int(token == "1"), int(token == "0")))
        elif token in "&|":
            stack.append(token)
        elif token == ")":
            right, op, left = stack.pop(), stack.pop(), stack.pop()
            costs = [10**9, 10**9]
            for a in [0, 1]:
                for b in [0, 1]:
                    for chosen in "&|":
                        value = a & b if chosen == "&" else a | b
                        costs[value] = min(costs[value], left[a] + right[b] + int(chosen != op))
            stack.append(tuple(costs))
    costs = stack[0]
    return costs[1] if costs[0] == 0 else costs[0]


def service_queue(operations):
    queue, out = deque(), []
    for op in operations:
        if op[0] == "add":
            queue.append(op[1])
        else:
            out.append(queue.popleft() if queue else None)
    return {"served": out, "waiting": list(queue)}


def interleave(values):
    half = len(values) // 2
    return [x for pair in zip(values[:half], values[half:]) for x in pair]


def first_unique_stream(text):
    queue, counts, out = deque(), Counter(), []
    for c in text:
        counts[c] += 1
        queue.append(c)
        while queue and counts[queue[0]] > 1:
            queue.popleft()
        out.append(queue[0] if queue else None)
    return out


def elimination(size, step):
    queue, out = deque(range(size)), []
    while queue:
        queue.rotate(-((step - 1) % len(queue)))
        out.append(queue.popleft())
    return out


def reverse_queue_prefix(values, k):
    queue = deque(values)
    stack = [queue.popleft() for _ in range(k)]
    queue.extend(reversed(stack))
    queue.rotate(-(len(values) - k))
    return list(queue)


def two_stack_queue(operations):
    incoming, outgoing, answers, transfers = [], [], [], 0
    for op in operations:
        if op[0] == "add":
            incoming.append(op[1])
        else:
            if not outgoing:
                while incoming:
                    outgoing.append(incoming.pop())
                    transfers += 1
            answers.append(outgoing.pop() if outgoing else None)
    return {"served": answers, "transfers": transfers}


def maze_paths(grid):
    rows, cols = len(grid), len(grid[0])
    if grid[0][0] or grid[-1][-1]:
        return [-1, 0]
    distance, ways, queue = {(0, 0): 0}, Counter({(0, 0): 1}), deque([(0, 0)])
    while queue:
        r, c = queue.popleft()
        for a, b in [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]:
            if 0 <= a < rows and 0 <= b < cols and not grid[a][b]:
                if (a, b) not in distance:
                    distance[a, b] = distance[r, c] + 1
                    queue.append((a, b))
                if distance[a, b] == distance[r, c] + 1:
                    ways[a, b] += ways[r, c]
    return [distance.get((rows - 1, cols - 1), -1), ways[rows - 1, cols - 1]]


def window_extrema(values, width):
    low, high, out = deque(), deque(), []
    for i, value in enumerate(values):
        for queue, sign in [(low, 1), (high, -1)]:
            while queue and queue[0] <= i - width:
                queue.popleft()
            while queue and sign * values[queue[-1]] >= sign * value:
                queue.pop()
            queue.append(i)
        if i + 1 >= width:
            out.append([values[low[0]], values[high[0]]])
    return out


def round_robin(jobs, quantum):
    jobs = sorted(enumerate(jobs), key=lambda row: (row[1][0], row[0]))
    queue, left, finished, time, cursor = deque(), {}, [0] * len(jobs), 0, 0
    while cursor < len(jobs) or queue:
        if not queue:
            time = max(time, jobs[cursor][1][0])
        while cursor < len(jobs) and jobs[cursor][1][0] <= time:
            identity, (arrival, work) = jobs[cursor]
            left[identity] = work
            queue.append(identity)
            cursor += 1
        identity = queue.popleft()
        work = min(quantum, left[identity])
        time += work
        left[identity] -= work
        while cursor < len(jobs) and jobs[cursor][1][0] <= time:
            other, (arrival, work) = jobs[cursor]
            left[other] = work
            queue.append(other)
            cursor += 1
        if left[identity]:
            queue.append(identity)
        else:
            finished[identity] = time
    return finished


def persistent_queue(operations):
    # Append-only predecessor chains; binary lifting reads a version's oldest node.
    nodes, versions, out = [], [(-1, 0)], []
    for operation in operations:
        kind, version, *args = operation
        tail, size = versions[version]
        if kind == "add":
            jumps = [tail]
            level = 1
            while jumps[-1] != -1 and level <= len(nodes[jumps[-1]][1]):
                jumps.append(nodes[jumps[-1]][1][level - 1])
                level += 1
            nodes.append((args[0], jumps))
            versions.append((len(nodes) - 1, size + 1))
        else:
            node, steps = tail, size - 1
            if size:
                for bit in range(steps.bit_length()):
                    if steps >> bit & 1:
                        node = nodes[node][1][bit]
                out.append(nodes[node][0])
            else:
                out.append(None)
            versions.append((tail if size > 1 else -1, max(0, size - 1)))
    return out


def minimum_turns(grid):
    rows, cols = len(grid), len(grid[0])
    if grid[0][0] or grid[-1][-1]:
        return -1
    moves = [(-1, 0), (0, 1), (1, 0), (0, -1)]
    distance, queue = {}, deque()
    for direction in range(4):
        distance[0, 0, direction] = 0
        queue.append((0, 0, direction, 0))
    while queue:
        r, c, d, cost = queue.popleft()
        if distance[r, c, d] != cost:
            continue
        for e, (dr, dc) in enumerate(moves):
            a, b = r + dr, c + dc
            weight = int(d != e)
            if 0 <= a < rows and 0 <= b < cols and not grid[a][b] and cost + weight < distance.get((a, b, e), 10**9):
                distance[a, b, e] = cost + weight
                state = (a, b, e, cost + weight)
                (queue.append if weight else queue.appendleft)(state)
    return (
        min((distance.get((rows - 1, cols - 1, d), 10**9) for d in range(4)), default=10**9)
        if any((rows - 1, cols - 1, d) in distance for d in range(4))
        else -1
    )


def rectangle_maxima(grid, height, width):
    def maxima(values, size):
        queue, out = deque(), []
        for i, value in enumerate(values):
            while queue and queue[0] <= i - size:
                queue.popleft()
            while queue and values[queue[-1]] <= value:
                queue.pop()
            queue.append(i)
            if i + 1 >= size:
                out.append(values[queue[0]])
        return out

    horizontal = [maxima(row, width) for row in grid]
    columns = [maxima(list(column), height) for column in zip(*horizontal)]
    return list(map(list, zip(*columns)))


def keys_maze(grid):
    rows, cols = len(grid), len(grid[0])
    keys = sorted({c for row in grid for c in row if c in "abcdef"})
    bits = {c: 1 << i for i, c in enumerate(keys)}
    start = next((r, c) for r, row in enumerate(grid) for c, value in enumerate(row) if value == "@")
    target, seen, queue = (1 << len(keys)) - 1, {(*start, 0)}, deque([(*start, 0, 0)])
    while queue:
        r, c, mask, d = queue.popleft()
        if mask == target:
            return d
        for a, b in [(r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)]:
            if not (0 <= a < rows and 0 <= b < cols) or grid[a][b] == "#":
                continue
            char = grid[a][b]
            if char in "ABCDEF" and not (mask & bits.get(char.lower(), 0)):
                continue
            updated = mask | bits.get(char, 0)
            state = (a, b, updated)
            if state not in seen:
                seen.add(state)
                queue.append((*state, d + 1))
    return -1


def window_medians(values, width):
    # Offline coordinate compression + Fenwick order statistics, not a sorted list insertion.
    coordinates = sorted(set(values))
    ranks = {v: i + 1 for i, v in enumerate(coordinates)}
    tree, out = [0] * (len(coordinates) + 1), []

    def add(value, delta):
        i = ranks[value]
        while i < len(tree):
            tree[i] += delta
            i += i & -i

    def select(rank):
        index, step = 0, 1 << (len(coordinates).bit_length() - 1)
        while step:
            nxt = index + step
            if nxt < len(tree) and tree[nxt] < rank:
                index, rank = nxt, rank - tree[nxt]
            step >>= 1
        return coordinates[index]

    for i, value in enumerate(values):
        add(value, 1)
        if i >= width:
            add(values[i - width], -1)
        if i + 1 >= width:
            out.append(select((width + 1) // 2))
    return out
