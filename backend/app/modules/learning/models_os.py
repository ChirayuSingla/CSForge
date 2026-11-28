"""Small deterministic OS models; none claim to implement a host kernel."""

from collections import Counter, OrderedDict, deque


def process_memory(operations):
    memory = {0: {}}
    output = []
    for operation in operations:
        kind, pid, *args = operation
        if kind == "fork":
            memory[args[0]] = dict(memory[pid])
        elif kind == "write":
            memory[pid][args[0]] = args[1]
        elif kind == "read":
            output.append(memory[pid].get(args[0], 0))
        else:
            raise ValueError("unknown operation")
    return output


def scheduling(bursts, policy="fcfs", quantum=1):
    if any(b < 0 for b in bursts) or quantum < 1:
        raise ValueError("invalid burst or quantum")
    n = len(bursts)
    finish = [0] * n
    clock = 0
    if policy in ("fcfs", "sjf"):
        order = range(n) if policy == "fcfs" else sorted(range(n), key=lambda i: (bursts[i], i))
        for i in order:
            clock += bursts[i]
            finish[i] = clock
    elif policy == "rr":
        remaining = list(bursts)
        ready = deque(i for i, b in enumerate(bursts) if b)
        while ready:
            i = ready.popleft()
            run = min(quantum, remaining[i])
            remaining[i] -= run
            clock += run
            if remaining[i]:
                ready.append(i)
            else:
                finish[i] = clock
    else:
        raise ValueError("unknown policy")
    return {"completion": finish, "waiting": [finish[i] - bursts[i] for i in range(n)]}


def privileged_calls(events):
    mode = "user"
    log = []
    for event in events:
        if event == "syscall":
            mode = "kernel"
            log.append("trap")
        elif event == "return":
            mode = "user"
            log.append("resume")
        elif event == "device":
            log.append("allowed" if mode == "kernel" else "denied")
        else:
            raise ValueError("unknown event")
    return log


def bounded_pipe(capacity, events):
    if capacity < 1:
        raise ValueError("capacity must be positive")
    queue = deque()
    log = []
    for event in events:
        if event[0] == "write":
            if len(queue) == capacity:
                log.append("blocked")
            else:
                queue.append(event[1])
                log.append("written")
        elif event[0] == "read":
            log.append(queue.popleft() if queue else "blocked")
        else:
            raise ValueError("unknown pipe operation")
    return {"events": log, "buffer": list(queue)}


def critical_section(events):
    owner = None
    counter = 0
    log = []
    for action, thread in events:
        if action == "acquire":
            if owner is None:
                owner = thread
                log.append("acquired")
            else:
                log.append("blocked")
        elif action == "increment":
            if owner != thread:
                log.append("denied")
            else:
                counter += 1
                log.append("incremented")
        elif action == "release":
            if owner != thread:
                log.append("denied")
            else:
                owner = None
                log.append("released")
        else:
            raise ValueError("unknown lock operation")
    return {"counter": counter, "owner": owner, "events": log}


def wait_cycle(vertices, edges):
    graph = [[] for _ in range(vertices)]
    degree = [0] * vertices
    for u, v in edges:
        graph[u].append(v)
        degree[v] += 1
    ready = deque(i for i in range(vertices) if degree[i] == 0)
    removed = 0
    while ready:
        u = ready.popleft()
        removed += 1
        for v in graph[u]:
            degree[v] -= 1
            if degree[v] == 0:
                ready.append(v)
    return removed != vertices


def translate_addresses(page_size, page_table, addresses):
    if page_size < 1:
        raise ValueError("page size must be positive")
    result = []
    for address in addresses:
        page, offset = divmod(address, page_size)
        frame = page_table.get(str(page))
        result.append("fault" if frame is None else frame * page_size + offset)
    return result


def page_replacement(frames, pages, policy="fifo"):
    if frames < 1 or policy not in ("fifo", "lru"):
        raise ValueError("invalid cache policy")
    resident = OrderedDict()
    faults = 0
    trace = []
    for page in pages:
        if page not in resident:
            faults += 1
            if len(resident) == frames:
                resident.popitem(last=False)
            resident[page] = True
        elif policy == "lru":
            resident.move_to_end(page)
        trace.append(list(resident))
    return {"faults": faults, "resident": list(resident), "trace": trace}


