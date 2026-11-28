"""Exact cumulative, range and sparse difference-array references."""

import itertools
from collections import Counter, deque


def lead_changes(rounds):
    lead = previous = switches = 0
    for first, second in rounds:
        lead += first - second
        direction = (lead > 0) - (lead < 0)
        if direction:
            switches += int(previous != 0 and previous != direction)
            previous = direction
    return {"switches": switches, "final": lead}


def equilibrium(values):
    left, right = 0, sum(values)
    for i, value in enumerate(values):
        right -= value
        if left == right:
            return i
        left += value
    return -1


def increments(totals):
    return [totals[i + 1] - totals[i] for i in range(len(totals) - 1)]


def threshold_boundaries(values, targets):
    from bisect import bisect_left

    prefix = list(itertools.accumulate(values, initial=0))
    result = []
    for target in targets:
        boundary = bisect_left(prefix, target)
        result.append(boundary if boundary < len(prefix) else -1)
    return result


def best_burst(values, width):
    current = best = sum(itertools.islice(values, width))
    start = 0
    for i in range(width, len(values)):
        current += values[i] - values[i - width]
        if current > best:
            best, start = current, i - width + 1
    return {"start": start, "sum": best}


def signed_target_count(values, target):
    seen, current, count = Counter({0: 1}), 0, 0
    for value in values:
        current += value
        count += seen[current - target]
        seen[current] += 1
    return count


def summed_area(grid):
    rows, cols = len(grid), len(grid[0]) if grid else 0
    out = [[0] * (cols + 1) for _ in range(rows + 1)]
    for r, row in enumerate(grid, 1):
        running = 0
        for c, value in enumerate(row, 1):
            running += value
            out[r][c] = out[r - 1][c] + running
    return out


def rectangle_sum(prefix, top, left, bottom, right):
    return prefix[bottom][right] - prefix[top][right] - prefix[bottom][left] + prefix[top][left]


def largest_budget_square(grid, budget):
    rows, cols = len(grid), len(grid[0]) if grid else 0
    prefix = summed_area(grid)

    def find(side):
        for row in range(rows - side + 1):
            for col in range(cols - side + 1):
                if rectangle_sum(prefix, row, col, row + side, col + side) <= budget:
                    return row, col
        return None

    lo, hi, position = 0, min(rows, cols) + 1, (None, None)
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        found = find(mid)
        if found is None:
            hi = mid
        else:
            lo, position = mid, found
    return {"side": lo, "row": position[0], "col": position[1]}


def diamond_totals(grid, queries):
    rows, cols = len(grid), len(grid[0])
    size = rows + cols - 1
    lattice = [[0] * size for _ in range(size)]
    for r, row in enumerate(grid):
        for c, value in enumerate(row):
            lattice[r + c][r - c + cols - 1] = value
    prefix = summed_area(lattice)
    result = []
    for r, c, radius in queries:
        u, v = r + c, r - c + cols - 1
        result.append(
            rectangle_sum(
                prefix, max(0, u - radius), max(0, v - radius), min(size, u + radius + 1), min(size, v + radius + 1)
            )
        )
    return result


def bit_add(bit, rank, delta):
    index = rank + 1
    while index < len(bit):
        bit[index] += delta
        index += index & -index


def bit_prefix(bit, end):
    result = 0
    while end:
        result += bit[end]
        end -= end & -end
    return result


def bit_select(bit, order):
    index = 0
    jump = 1 << ((len(bit) - 1).bit_length() - 1)
    while jump:
        trial = index + jump
        if trial < len(bit) and bit[trial] < order:
            order -= bit[trial]
            index = trial
        jump >>= 1
    return index


def bounded_sum_count(values, min_length, max_length, low, high):
    from bisect import bisect_left, bisect_right

    prefix = list(itertools.accumulate(values, initial=0))
    keys = sorted(set(prefix))
    ranks = {key: i for i, key in enumerate(keys)}
    bit, count = [0] * (len(keys) + 1), 0
    for end in range(1, len(prefix)):
        if end >= min_length:
            bit_add(bit, ranks[prefix[end - min_length]], 1)
        expired = end - max_length - 1
        if expired >= 0:
            bit_add(bit, ranks[prefix[expired]], -1)
        first = bisect_left(keys, prefix[end] - high)
        stop = bisect_right(keys, prefix[end] - low)
        count += bit_prefix(bit, stop) - bit_prefix(bit, first)
    return count


