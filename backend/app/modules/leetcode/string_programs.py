"""Advanced exact string procedures, independently checked against enumeration."""


def distinct_substrings(text):
    states = [{"length": 0, "link": -1, "next": {}}]
    last = 0
    for char in text:
        current = len(states)
        states.append({"length": states[last]["length"] + 1, "link": 0, "next": {}})
        parent = last
        while parent >= 0 and char not in states[parent]["next"]:
            states[parent]["next"][char] = current
            parent = states[parent]["link"]
        if parent >= 0:
            target = states[parent]["next"][char]
            if states[parent]["length"] + 1 == states[target]["length"]:
                states[current]["link"] = target
            else:
                clone = len(states)
                states.append(
                    {
                        "length": states[parent]["length"] + 1,
                        "link": states[target]["link"],
                        "next": dict(states[target]["next"]),
                    }
                )
                while parent >= 0 and states[parent]["next"].get(char) == target:
                    states[parent]["next"][char] = clone
                    parent = states[parent]["link"]
                states[target]["link"] = states[current]["link"] = clone
        last = current
    return sum(state["length"] - states[state["link"]]["length"] for state in states[1:])


def minimum_rotation(text):
    n = len(text)
    if not n:
        return {"index": 0, "rotation": ""}
    doubled = text + text
    left, right, same = 0, 1, 0
    while left < n and right < n and same < n:
        a, b = doubled[left + same], doubled[right + same]
        if a == b:
            same += 1
            continue
        if a > b:
            left += same + 1
            if left == right:
                left += 1
        else:
            right += same + 1
            if right == left:
                right += 1
        same = 0
    start = min(left, right)
    return {"index": start, "rotation": doubled[start : start + n]}


def palindrome_coverage(text):
    n = len(text)
    odd, even = [0] * n, [0] * n
    left, right = 0, -1
    for center in range(n):
        radius = 1 if center > right else min(odd[left + right - center], right - center + 1)
        while center - radius >= 0 and center + radius < n and text[center - radius] == text[center + radius]:
            radius += 1
        odd[center] = radius
        if center + radius - 1 > right:
            left, right = center - radius + 1, center + radius - 1
    left, right = 0, -1
    for center in range(n):
        radius = 0 if center > right else min(even[left + right - center + 1], right - center + 1)
        while center - radius - 1 >= 0 and center + radius < n and text[center - radius - 1] == text[center + radius]:
            radius += 1
        even[center] = radius
        if center + radius - 1 > right:
            left, right = center - radius, center + radius - 1
    slope, offset = [0] * (n + 1), [0] * (n + 1)

    def add(a, b, m, c):
        if a <= b:
            slope[a] += m
            slope[b + 1] -= m
            offset[a] += c
            offset[b + 1] -= c

    for center in range(n):
        radius = odd[center]
        add(center - radius + 1, center, 1, radius - center)
        add(center + 1, center + radius - 1, -1, radius + center)
        radius = even[center]
        add(center - radius, center - 1, 1, radius - center + 1)
        add(center, center + radius - 1, -1, radius + center)
    result, m, c = [], 0, 0
    for index in range(n):
        m += slope[index]
        c += offset[index]
        result.append(m * index + c)
    return result
