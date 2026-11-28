"""Loop bounds, simultaneous events, bit predicates and control-flow repairs."""


def simultaneous_windows(intervals):
    events = sorted(event for start, end in intervals for event in ((start, 1), (end, -1)))
    index = active = best = 0
    earliest = None
    while index < len(events):
        time, change = events[index][0], 0
        while index < len(events) and events[index][0] == time:
            change += events[index][1]
            index += 1
        active += change
        if active > best:
            best, earliest = active, time
    return {"maximum": best, "earliest": earliest}


def floor_iterations(n, a, b, m):
    answer = 0
    while True:
        if a >= m:
            answer += n * (n - 1) // 2 * (a // m)
            a %= m
        if b >= m:
            answer += n * (b // m)
            b %= m
        height = a * n + b
        if height < m:
            return answer
        n, b = divmod(height, m)
        a, m = m, a


def disjoint_bit_pairs(n, m):
    if not n or not m:
        return 0
    modulus = 1000000007
    left, right = n - 1, m - 1
    states = {(True, True): 1}
    for position in reversed(range(max(left.bit_length(), right.bit_length(), 1))):
        following = {}
        for (tight_left, tight_right), count in states.items():
            upper_left = (left >> position) & 1 if tight_left else 1
            upper_right = (right >> position) & 1 if tight_right else 1
            for x in range(upper_left + 1):
                for y in range(upper_right + 1):
                    if x and y:
                        continue
                    key = tight_left and x == upper_left, tight_right and y == upper_right
                    following[key] = (following.get(key, 0) + count) % modulus
        states = following
    return sum(states.values()) % modulus


def minimum_arrow_repairs(grid):
    from collections import deque

    rows, columns = len(grid), len(grid[0])
    distance = [[rows * columns + 1] * columns for _ in grid]
    distance[0][0] = 0
    pending, settled = deque([(0, 0)]), set()
    directions = [(0, 1, "R"), (1, 0, "D"), (0, -1, "L"), (-1, 0, "U")]
    while pending:
        row, column = pending.popleft()
        if (row, column) in settled:
            continue
        settled.add((row, column))
        if row == rows - 1 and column == columns - 1:
            return distance[row][column]
        for dr, dc, symbol in directions:
            nr, nc = row + dr, column + dc
            if not (0 <= nr < rows and 0 <= nc < columns) or (nr, nc) in settled:
                continue
            weight = int(grid[row][column] != symbol)
            candidate = distance[row][column] + weight
            if candidate < distance[nr][nc]:
                distance[nr][nc] = candidate
                if weight:
                    pending.append((nr, nc))
                else:
                    pending.appendleft((nr, nc))
    raise ValueError("unreachable grid")