def shortest_threshold(values, min_length, target):
    prefix = list(itertools.accumulate(values, initial=0))
    starts, best = deque(), None
    for end in range(min_length, len(prefix)):
        candidate = end - min_length
        while starts and prefix[starts[-1]] >= prefix[candidate]:
            starts.pop()
        starts.append(candidate)
        while starts and prefix[end] - prefix[starts[0]] >= target:
            start = starts.popleft()
            choice = (end - start, start, end)
            if best is None or choice < best:
                best = choice
    return [best[1], best[2]] if best is not None else None


def best_rectangle_below(grid, limit):
    from bisect import bisect_left

    if not grid or not grid[0]:
        return None
    if len(grid) > len(grid[0]):
        grid = list(zip(*grid))
    rows, cols = len(grid), len(grid[0])
    answer = None
    for top in range(rows):
        totals = [0] * cols
        for bottom in range(top, rows):
            for c, value in enumerate(grid[bottom]):
                totals[c] += value
            prefix = list(itertools.accumulate(totals, initial=0))
            keys = sorted(set(prefix))
            ranks = {value: i for i, value in enumerate(keys)}
            bit = [0] * (len(keys) + 1)
            bit_add(bit, ranks[0], 1)
            for seen, current in enumerate(prefix[1:], 1):
                lower = bisect_left(keys, current - limit)
                before = bit_prefix(bit, lower)
                if before < seen:
                    previous = keys[bit_select(bit, before + 1)]
                    score = current - previous
                    if score == limit:
                        return score
                    if answer is None or score > answer:
                        answer = score
                bit_add(bit, ranks[current], 1)
    return answer


def sparse_cover(rectangles, points):
    from bisect import bisect_left

    keys = sorted({y for _, y in points})
    ranks = {y: i for i, y in enumerate(keys)}
    events = []
    for x0, y0, x1, y1, weight in rectangles:
        if x0 < x1 and y0 < y1:
            a, b = bisect_left(keys, y0), bisect_left(keys, y1)
            events.extend([(x0, a, b, weight), (x1, a, b, -weight)])
    events.sort()
    answer, bit, cursor = [0] * len(points), [0] * (len(keys) + 1), 0
    for index in sorted(range(len(points)), key=lambda i: points[i][0]):
        x, y = points[index]
        while cursor < len(events) and events[cursor][0] <= x:
            _, a, b, weight = events[cursor]
            bit_add(bit, a, weight)
            bit_add(bit, b, -weight)
            cursor += 1
        answer[index] = bit_prefix(bit, ranks[y] + 1)
    return answer


def persistent_difference(size, operations):
    versions, result = [None], []

    def aggregates(node):
        return node[2:] if node else (0, 0)

    def update(node, a, b, index, delta):
        if b - a == 1:
            count = aggregates(node)[0] + delta
            return (None, None, count, a * count) if count else None
        left, right = node[:2] if node else (None, None)
        middle = (a + b) // 2
        if index < middle:
            left = update(left, a, middle, index, delta)
        else:
            right = update(right, middle, b, index, delta)
        if left is None and right is None:
            return None
        dl, wl = aggregates(left)
        dr, wr = aggregates(right)
        return left, right, dl + dr, wl + wr

    def accumulate(node, a, b, end):
        if not node or end <= a:
            return 0, 0
        if b <= end:
            return aggregates(node)
        middle = (a + b) // 2
        dl, wl = accumulate(node[0], a, middle, end)
        dr, wr = accumulate(node[1], middle, b, end)
        return dl + dr, wl + wr

    def prefix(node, end):
        difference, weighted = accumulate(node, 0, size, end)
        return end * difference - weighted

    for op, version, left, right, *extra in operations:
        root = versions[version]
        if op == "add":
            delta = extra[0]
            if left < right and delta:
                root = update(root, 0, size, left, delta)
                if right < size:
                    root = update(root, 0, size, right, -delta)
            versions.append(root)
        else:
            result.append(prefix(root, right) - prefix(root, left))
    return result
