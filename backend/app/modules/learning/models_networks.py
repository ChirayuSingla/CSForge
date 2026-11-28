"""Deterministic protocol models. No network connection is opened."""

import ipaddress
import math


def encapsulated_sizes(payload, headers):
    total = payload
    trace = []
    for layer, size in headers:
        total += size
        trace.append({"layer": layer, "bytes": total})
    return trace


def subnet_bounds(address, prefix):
    network = ipaddress.ip_network(address + "/" + str(prefix), strict=False)
    return {
        "network": str(network),
        "first": str(network.network_address),
        "last": str(network[-1]),
        "addresses": network.num_addresses,
    }


def learning_switch(ports, events):
    table = {}
    output = []
    for incoming, source, destination in events:
        table[source] = incoming
        if destination in table:
            outgoing = [table[destination]] if table[destination] != incoming else []
        else:
            outgoing = [port for port in ports if port != incoming]
        output.append(outgoing)
    return {"forwarded": output, "table": table}


def dns_cache(records, requests):
    cache = {}
    output = []
    for now, name in requests:
        if name in cache and now < cache[name][1]:
            value = cache[name][0]
            hit = True
        else:
            value, ttl = records[name]
            cache[name] = (value, now + ttl)
            hit = False
        output.append({"value": value, "hit": hit})
    return output


def transport_messages(mode, chunks):
    if mode == "datagram":
        return {"messages": chunks, "pending": ""}
    if mode != "stream":
        raise ValueError("unknown transport mode")
    parts = "".join(chunks).split("\n")
    return {"messages": parts[:-1], "pending": parts[-1]}


def longest_prefix(routes, addresses):
    table = [(ipaddress.ip_network(prefix, strict=False), hop) for prefix, hop in routes]
    result = []
    for text in addresses:
        address = ipaddress.ip_address(text)
        best = -1
        hop = None
        for network, candidate in table:
            if address.version == network.version and address in network and network.prefixlen > best:
                best = network.prefixlen
                hop = candidate
        result.append(hop)
    return result


def aimd_rounds(initial, rounds):
    window = initial
    trace = []
    for event in rounds:
        if event == "success":
            window += 1
        elif event == "loss":
            window = max(1, window // 2)
        else:
            raise ValueError("unknown round")
        trace.append(window)
    return {"window": window, "trace": trace}


def length_frames(chunks, max_length=1000):
    buffer = bytes(value for chunk in chunks for value in chunk)
    cursor = 0
    frames = []
    while len(buffer) - cursor >= 2:
        length = int.from_bytes(buffer[cursor : cursor + 2], "big")
        if length > max_length:
            raise ValueError("frame too large")
        if len(buffer) - cursor < 2 + length:
            break
        frames.append(list(buffer[cursor + 2 : cursor + 2 + length]))
        cursor += 2 + length
    return {"frames": frames, "pending": list(buffer[cursor:])}


def stream_delivery(frames, transport):
    ordered = sorted(frames, key=lambda row: row[0])
    accepted = []
    if transport == "tcp":
        expected = 0
        for frame in ordered:
            if frame[0] != expected:
                break
            accepted.append(frame)
            expected += 1
    elif transport == "quic":
        accepted = ordered
    else:
        raise ValueError("unknown transport")
    streams = {}
    for _, stream, offset, text in accepted:
        streams.setdefault(str(stream), {})[offset] = text
    output = {}
    for stream, pieces in streams.items():
        offset = 0
        parts = []
        while offset in pieces:
            text = pieces[offset]
            parts.append(text)
            offset += len(text)
        if parts:
            output[stream] = "".join(parts)
    return output


def certificate_policy(hostname, names, chain_valid, not_before, not_after, now):
    errors = []
    if not chain_valid:
        errors.append("untrusted-chain")
    if not not_before <= now <= not_after:
        errors.append("outside-validity")
    if hostname.lower() not in {name.lower() for name in names}:
        errors.append("hostname-mismatch")
    return {"accepted": not errors, "errors": errors}


def round_robin(servers, healthy, requests):
    available = [name for name in servers if healthy.get(name, False)]
    return [available[index % len(available)] if available else None for index in range(requests)]


def network_metrics(samples, bytes_transferred, elapsed_ms):
    if elapsed_ms <= 0:
        raise ValueError("elapsed time must be positive")
    ordered = sorted(samples)
    jitter = (
        sum(abs(samples[i] - samples[i - 1]) for i in range(1, len(samples))) / (len(samples) - 1)
        if len(samples) > 1
        else 0
    )
    return {
        "p95": ordered[math.ceil(0.95 * len(ordered)) - 1] if ordered else None,
        "mean": sum(samples) / len(samples) if samples else None,
        "mean_absolute_successive_difference": jitter,
        "bytes_per_second": bytes_transferred * 1000 / elapsed_ms,
    }


def tenant_forwarding(tenants, endpoints, packets):
    result = []
    for tenant, destination in packets:
        vni = tenants.get(tenant)
        result.append(endpoints.get(str(vni), {}).get(destination) if vni is not None else None)
    return result


def send_allowance(congestion_window, receive_window, in_flight):
    limit = min(congestion_window, receive_window)
    return {"window": limit, "allowed": max(0, limit - in_flight)}


def idempotent_credits(events):
    records = {}
    balance = 0
    replies = []
    for key, amount in events:
        if key in records:
            replies.append("replayed" if records[key] == amount else "conflict")
        else:
            records[key] = amount
            balance += amount
            replies.append("applied")
    return {"balance": balance, "replies": replies}


def mtu_analysis(path_mtus, packet_sizes):
    mtu = min(path_mtus)
    return {"path_mtu": mtu, "oversized": [i for i, size in enumerate(packet_sizes) if size > mtu]}
