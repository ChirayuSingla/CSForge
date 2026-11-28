"""Exact frequency-map procedures for the hashing and counting curriculum."""

import math
from collections import Counter


def first_unique(values):
    counts = Counter(values)
    return next((i for i, value in enumerate(values) if counts[value] == 1), -1)


def inventory_reconcile(available, demand):
    stock, needed = Counter(available), Counter(demand)
    return {"leftover": sorted((stock - needed).items()), "short": sorted((needed - stock).items())}


def frequency_histogram(values):
    return sorted(Counter(Counter(values).values()).items())


def transition_mode(values):
    counts = Counter(zip(values, values[1:]))
    if not counts:
        return None
    winner = min(counts, key=lambda pair: (-counts[pair], pair))
    return {"transition": list(winner), "count": counts[winner]}


def disjoint_pairs(values):
    counts = Counter(values)
    return {
        "pairs": sum(count // 2 for count in counts.values()),
        "leftovers": sorted(k for k, v in counts.items() if v % 2),
    }


def anagram_positions(words):
    groups = {}
    for i, word in enumerate(words):
        signature = [0] * 26
        for char in word:
            signature[ord(char) - 97] += 1
        groups.setdefault(tuple(signature), []).append(i)
    return list(groups.values())


def equal_after_delete(values):
    counts, buckets = {}, Counter()
    top = answer = deletions = 0
    for size, key in enumerate(values, 1):
        old = counts.get(key, 0)
        if old:
            buckets[old] -= 1
            if buckets[old] == 0:
                del buckets[old]
        freq = old + 1
        counts[key] = freq
        buckets[freq] += 1
        top = max(top, freq)
        ways = size if top == 1 else 0
        if top > 1 and buckets[top] == 1 and top + (top - 1) * buckets[top - 1] == size:
            ways += top
        if top > 1 and buckets[1] == 1 and 1 + top * buckets[top] == size:
            ways += 1
        if ways:
            answer = size
            deletions = ways
    return {"length": answer, "deletions": deletions}


def equal_load_quadruples(a, b, c, d, offset):
    left = Counter(x + y for x in a for y in b)
    return sum(left[x + y + offset] for x in c for y in d)


def exactly_one_odd(values):
    seen, mask, answer = Counter({0: 1}), 0, 0
    for value in values:
        mask ^= 1 << value
        answer += sum(seen[mask ^ (1 << bit)] for bit in range(20))
        seen[mask] += 1
    return answer


def frequency_extrema(operations):
    # The sentinel links to the smallest and largest occupied positive counts.
    nodes, counts, answers = {0: [0, 0, 0]}, {}, []

    def insert(frequency, previous, following):
        nodes[frequency] = [previous, following, 0]
        nodes[previous][1] = nodes[following][0] = frequency

    for event in operations:
        if event[0] == "?":
            answers.append([nodes[0][1], nodes[0][0]])
            continue
        op, key = event
        old = counts.get(key, 0)
        if op == "dec" and not old:
            continue
        increase = op == "inc"
        new = old + (1 if increase else -1)
        if new:
            if new not in nodes:
                if increase:
                    insert(new, old, nodes[old][1])
                else:
                    insert(new, nodes[old][0], old)
            nodes[new][2] += 1
            counts[key] = new
        else:
            del counts[key]
        if old:
            nodes[old][2] -= 1
            if not nodes[old][2]:
                previous, following, _ = nodes.pop(old)
                nodes[previous][1], nodes[following][0] = following, previous
    return answers


def range_equal_pairs(values, queries):
    block = max(1, math.isqrt(len(values)))
    order = sorted(
        range(len(queries)),
        key=lambda i: (queries[i][0] // block, queries[i][1] if (queries[i][0] // block) % 2 == 0 else -queries[i][1]),
    )
    answer = [0] * len(queries)
    counts, left, right, pairs = Counter(), 0, 0, 0

    def add(key):
        nonlocal pairs
        pairs += counts[key]
        counts[key] += 1

    def remove(key):
        nonlocal pairs
        counts[key] -= 1
        pairs -= counts[key]
        if not counts[key]:
            del counts[key]

    for i in order:
        a, b = queries[i]
        while left > a:
            left -= 1
            add(values[left])
        while right < b:
            add(values[right])
            right += 1
        while left < a:
            remove(values[left])
            left += 1
        while right > b:
            right -= 1
            remove(values[right])
        answer[i] = pairs
    return answer


def subtree_modes(parents, labels):
    n = len(labels)
    children = [[] for _ in labels]
    for child, parent in enumerate(parents, 1):
        children[parent].append(child)
    states, answers = [None] * n, [None] * n
    for node in range(n - 1, -1, -1):
        group = children[node]
        keep = max(group, key=lambda child: len(states[child][0])) if group else -1
        counts, highest, modes = states[keep] if group else ({}, 0, 0)

        def add(key, amount):
            nonlocal highest, modes
            freq = counts.get(key, 0) + amount
            counts[key] = freq
            if freq > highest:
                highest, modes = freq, key
            elif freq == highest:
                modes += key

        for child in group:
            if child != keep:
                for key, amount in states[child][0].items():
                    add(key, amount)
            states[child] = None
        add(labels[node], 1)
        answers[node] = [highest, modes]
        states[node] = counts, highest, modes
    return answers


def bounded_distinct(values, k, lo, hi):
    def at_most(limit):
        counts, left, answer = Counter(), 0, 0
        for right, value in enumerate(values):
            counts[value] += 1
            while len(counts) > limit:
                old = values[left]
                counts[old] -= 1
                if not counts[old]:
                    del counts[old]
                left += 1
            first = max(left, right - hi + 1)
            last = right - lo + 1
            answer += max(0, last - first + 1)
        return answer

    return at_most(k) - at_most(k - 1) if k else 0


def versioned_bags(operations):
    values = sorted({event[2] for event in operations if event[0] == "set"})
    coordinates = {key: i for i, key in enumerate(values)}
    depth = (max(1, len(values)) - 1).bit_length()
    nodes, intern, versions, answers = [(0, 0)], {}, [0], []

    def change(root, level, index, count):
        if not level:
            return -count  # Negative IDs encode positive leaf counts; 0 is all-zero.
        left, right = nodes[root]
        if index & (1 << (level - 1)):
            right = change(right, level - 1, index, count)
        else:
            left = change(left, level - 1, index, count)
        if not (left or right):
            return 0
        key = (level, left, right)
        if key not in intern:
            intern[key] = len(nodes)
            nodes.append((left, right))
        return intern[key]

    for event in operations:
        if event[0] == "set":
            _, version, key, count = event
            versions.append(change(versions[version], depth, coordinates[key], count))
        else:
            _, a, b = event
            answers.append(versions[a] == versions[b])
    return answers
