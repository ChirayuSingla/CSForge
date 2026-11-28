"""Original function-contract, evaluation-order and binding algorithms."""


def affine_order(a, b, c, d, x):
    def first(value):
        return a * value + b

    def second(value):
        return c * value + d

    return [first(second(x)), second(first(x))]


def copied_update(values, index, replacement):
    updated = list(values)
    updated[index] = replacement
    return {"original": values, "updated": updated}


def directional_fold(values, initial):
    def combine(left, right):
        return 2 * left + right

    left = right = initial
    for value in values:
        left = combine(left, value)
    for value in reversed(values):
        right = combine(value, right)
    return {"left": left, "right": right}


def predicate_partition(values, threshold):
    def accepts(value):
        return value < threshold

    passed, rejected = [], []
    for value in values:
        (passed if accepts(value) else rejected).append(value)
    return {"passed": passed, "rejected": rejected}


def bind_call(parameters, defaults, positional, keywords):
    if len(positional) > len(parameters):
        raise ValueError("too many positional")
    allowed = set(parameters)
    bound = dict(zip(parameters, positional))
    for name, value in keywords:
        if name not in allowed:
            raise ValueError("unknown argument")
        if name in bound:
            raise ValueError("duplicate argument")
        bound[name] = value
    for name in parameters:
        if name not in bound:
            if name not in defaults:
                raise ValueError("missing argument")
            bound[name] = defaults[name]
    return {"arguments": [bound[name] for name in parameters]}


def invocation_counts(definitions, root):
    from collections import deque

    reachable, stack = set(), [root]
    while stack:
        name = stack.pop()
        if name not in reachable:
            reachable.add(name)
            stack.extend(definitions[name])
    indegree = {name: 0 for name in reachable}
    for name in reachable:
        for child in definitions[name]:
            indegree[child] += 1
    pending = deque(name for name in reachable if indegree[name] == 0)
    counts = {name: 0 for name in reachable}
    counts[root] = 1
    while pending:
        name = pending.popleft()
        for child in definitions[name]:
            counts[child] += counts[name]
            indegree[child] -= 1
            if indegree[child] == 0:
                pending.append(child)
    return counts


def overload_choice(arguments, candidates):
    best, choices = None, []
    for candidate in candidates:
        if len(candidate["parameters"]) != len(arguments):
            continue
        cost = 0
        for actual, formal in zip(arguments, candidate["parameters"]):
            if actual == formal:
                continue
            if actual == "int" and formal == "real":
                cost += 1
            elif formal == "any":
                cost += 2
            else:
                break
        else:
            if best is None or cost < best:
                best, choices = cost, [candidate["id"]]
            elif cost == best:
                choices.append(candidate["id"])
    if best is None:
        return {"status": "no-match"}
    if len(choices) > 1:
        return {"status": "ambiguous", "candidates": sorted(choices), "cost": best}
    return {"status": "ok", "candidate": choices[0], "cost": best}


def bounded_memo(capacity, requests):
    from collections import OrderedDict

    cache, values, hits, misses = OrderedDict(), [], 0, 0
    for value in requests:
        if value in cache:
            hits += 1
            cache.move_to_end(value)
            result = cache[value]
        else:
            misses += 1
            result = value * value
            if capacity:
                cache[value] = result
                if len(cache) > capacity:
                    cache.popitem(last=False)
        values.append(result)
    return {"values": values, "hits": hits, "misses": misses, "cache": list(cache)}


def short_circuit(expression):
    probes = []

    def evaluate(node):
        operation, args = next(iter(node.items()))
        if operation == "probe":
            probes.append(args[0])
            return args[1]
        if operation == "not":
            return not evaluate(args)
        if operation == "and":
            return evaluate(args[0]) and evaluate(args[1])
        return evaluate(args[0]) or evaluate(args[1])

    return {"value": evaluate(expression), "probes": probes}


def affine_advance(matrix, offset, state, steps, modulus):
    size = len(state)
    transform = [[value % modulus for value in row] + [offset[index] % modulus] for index, row in enumerate(matrix)]
    transform.append([0] * size + [1])
    vector = [value % modulus for value in state] + [1]
    dimension = size + 1

    def multiply(left, right):
        return [
            [sum(left[i][k] * right[k][j] for k in range(dimension)) % modulus for j in range(dimension)]
            for i in range(dimension)
        ]

    while steps:
        if steps & 1:
            vector = [sum(row[index] * vector[index] for index in range(dimension)) % modulus for row in transform]
        steps //= 2
        if steps:
            transform = multiply(transform, transform)
    return vector[:size]


def capture_avoiding(expression, target, replacement):
    def free(node):
        if "var" in node:
            return {node["var"]}
        if "lambda" in node:
            name, body = node["lambda"]
            return free(body) - {name}
        left, right = node["call"]
        return free(left) | free(right)

    def names(node):
        if "var" in node:
            return {node["var"]}
        if "lambda" in node:
            name, body = node["lambda"]
            return {name} | names(body)
        left, right = node["call"]
        return names(left) | names(right)

    used = names(expression) | names(replacement) | {target}
    replacement_free = free(replacement)
    counter = 0

    def fresh():
        nonlocal counter
        while "v" + str(counter) in used:
            counter += 1
        result = "v" + str(counter)
        used.add(result)
        counter += 1
        return result

    def rename(node, old, new):
        if "var" in node:
            return {"var": new if node["var"] == old else node["var"]}
        if "lambda" in node:
            name, body = node["lambda"]
            return node if name == old else {"lambda": [name, rename(body, old, new)]}
        return {"call": [rename(child, old, new) for child in node["call"]]}

    def substitute(node):
        if "var" in node:
            return replacement if node["var"] == target else node
        if "call" in node:
            return {"call": [substitute(child) for child in node["call"]]}
        name, body = node["lambda"]
        if name == target or target not in free(body):
            return node
        if name in replacement_free:
            new = fresh()
            body, name = rename(body, name, new), new
        return {"lambda": [name, substitute(body)]}

    return substitute(expression)
