"""Distinct recursion exercises: call frames, trees, memoization and search."""


def call_frame_trace(values):
    trace = []

    def visit(index):
        trace.append(["enter", index])
        result = 0 if index == len(values) else values[index] + visit(index + 1)
        trace.append(["return", index, result])
        return result

    return {"result": visit(0), "trace": trace}


def balanced_leaf_depths(size):
    depths = []

    def split(length, depth):
        if length == 1:
            depths.append(depth)
        else:
            left = length // 2
            split(left, depth + 1)
            split(length - left, depth + 1)

    split(size, 0)
    return depths


def nested_depth(value):
    if type(value) is int:
        return 0
    return 1 + max((nested_depth(child) for child in value), default=0)


def hanoi_moves(disks):
    moves = []

    def transfer(count, source, target, spare):
        if count:
            transfer(count - 1, source, spare, target)
            moves.append([source, target])
            transfer(count - 1, spare, target, source)

    transfer(disks, "A", "C", "B")
    return moves


def obstacle_paths(grid):
    from functools import lru_cache

    rows, columns = len(grid), len(grid[0])

    @lru_cache(None)
    def count(row, column):
        if row >= rows or column >= columns or grid[row][column]:
            return 0
        if row == rows - 1 and column == columns - 1:
            return 1
        return count(row + 1, column) + count(row, column + 1)

    return count(0, 0)


def unique_subsets(values):
    ordered, result, chosen = sorted(values), [], []

    def search(start):
        result.append(list(chosen))
        for index in range(start, len(ordered)):
            if index > start and ordered[index] == ordered[index - 1]:
                continue
            chosen.append(ordered[index])
            search(index + 1)
            chosen.pop()

    search(0)
    return result


def balanced_parentheses(pairs):
    result, prefix = [], []

    def search(opened, closed):
        if closed == pairs:
            result.append("".join(prefix))
            return
        if opened < pairs:
            prefix.append("(")
            search(opened + 1, closed)
            prefix.pop()
        if closed < opened:
            prefix.append(")")
            search(opened, closed + 1)
            prefix.pop()

    search(0, 0)
    return result
