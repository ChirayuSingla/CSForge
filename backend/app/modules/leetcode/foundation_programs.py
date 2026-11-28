"""Original reference algorithms for the first DSA contract practice pack.

These functions are embedded in console programs and executed only by the
isolated review/judge; authoring never runs them to manufacture expected tests.
"""


def split_duration(seconds):
    days, rest = divmod(seconds, 86400)
    hours, rest = divmod(rest, 3600)
    minutes, seconds = divmod(rest, 60)
    return [days, hours, minutes, seconds]


def overlap_length(left, right):
    return max(0, min(left[1], right[1]) - max(left[0], right[0]))


def classify_value(value, low, high):
    if value < low:
        return "below"
    if value > high:
        return "above"
    return "inside"


def check_digit(digits):
    return -sum(ord(char) - ord("0") for char in digits) % 10


def round_ratio(numerator, denominator):
    quotient, remainder = divmod(abs(numerator), denominator)
    magnitude = quotient + (2 * remainder >= denominator)
    return -magnitude if numerator < 0 else magnitude


def quoted_fields(text):
    fields, current = [], []
    state = "start"
    index = 0
    while index < len(text):
        char = text[index]
        if state == "quoted":
            if char == '"':
                if index + 1 < len(text) and text[index + 1] == '"':
                    current.append('"')
                    index += 1
                else:
                    state = "closed"
            else:
                current.append(char)
        elif char == ",":
            fields.append("".join(current))
            current = []
            state = "start"
        elif state == "closed":
            raise ValueError("invalid fields")
        elif char == '"':
            if state != "start":
                raise ValueError("invalid fields")
            state = "quoted"
        else:
            current.append(char)
            state = "plain"
        index += 1
    if state == "quoted":
        raise ValueError("invalid fields")
    fields.append("".join(current))
    return fields


def bounded_decode(encoded, limit):
    out = []
    size = index = 0
    while index < len(encoded):
        start = index
        while index < len(encoded) and "0" <= encoded[index] <= "9":
            index += 1
        if start == index or encoded[start] == "0" or index >= len(encoded) or encoded[index] != ":":
            raise ValueError("invalid encoding")
        count = int(encoded[start:index])
        index += 1
        if index >= len(encoded) or not "a" <= encoded[index] <= "z":
            raise ValueError("invalid encoding")
        if size + count > limit:
            raise ValueError("output limit")
        out.append(encoded[index] * count)
        size += count
        index += 1
    return "".join(out)


def apply_ledger(opening, events):
    balance = opening
    accepted = []
    for operation, amount in events:
        if operation == "credit":
            balance += amount
            accepted.append(True)
        elif amount <= balance:
            balance -= amount
            accepted.append(True)
        else:
            accepted.append(False)
    return {"balance": balance, "accepted": accepted}


def reshape(rows, columns, values):
    if rows * columns != len(values):
        raise ValueError("shape mismatch")
    return [values[index * columns : (index + 1) * columns] for index in range(rows)]


def expression_value(expression):
    import re

    tokens = []
    pattern = re.compile(r"[0-9]+|//|[()+*\-]")
    position = 0
    while position < len(expression):
        if expression[position].isspace():
            position += 1
            continue
        match = pattern.match(expression, position)
        if not match:
            raise ValueError("invalid expression")
        tokens.append(match.group())
        position += len(match.group())
    index = 0

    def atom():
        nonlocal index
        if index >= len(tokens):
            raise ValueError("invalid expression")
        token = tokens[index]
        index += 1
        if token in ("+", "-"):
            value = atom()
            return value if token == "+" else -value
        if token == "(":
            value = add()
            if index >= len(tokens) or tokens[index] != ")":
                raise ValueError("invalid expression")
            index += 1
            return value
        if token.isdigit():
            return int(token)
        raise ValueError("invalid expression")

    def multiply():
        nonlocal index
        value = atom()
        while index < len(tokens) and tokens[index] in ("*", "//"):
            operation = tokens[index]
            index += 1
            right = atom()
            if operation == "*":
                value *= right
            else:
                if right == 0:
                    raise ValueError("division by zero")
                magnitude = abs(value) // abs(right)
                value = -magnitude if (value < 0) != (right < 0) else magnitude
        return value

    def add():
        nonlocal index
        value = multiply()
        while index < len(tokens) and tokens[index] in ("+", "-"):
            operation = tokens[index]
            index += 1
            right = multiply()
            value = value + right if operation == "+" else value - right
        return value

    value = add()
    if index != len(tokens):
        raise ValueError("invalid expression")
    return {"value": value}


