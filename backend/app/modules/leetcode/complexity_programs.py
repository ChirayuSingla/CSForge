"""Exact workload and peak-memory references for complexity practice."""

import math


def harmonic_work(n):
    total, start = 0, 1
    while start <= n:
        quotient = n // start
        end = n // quotient
        total += quotient * (end - start + 1)
        start = end + 1
    return total


def alias_memory(events):
    names, blocks = {}, {}
    live = peak = serial = 0
    for event in events:
        op, name = event[:2]
        if op == "alloc":
            serial += 1
            names[name] = serial
            blocks[serial] = [event[2], 1]
            live += event[2]
            peak = max(peak, live)
        elif op == "alias":
            block = names[event[2]]
            names[name] = block
            blocks[block][1] += 1
        else:
            block = names.pop(name)
            blocks[block][1] -= 1
            if blocks[block][1] == 0:
                live -= blocks.pop(block)[0]
    return {"peak": peak, "live": live, "bindings": len(names)}


def merge_comparison_distribution(n):
    memo = {0: {0: 1}, 1: {0: 1}}

    def solve(size):
        if size in memo:
            return memo[size]
        left, right = size // 2, size - size // 2
        merged = {}
        for count in range(min(left, right), size):
            ways = 0
            if count >= left and count - left < right:
                ways += math.comb(count - 1, left - 1)
            if count >= right and count - right < left:
                ways += math.comb(count - 1, right - 1)
            merged[count] = ways
        result = {}
        for a, a_ways in solve(left).items():
            for b, b_ways in solve(right).items():
                for c, c_ways in merged.items():
                    key = a + b + c
                    result[key] = result.get(key, 0) + a_ways * b_ways * c_ways
        memo[size] = result
        return result

    return [[count, ways] for count, ways in sorted(solve(n).items())]


def evaluation_peak(nodes):
    peaks, first = [], []
    for node in nodes:
        left, right = node["left"], node["right"]
        if left is None:
            peaks.append(node["size"] + node["scratch"])
            first.append(None)
            continue
        a, b = nodes[left]["size"], nodes[right]["size"]
        combine = a + b + node["size"] + node["scratch"]
        left_peak = max(peaks[left], a + peaks[right], combine)
        right_peak = max(peaks[right], b + peaks[left], combine)
        peaks.append(min(left_peak, right_peak))
        first.append(left if left_peak <= right_peak else right)
    order, pending = [], [(len(nodes) - 1, False)]
    while pending:
        index, done = pending.pop()
        node = nodes[index]
        if done or node["left"] is None:
            order.append(index)
            continue
        a = first[index]
        b = node["right"] if a == node["left"] else node["left"]
        pending.extend([(index, True), (b, False), (a, False)])
    return {"peak": peaks[-1], "order": order}


def stable_quick_work(permutation):
    n = len(permutation)
    if not n:
        return {"comparisons": 0, "height": 0}
    rank = [0] * n
    for position, value in enumerate(permutation):
        rank[value - 1] = position
    left, right, stack = [-1] * n, [-1] * n, []
    for value in range(n):
        last = -1
        while stack and rank[stack[-1]] > rank[value]:
            last = stack.pop()
        if stack:
            right[stack[-1]] = value
        if last >= 0:
            left[value] = last
        stack.append(value)
    total = height = 0
    pending = [(stack[0], 0)]
    while pending:
        value, depth = pending.pop()
        total += depth
        height = max(height, depth + 1)
        for child in (left[value], right[value]):
            if child >= 0:
                pending.append((child, depth + 1))
    return {"comparisons": total, "height": height}
