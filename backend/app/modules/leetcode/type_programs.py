"""Exact representation algorithms and typed-runtime reference procedures."""


def signed_decode(width, bits):
    return bits - (1 << width) if bits & (1 << (width - 1)) else bits


def little_endian(bytes):
    return sum(value << (8 * index) for index, value in enumerate(bytes))


def decimal_cents(text):
    negative = text.startswith("-")
    digits = text[1:] if text[:1] in ("+", "-") else text
    whole, fraction = digits.split(".")
    value = int(whole) * 100 + int(fraction)
    return -value if negative else value


def minimum_width(value):
    return max(1, value.bit_length())


def checked_add(width, left, right):
    low, high = -(1 << (width - 1)), (1 << (width - 1)) - 1
    if (right > 0 and left > high - right) or (right < 0 and left < low - right):
        return {"overflow": True, "result": None}
    return {"overflow": False, "result": left + right}


def typed_distinct(values):
    kinds = {"boolean": set(), "integer": set(), "string": set(), "null": set()}
    for value in values:
        kind = (
            "null"
            if value is None
            else "boolean"
            if type(value) is bool
            else "integer"
            if type(value) is int
            else "string"
        )
        kinds[kind].add(value)
    counts = {kind: len(items) for kind, items in kinds.items()}
    return {"distinct": sum(counts.values()), "kinds": counts}


def negative_radix(value, base):
    if value == 0:
        return "0"
    digits = []
    while value:
        value, remainder = divmod(value, base)
        if remainder < 0:
            value += 1
            remainder -= base
        digits.append(str(remainder))
    return "".join(reversed(digits))


def aligned_layout(fields):
    cursor, maximum, offsets = 0, 1, []
    for size, alignment in fields:
        maximum = max(maximum, alignment)
        cursor = (cursor + alignment - 1) // alignment * alignment
        offsets.append(cursor)
        cursor += size
    total = (cursor + maximum - 1) // maximum * maximum
    return {"offsets": offsets, "size": total, "alignment": maximum}


def binary32_ratio(numerator, denominator):
    sign = 0x80000000 if numerator.startswith("-") else 0
    n, d = abs(int(numerator)), int(denominator)
    if n == 0:
        return f"{sign:08x}"

    def nearest_even(a, b):
        quotient, remainder = divmod(a, b)
        return quotient + (2 * remainder > b or (2 * remainder == b and quotient % 2 == 1))

    exponent = n.bit_length() - d.bit_length()
    if (exponent >= 0 and n < (d << exponent)) or (exponent < 0 and (n << -exponent) < d):
        exponent -= 1
    if exponent > 127:
        return f"{sign | 0x7F800000:08x}"
    if exponent < -126:
        fraction = nearest_even(n << 149, d)
        return f"{sign | fraction:08x}"
    shift = 23 - exponent
    significand = nearest_even(n << shift, d) if shift >= 0 else nearest_even(n, d << -shift)
    if significand == 1 << 24:
        significand >>= 1
        exponent += 1
    bits = 0x7F800000 if exponent > 127 else ((exponent + 127) << 23) | (significand - (1 << 23))
    return f"{sign | bits:08x}"


def constrained_rank(width, low, high, one, zero, k):
    from functools import lru_cache

    @lru_cache(None)
    def count(position, tight_low, tight_high, previous):
        if position == width:
            return 1
        shift = width - position - 1
        lower = (low >> shift) & 1 if tight_low else 0
        upper = (high >> shift) & 1 if tight_high else 1
        total = 0
        for bit in range(lower, upper + 1):
            if (bit == 0 and (one >> shift) & 1) or (bit == 1 and ((zero >> shift) & 1 or previous)):
                continue
            total += count(position + 1, tight_low and bit == lower, tight_high and bit == upper, bit)
        return total

    if k > count(0, True, True, 0):
        return None
    value, previous, tight_low, tight_high = 0, 0, True, True
    for position in range(width):
        shift = width - position - 1
        lower = (low >> shift) & 1 if tight_low else 0
        upper = (high >> shift) & 1 if tight_high else 1
        for bit in range(lower, upper + 1):
            if (bit == 0 and (one >> shift) & 1) or (bit == 1 and ((zero >> shift) & 1 or previous)):
                continue
            next_low, next_high = tight_low and bit == lower, tight_high and bit == upper
            size = count(position + 1, next_low, next_high, bit)
            if k > size:
                k -= size
            else:
                value = (value << 1) | bit
                previous, tight_low, tight_high = bit, next_low, next_high
                break
    return value


def constrained_additions(width, x_max, y_max, target, x_one=0, x_zero=0, y_one=0, y_zero=0):
    states = {(0, 0, 0): 1}
    for position in range(width):
        following = {}
        xb_max, yb_max = (x_max >> position) & 1, (y_max >> position) & 1
        for (carry, compare_x, compare_y), count in states.items():
            for x in (0, 1):
                if (not x and (x_one >> position) & 1) or (x and (x_zero >> position) & 1):
                    continue
                for y in (0, 1):
                    if (not y and (y_one >> position) & 1) or (y and (y_zero >> position) & 1):
                        continue
                    total = x + y + carry
                    if total % 2 != (target >> position) & 1:
                        continue
                    cx = compare_x if x == xb_max else (1 if x > xb_max else -1)
                    cy = compare_y if y == yb_max else (1 if y > yb_max else -1)
                    key = total // 2, cx, cy
                    following[key] = following.get(key, 0) + count
        states = following
    return sum(count for (carry, cx, cy), count in states.items() if carry == target >> width and cx <= 0 and cy <= 0)


def typed_closures(expression):
    steps = 0

    def evaluate(node, environment):
        nonlocal steps
        steps += 1
        if steps > 500:
            raise ValueError("step budget")
        operation, args = next(iter(node.items()))
        if operation in ("int", "bool"):
            return args
        if operation == "var":
            if args not in environment:
                raise ValueError("unbound name")
            return environment[args]
        if operation == "let":
            name, value, body = args
            bound = dict(environment)
            bound[name] = evaluate(value, environment)
            return evaluate(body, bound)
        if operation == "lambda":
            name, body = args
            return name, body, dict(environment)
        if operation == "call":
            function = evaluate(args[0], environment)
            if not isinstance(function, tuple):
                raise ValueError("not callable")
            name, body, captured = function
            bound = dict(captured)
            bound[name] = evaluate(args[1], environment)
            return evaluate(body, bound)
        if operation == "if":
            condition = evaluate(args[0], environment)
            if type(condition) is not bool:
                raise ValueError("expected boolean")
            return evaluate(args[1] if condition else args[2], environment)
        left, right = evaluate(args[0], environment), evaluate(args[1], environment)
        if type(left) is not int or type(right) is not int:
            raise ValueError("expected integer")
        return left + right if operation == "add" else left < right

    result = evaluate(expression, {})
    if isinstance(result, tuple):
        raise ValueError("non-scalar result")
    return {"value": result}


def binary32_exact_sum(values):
    total = 0
    for encoded in values:
        bits = int(encoded, 16)
        sign = -1 if bits >> 31 else 1
        exponent = (bits >> 23) & 255
        fraction = bits & 0x7FFFFF
        significand = fraction if exponent == 0 else (1 << 23) | fraction
        shift = 0 if exponent == 0 else exponent - 1
        total += sign * (significand << shift)
    return binary32_ratio(str(total), str(1 << 149))