def assembly_run(program, budget):
    registers = {"a": 0, "b": 0}
    output = []
    pc = steps = 0
    while 0 <= pc < len(program) and steps < budget:
        instruction = program[pc]
        operation, register = instruction[:2]
        next_pc = pc + 1
        if operation == "set":
            registers[register] = instruction[2]
        elif operation == "add":
            registers[register] += instruction[2]
        elif operation == "jnz":
            if registers[register] != 0:
                next_pc = pc + instruction[2]
        else:
            output.append(registers[register])
        pc = next_pc
        steps += 1
    return {
        "registers": registers,
        "output": output,
        "steps": steps,
        "status": "halted" if not 0 <= pc < len(program) else "budget-exhausted",
    }


def repeated_character(encoded, index):
    cap = index + 1
    position = 0

    def sequence():
        nonlocal position
        parts, size = [], 0
        while position < len(encoded) and encoded[position] != "]":
            if "a" <= encoded[position] <= "z":
                node = (1, encoded[position], 1)
                position += 1
            else:
                start = position
                while encoded[position].isdigit():
                    position += 1
                count = int(encoded[start:position])
                position += 1  # opening bracket; the contract guarantees valid grammar
                children, child_size = sequence()
                position += 1
                node = (count, children, min(cap, count * child_size))
            parts.append(node)
            size = min(cap, size + node[2])
        return parts, size

    parts, size = sequence()
    if index >= size:
        return None
    while True:
        for count, payload, length in parts:
            if index >= length:
                index -= length
                continue
            if isinstance(payload, str):
                return payload
            child_length = min(cap, sum(node[2] for node in payload))
            index %= child_length
            parts = payload
            break


def transaction_log(events):
    state, journals, reads, errors = {}, [], [], []
    for index, event in enumerate(events):
        operation = event[0]
        if operation == "begin":
            journals.append({})
        elif operation == "get":
            reads.append(state.get(event[1]))
        elif operation in ("set", "unset"):
            name = event[1]
            if journals and name not in journals[-1]:
                journals[-1][name] = state.get(name)
            if operation == "set":
                state[name] = event[2]
            else:
                state.pop(name, None)
        elif not journals:
            errors.append(index)
        elif operation == "rollback":
            for name, previous in journals.pop().items():
                if previous is None:
                    state.pop(name, None)
                else:
                    state[name] = previous
        else:
            child = journals.pop()
            if journals:
                for name, previous in child.items():
                    journals[-1].setdefault(name, previous)
    return {"state": state, "reads": reads, "errors": errors, "depth": len(journals)}


def dataflow_value(nodes, output):
    definitions = {node["id"]: node for node in nodes}
    active, memo = set(), {}

    def evaluate(name):
        if name in memo:
            return memo[name]
        if name in active:
            raise ValueError("cycle")
        if name not in definitions:
            raise ValueError("missing input")
        active.add(name)
        node = definitions[name]
        if node["op"] == "const":
            value = node["value"]
        else:
            left, right = (evaluate(item) for item in node["args"])
            if node["op"] == "add":
                value = left + right
            elif node["op"] == "sub":
                value = left - right
            else:
                value = left * right
        active.remove(name)
        memo[name] = value
        return value

    return {"value": evaluate(output)}