def file_links(events):
    names = {}
    links = {}
    next_inode = 0
    for event in events:
        if event[0] == "create":
            if event[1] in names:
                raise ValueError("name exists")
            names[event[1]] = next_inode
            links[next_inode] = 1
            next_inode += 1
        elif event[0] == "link":
            if event[2] in names:
                raise ValueError("name exists")
            inode = names[event[1]]
            names[event[2]] = inode
            links[inode] += 1
        elif event[0] == "unlink":
            inode = names.pop(event[1])
            links[inode] -= 1
        else:
            raise ValueError("unknown filesystem operation")
    return {"names": names, "live_inodes": sum(count > 0 for count in links.values())}


def disk_seek(head, requests, policy="fcfs"):
    if policy not in ("fcfs", "sstf"):
        raise ValueError("unknown policy")
    if policy == "fcfs":
        distance = 0
        for track in requests:
            distance += abs(track - head)
            head = track
        return {"distance": distance, "order": requests}
    pending = list(enumerate(requests))
    order = []
    distance = 0
    while pending:
        index = (
            0
            if policy == "fcfs"
            else min(range(len(pending)), key=lambda i: (abs(pending[i][1] - head), pending[i][0]))
        )
        _, track = pending.pop(index)
        distance += abs(track - head)
        head = track
        order.append(track)
    return {"distance": distance, "order": order}


def compare_exchange(initial, operations):
    value = initial
    accepted = []
    for expected, replacement in operations:
        success = value == expected
        accepted.append(success)
        if success:
            value = replacement
    return {"value": value, "success": accepted}


def first_fit(capacity, events):
    holes = [(0, capacity)]
    allocated = {}
    log = []
    for event in events:
        if event[0] == "allocate":
            _, name, size = event
            if size < 1 or name in allocated:
                raise ValueError("invalid allocation")
            index = next((i for i, (_, length) in enumerate(holes) if length >= size), None)
            if index is None:
                log.append(-1)
                continue
            start, length = holes[index]
            allocated[name] = (start, size)
            log.append(start)
            holes[index : index + 1] = [(start + size, length - size)] if length > size else []
        elif event[0] == "free":
            holes.append(allocated.pop(event[1]))
            holes.sort()
            merged = []
            for start, length in holes:
                if merged and merged[-1][0] + merged[-1][1] == start:
                    merged[-1] = (merged[-1][0], merged[-1][1] + length)
                else:
                    merged.append((start, length))
            holes = merged
            log.append("freed")
        else:
            raise ValueError("unknown allocation event")
    return {
        "addresses": {name: pair[0] for name, pair in allocated.items()},
        "free": sum(length for _, length in holes),
        "largest": max((length for _, length in holes), default=0),
        "events": log,
    }


def kernel_service_cost(services, architecture="monolithic", base=2, switch=3):
    if architecture not in ("monolithic", "microkernel"):
        raise ValueError("unknown architecture")
    transitions = 2 if services else 0
    if architecture == "microkernel":
        transitions += 2 * services
    return {"transitions": transitions, "model_cost": services * base + transitions * switch}


def numa_cost(placements, requests, local_cost=1, remote_cost=4):
    costs = []
    for cpu_node, page in requests:
        costs.append(local_cost if placements[str(page)] == cpu_node else remote_cost)
    return {"costs": costs, "total": sum(costs)}


def resource_quota(limits, requests):
    usage = {name: 0 for name in limits}
    accepted = []
    for resource, amount in requests:
        allowed = amount >= 0 and resource in limits and usage[resource] + amount <= limits[resource]
        accepted.append(allowed)
        if allowed:
            usage[resource] += amount
    return {"usage": usage, "accepted": accepted}


def latency_trace(spans):
    by_kind = Counter()
    total = 0
    for kind, start, end in spans:
        if end < start:
            raise ValueError("negative span")
        duration = end - start
        by_kind[kind] += duration
        total += duration
    return {
        "durations": dict(by_kind),
        "summed_duration": total,
        "largest_component": min(by_kind, key=lambda k: (-by_kind[k], k)) if by_kind else None,
    }
