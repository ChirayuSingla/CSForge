"""Balanced middle operations, reverse deck construction and monotonic windows."""

from collections import deque


def middle_queue(operations):
    left, right, out = deque(), deque(), []

    def balance():
        while len(left) > len(right) + 1:
            right.appendleft(left.pop())
        while len(left) < len(right):
            left.append(right.popleft())

    for operation in operations:
        op, *args = operation
        if op == "front":
            left.appendleft(args[0])
        elif op == "back":
            right.append(args[0])
        elif op == "middle":
            # Insert BEFORE index floor(n/2), choosing the left middle boundary.
            if len(left) > len(right):
                right.appendleft(left.pop())
            left.append(args[0])
        elif not left:
            out.append(None)
        elif op == "pop-front":
            out.append(left.popleft())
        elif op == "pop-back":
            out.append(right.pop() if right else left.pop())
        else:
            # Remove index floor((n-1)/2), the left middle element.
            out.append(left.pop())
        balance()
    return {"removed": out, "remaining": list(left) + list(right)}


def reveal_deck(cards):
    queue = deque()
    for card in sorted(cards, reverse=True):
        if queue:
            queue.appendleft(queue.pop())
        queue.appendleft(card)
    return list(queue)


def end_score(values, count):
    score = best = sum(values[:count])
    for right in range(1, count + 1):
        score += values[-right] - values[count - right]
        best = max(best, score)
    return best


def robot_budget(charge, running, budget):
    candidates, total, left, best = deque(), 0, 0, 0
    for right, value in enumerate(charge):
        total += running[right]
        while candidates and charge[candidates[-1]] <= value:
            candidates.pop()
        candidates.append(right)
        while left <= right and charge[candidates[0]] + (right - left + 1) * total > budget:
            if candidates[0] == left:
                candidates.popleft()
            total -= running[left]
            left += 1
        best = max(best, right - left + 1)
    return best


def constrained_best(values, gap):
    modulus = 1000000007
    groups = deque()
    best = None
    ways = 0
    for i, value in enumerate(values):
        while groups:
            while groups[0][1] and groups[0][1][0][0] < i - gap:
                _, count = groups[0][1].popleft()
                groups[0][2] = (groups[0][2] - count) % modulus
            if groups[0][1]:
                break
            groups.popleft()
        previous = groups[0][0] if groups else 0
        count = ((groups[0][2] if groups else 0) + int(previous == 0)) % modulus
        score = value + previous
        if best is None or score > best:
            best, ways = score, count
        elif score == best:
            ways = (ways + count) % modulus
        if score >= 0:
            while groups and groups[-1][0] < score:
                groups.pop()
            if groups and groups[-1][0] == score:
                groups[-1][1].append((i, count))
                groups[-1][2] = (groups[-1][2] + count) % modulus
            else:
                groups.append([score, deque([(i, count)]), count])
    return {"sum": best, "count": ways}
