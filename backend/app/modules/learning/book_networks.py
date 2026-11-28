"""Network chapters: contracts, state traces, worked cases and executable models."""

from . import models_networks as m
from .chapter import Model, chapter

REF = [{"title": "IETF: Internet protocol specifications", "url": "https://www.rfc-editor.org/standards"}]
TCP = {"title": "RFC 9293: TCP specification", "url": "https://www.rfc-editor.org/rfc/rfc9293.html"}
HTTP = {"title": "RFC 9110: HTTP semantics", "url": "https://www.rfc-editor.org/rfc/rfc9110.html"}
QUIC = {"title": "RFC 9000: QUIC transport", "url": "https://www.rfc-editor.org/rfc/rfc9000.html"}
IP = {"title": "RFC 8200: IPv6 specification", "url": "https://www.rfc-editor.org/rfc/rfc8200.html"}


def spec(
    fn,
    contract,
    cases,
    steps,
    time,
    space,
    derivation,
    size="n is the number of input events; B denotes the total input bytes or characters and r the number of configured rules.",
):
    return Model(
        fn,
        contract,
        cases,
        steps,
        time,
        space,
        size,
        derivation,
        "These bounds describe the supplied offline deterministic model, including materialized output. Event contents and early exits affect exact counts. They are not measurements of a live network, operating-system socket, cryptographic implementation or device.",
        "Inputs obey the stated finite bounds. Dictionary access uses expected constant-time hashing. IP addresses have a fixed maximum width of 128 bits. No network I/O, timing probe or certificate signature verification occurs in these programs.",
    )


def lessons():
    out = []

    def add(topic, title, tier, sections, model, core, error, refs=None):
        out.append(chapter(topic, title, tier, sections, model, refs or REF, core, error))

    add(
        "networks-network-models",
        "Layers, encapsulation and packet size",
        "beginner",
        [
            "A layered network model groups related responsibilities and defines interfaces between them. Application data can be carried by a transport segment, inside an IP packet, inside a link-layer frame. Encapsulation adds protocol control information around an upper-layer payload; a conceptual layer is not necessarily one physical machine or software process.",
            "Separating responsibilities lets applications evolve without implementing routing and link access themselves. It also helps diagnosis: a successful link connection does not prove that DNS resolution or an application request works. Layer boundaries provide questions to test, rather than a guarantee that a failure belongs to exactly one isolated box.",
            "The size model starts with payload bytes and adds explicitly listed headers from the inside outward. A ten-byte payload with 20-byte transport and 20-byte network headers becomes 50 bytes before link framing. The exercise omits trailers, padding, options, segmentation and encryption overhead unless they are supplied as explicit accounting entries.",
            "Use encapsulation accounting when estimating packet budgets and explaining where endpoint metadata is carried. Real protocol formats impose alignment, minimum sizes and optional fields. The OSI model and the Internet stack group responsibilities differently; neither should be interpreted as a demand for seven separate header objects in every packet.",
            "Layering improves modularity but can duplicate work or hide information useful for optimization. Cross-layer tuning may improve performance while coupling implementations. Header overhead is proportionally large for tiny payloads; combining messages reduces relative overhead but can increase waiting, buffering or failure impact.",
            "A packet capture shows concrete bytes at a selected observation point; an abstract stack diagram shows responsibilities. Tunnels add another encapsulation boundary, while offloads can change which packets a host capture appears to observe. Compare the capture location and offload settings before interpreting apparent sizes as wire-level measurements.",
            "Do not add headers in the wrong accounting direction or confuse payload length with total frame length. Ethernet framing can include fields, padding and trailers omitted by a simple header-only example. A protocol label alone does not establish a fixed size when options or variable-length fields are possible.",
            "MTU planning, VPN deployment and telemetry pipelines depend on knowing which bytes are counted. An application-byte rate differs from an IP-byte or link-byte rate. State the measurement boundary before comparing overhead fractions, and account separately for retransmissions if they are part of the observed traffic.",
            "Draw the containment relationship, identify the service each layer offers, and calculate sizes from explicit assumptions. Explain why a layered diagram cannot prove end-to-end delivery and why a packet observed before hardware segmentation may differ from packets transmitted on the wire.",
        ],
        spec(
            m.encapsulated_sizes,
            "Read JSON payload (0..1000000 bytes) and headers (at most 20 [layer_name,nonnegative_size] entries), listed from inner to outer. Return one object per added header with layer and cumulative bytes. This is explicit byte accounting; unlisted trailers, padding, options and segmentation are excluded.",
            [
                (
                    {"payload": 10, "headers": [["tcp", 20], ["ip", 20], ["ethernet", 14]]},
                    [{"layer": "tcp", "bytes": 30}, {"layer": "ip", "bytes": 50}, {"layer": "ethernet", "bytes": 64}],
                ),
                ({"payload": 0, "headers": [["ip", 40]]}, [{"layer": "ip", "bytes": 40}]),
                ({"payload": 5, "headers": []}, []),
            ],
            [
                [
                    "Begin with ten application payload bytes.",
                    "Add 20 transport and 20 network bytes, obtaining 30 then 50.",
                    "Add the stipulated 14-byte link header to obtain 64 accounted bytes.",
                ],
                [
                    "The initial payload has zero bytes.",
                    "Add the single supplied 40-byte header.",
                    "Emit one trace entry with cumulative size 40.",
                ],
            ],
            "O(h) additions for h supplied headers",
            "O(h) returned size trace",
            [
                "Each header contributes one addition to the running byte total.",
                "Appending its layer and total produces one fixed-size trace row.",
                "The h input entries therefore yield linear work and linear output storage.",
            ],
        ),
        "Encapsulation carries an upper-layer payload within lower-layer protocol information.",
        "Every network packet must contain exactly seven fixed-size headers.",
    )
    add(
        "networks-ip-addressing",
        "CIDR prefixes, IPv4 and IPv6 address ranges",
        "beginner",
        [
            "An IP address identifies an interface-level address within a routing context. A CIDR prefix combines leading network bits with a prefix length. IPv4 uses 32 address bits and IPv6 uses 128; the remaining bits identify addresses within that prefix. A prefix describes a range, not an automatic statement about which addresses are assigned or reachable.",
            "Hierarchical prefixes let routers summarize many addresses with one forwarding entry. Subnetting partitions an address block into smaller aligned ranges, balancing routing structure and allocation needs. Decimal octets and compressed hexadecimal are human-readable forms; prefix membership is determined by bits rather than textual similarity.",
            "The executable model masks host bits to find the containing network, then calculates its first address, last address and total address count. A /p prefix in an address family of width w contains $2^{w-p}$ addresses. The final IPv6 address is merely the range end: IPv6 does not give it IPv4-style broadcast semantics.",
            "Use range calculations for address plans, access-list review and route membership tests. Count usable endpoints only after applying the relevant subnet and link rules. The familiar IPv4 practice of subtracting two addresses does not apply universally, including /31 point-to-point behavior and /32 host routes.",
            "Larger subnets aggregate more addresses but may create a broader administrative or failure domain depending on the link design. IPv6’s larger space changes allocation practice, yet does not eliminate routing policy, discovery or security requirements. A globally formatted address is not proof that a route exists to it.",
            "Address aggregation reduces routing entries when ranges are aligned and share policy. NAT translates addresses or ports and is a different function from subnetting. Neighbor discovery resolves local-link reachability, while a route selects the next hop; changing one mechanism does not automatically correct the others.",
            "Do not compare address strings lexicographically to determine subnet membership. Prefix lengths must be valid for the address family. Distinguish the total number of addresses from a host-allocation policy, and avoid calling the last IPv6 address a broadcast address.",
            "Cloud network plans, firewall rules and dual-stack services need explicit family and prefix handling. Tests should include host prefixes, nonzero host bits and an IPv6 compressed representation. Preserving the same textual spelling is less useful than producing a canonical address and correct range.",
            "Convert the prefix length into network and host bits, derive the range size, and explain masking with a concrete address. Compare /24, /31 and /32 IPv4 cases and a /126 IPv6 block. State separately which addresses an operational network would assign.",
        ],
        spec(
            m.subnet_bounds,
            "Read JSON address (valid IPv4 or IPv6 text without /suffix) and prefix (0..32 for IPv4 or 0..128 for IPv6). Mask host bits and return network in canonical CIDR form, first, last, and addresses as an exact integer. These are range bounds, not usable-host or broadcast-policy claims.",
            [
                (
                    {"address": "192.0.2.130", "prefix": 26},
                    {"network": "192.0.2.128/26", "first": "192.0.2.128", "last": "192.0.2.191", "addresses": 64},
                ),
                (
                    {"address": "2001:db8::3", "prefix": 126},
                    {"network": "2001:db8::/126", "first": "2001:db8::", "last": "2001:db8::3", "addresses": 4},
                ),
                (
                    {"address": "192.0.2.1", "prefix": 32},
                    {"network": "192.0.2.1/32", "first": "192.0.2.1", "last": "192.0.2.1", "addresses": 1},
                ),
            ],
            [
                [
                    "A /26 leaves six host bits in IPv4.",
                    "Mask 192.0.2.130 to the aligned start 192.0.2.128.",
                    "The 64-address range ends at 192.0.2.191.",
                ],
                [
                    "An IPv6 /126 leaves two host bits.",
                    "Mask the final value three to the aligned start zero.",
                    "Return the four-address range from :: to ::3 within 2001:db8.",
                ],
            ],
            "O(1) for the fixed-width IPv4/IPv6 range calculation",
            "O(1) bounded address representations",
            [
                "IP parsing and masking inspect at most the fixed 128-bit address width.",
                "Range endpoints use a bounded number of shifts and additions.",
                "The returned fields remain bounded by the address-family width rather than the number of addresses in the range.",
            ],
        ),
        "A prefix identifies a bit-aligned address range whose size depends on the remaining host bits.",
        "The final address of every IPv6 prefix is an IPv4-style broadcast address.",
        [IP],
    )
    add(
        "networks-link-layer",
        "Ethernet learning and local-link forwarding",
        "beginner",
        [
            "A link layer carries frames across a local communication medium. An Ethernet learning switch associates observed source MAC addresses with incoming ports. This forwarding table differs from an IP routing table: it selects a link port for a destination frame rather than choosing a route across IP networks.",
            "Learning avoids sending every unicast frame to every port once destinations have been observed. Unknown unicast frames are commonly flooded within their broadcast domain. That local discovery behavior explains why an initially empty switch can forward useful traffic before it has learned every endpoint.",
            "For each frame, the model first learns its source on the incoming port. If the destination has a known different port, it forwards there; a known destination on the same port is filtered. An unknown destination is flooded to the other listed ports. The model omits VLANs, aging, spanning tree, multicast and security policies.",
            "Use source-learning traces to understand a small loop-free switched LAN. Real redundant topologies require loop-prevention mechanisms, and VLAN membership restricts which ports belong to a flood domain. ARP resolves an IPv4 next-hop address to a local-link address; IPv6 uses neighbor discovery rather than ARP.",
            "Switching can reduce unnecessary unicast delivery after learning, but table capacity and flooding still consume resources. Loops can multiply flooded traffic and disrupt learning. MAC learning is not endpoint authentication: observing a source address does not establish who is authorized to use it.",
            "A hub repeats signals broadly; a learning switch uses link addresses; an IP router chooses a next hop and crosses link boundaries. Static forwarding entries avoid discovery for selected destinations. Compare the address type and administrative boundary instead of treating all three devices as equivalent forwarding boxes.",
            "Learn from the source, not the destination, and refresh its observed port when it moves. Exclude the incoming port during flooding. A known same-port destination should be filtered in this simple topology; sending it back would create unnecessary traffic.",
            "LAN diagnosis often combines switch forwarding tables, ARP or neighbor caches and packet captures. A missing IP response can arise above the link layer even when MAC learning works. Separate evidence that a frame reached a port from evidence that the destination application accepted a request.",
            "Trace a first unknown unicast, the reply that teaches the other endpoint, and the next directed frame. Explain the distinction among a forwarding table, ARP cache and routing table. Then identify why redundant links need more than this source-learning rule.",
        ],
        spec(
            m.learning_switch,
            "Read JSON ports (unique integer ports, at most 100) and events (at most 1000 [incoming_port,source_id,destination_id] frames). Every incoming port is listed and IDs are ordinary unicast labels. Learn source before forwarding. Unknown destination floods to all other ports in ports order; same-port known destination is filtered. Return forwarded port arrays and the final source table.",
            [
                (
                    {"ports": [1, 2, 3], "events": [[1, "A", "B"], [2, "B", "A"], [1, "A", "B"]]},
                    {"forwarded": [[2, 3], [1], [2]], "table": {"A": 1, "B": 2}},
                ),
                ({"ports": [1, 2], "events": [[1, "A", "A"]]}, {"forwarded": [[]], "table": {"A": 1}}),
                ({"ports": [1], "events": []}, {"forwarded": [], "table": {}}),
            ],
            [
                [
                    "Learn A on port one; B is unknown, so flood to two and three.",
                    "Learn B from its reply on port two and forward that reply to A on one.",
                    "The next A-to-B frame uses the learned port two.",
                ],
                [
                    "Learn source A on incoming port one.",
                    "Destination A is now known on that same port.",
                    "Filter the frame and emit an empty forwarding list.",
                ],
            ],
            "O(n*p) worst-case work for n frames and p ports because flooding materializes port lists",
            "O(n*p+s) returned forwarding trace and s learned sources",
            [
                "Learning and known-destination lookup use expected constant-time dictionary operations.",
                "An unknown destination copies up to p−1 outgoing port identifiers.",
                "Up to n floods therefore require O(n*p) work and output, while the learning table retains s source entries.",
            ],
        ),
        "A learning switch records source locations and forwards according to destination knowledge.",
        "A learning switch discovers an endpoint location by assigning the incoming port to the destination ID.",
    )
    add(
        "dns-http",
        "DNS resolution, caching and HTTP request semantics",
        "beginner",
        [
            "DNS maps names to typed records through a distributed resolution system. HTTP defines application request and response semantics, including methods, status codes and representation metadata. Resolving a host name is one step toward contacting a service; it does not establish that a TCP connection, TLS handshake or HTTP request will succeed.",
            "Names let services change network addresses without requiring every caller to embed an address. Caching reduces repeated resolution work and latency, but a cached answer can outlive an operational change until its validity expires. HTTP caches use their own metadata and rules; a DNS TTL is not an HTTP freshness lifetime.",
            "The DNS exercise stores a returned value together with its expiry time. A request before expiry uses the cached value; at or after expiry it consults the stipulated authoritative record and starts a new TTL interval. Real resolvers handle record types, delegation, negative caching and policy beyond this fixed-record model.",
            "Use the cache trace to reason about TTL boundaries and repeated lookups. An HTTP client then selects the service, sends a method and request target, and interprets the response. HTTPS requires an authenticated encrypted connection according to its protocol rules; merely receiving an IP address does not authenticate the server.",
            "Caching improves reuse but makes changes propagate according to retained state and policy. Very short TTLs increase lookup load; long TTLs reduce rapid change responsiveness. HTTP method safety, idempotency and caching behavior are separate properties and must be read from the method and response semantics.",
            "A local hosts mapping bypasses some resolution steps; service discovery can return richer endpoint metadata; connection pooling reuses established transports. HTTP conditional requests validate representations with server metadata. These mechanisms operate at different boundaries and cannot be substituted simply because each may reduce a request’s latency.",
            "Treat expiry as a precise boundary: now equal to expiry is no longer a hit in this model. Do not confuse a cached DNS answer with a cached HTTP body or assume that an HTTP 500 means name resolution failed. Diagnose the earliest observed failing stage using actual evidence.",
            "Web navigation typically combines cached naming, connection establishment, TLS and several HTTP exchanges. A redirect changes the next request and may trigger another resolution or connection. Browser tools and server traces help separate these phases, while the offline exercise deliberately simulates only name-cache behavior.",
            "Trace a DNS miss, a hit and an expiry-time miss, then sketch the steps needed for an HTTPS request. Explain DNS TTL versus HTTP cache freshness and distinguish method idempotency from successful response status. State what a valid DNS answer does and does not prove.",
        ],
        spec(
            m.dns_cache,
            "Read JSON records mapping names to [value,nonnegative_ttl] and requests containing at most 1000 [time,name] pairs in nondecreasing integer time. Every name exists in records. Cache hits require time<expiry; a miss refreshes from the fixed record at expiry=time+ttl. Return value and hit for every lookup. TTL zero is never reusable.",
            [
                (
                    {"records": {"api": ["192.0.2.1", 5]}, "requests": [[0, "api"], [4, "api"], [5, "api"]]},
                    [
                        {"value": "192.0.2.1", "hit": False},
                        {"value": "192.0.2.1", "hit": True},
                        {"value": "192.0.2.1", "hit": False},
                    ],
                ),
                (
                    {"records": {"x": ["v", 0]}, "requests": [[1, "x"], [1, "x"]]},
                    [{"value": "v", "hit": False}, {"value": "v", "hit": False}],
                ),
                ({"records": {}, "requests": []}, []),
            ],
            [
                [
                    "The lookup at zero misses and caches api until time five.",
                    "At time four the cached answer is still valid.",
                    "At time five the strict validity interval has ended, so refresh it.",
                ],
                [
                    "The first x request misses and gets an expiry equal to its time.",
                    "The second request has the same time, which is not earlier than expiry.",
                    "It also misses because a zero TTL provides no reuse interval.",
                ],
            ],
            "O(n) expected dictionary work for n requests",
            "O(u+n) cached names and returned lookup trace",
            [
                "Each request makes a bounded number of expected constant-time cache and record lookups.",
                "A cache entry stores one value reference and expiry for each requested name.",
                "The n returned hit decisions add linear output space to the u cached names.",
            ],
        ),
        "A DNS cache hit depends on record validity at the lookup time, independently of HTTP response caching.",
        "A DNS TTL directly specifies how long every HTTP response body may be cached.",
        [HTTP, {"title": "RFC 1034: domain name concepts", "url": "https://www.rfc-editor.org/rfc/rfc1034.html"}],
    )
    add(
        "tcp-udp",
        "TCP streams, UDP datagrams and application framing",
        "intermediate",
        [
            "TCP presents an ordered byte stream between endpoints; application writes are not preserved as message boundaries. UDP carries datagrams whose boundaries are preserved at the transport interface, but it does not provide TCP-style reliability or ordering. Applications must choose or build the additional behavior their protocol needs.",
            "An application often wants complete commands or records while a stream delivers whatever bytes are currently available. One logical message may require several reads, and one read may contain several messages. Explicit framing lets the receiver determine boundaries without relying on network timing or sender write sizes.",
            "The stream exercise concatenates supplied text chunks, splits complete newline-delimited records and retains the final incomplete record. Datagram mode keeps each supplied chunk as one message, including any embedded newline. The text-level exercise illustrates boundary semantics; real stream parsing must also handle encoded bytes and limits.",
            "Use a reliable ordered stream for protocols that require that service and can tolerate its ordering behavior. Use datagrams when independently meaningful messages and application-controlled delivery behavior fit the workload. Either choice still requires authentication, validation and congestion-aware behavior appropriate to the application.",
            "TCP handles retransmission and ordering but can delay later stream bytes behind a missing earlier byte. UDP avoids that stream contract while exposing loss, duplication and reordering to the application or another protocol layered on top. A smaller transport header alone does not decide which application achieves lower useful latency.",
            "Length-prefix framing carries an explicit size; delimiter framing requires escaping or a restricted payload; fixed-size records simplify boundaries but can waste space. QUIC builds secure multiplexed streams over UDP, demonstrating that the UDP service can carry a richer transport protocol.",
            "Do not interpret each receive call as one complete application message. Preserve incomplete bytes between reads and decide how to escape delimiters inside payloads. In this exercise a trailing newline completes a record, while the final suffix without newline remains pending.",
            "Chat protocols, database connections and RPC frameworks need bounded parsers that survive arbitrary read chunking. A timeout does not necessarily mean a peer failed before processing a request. Delivery and application completion require their own acknowledgments and semantics beyond a local successful write call.",
            "Show two reads forming one message and one read containing two messages. Compare the reliability and boundary contracts of TCP and UDP, then design a framing rule with size limits. Explain why reimplementing reliable delivery over UDP adds responsibilities rather than removing them.",
        ],
        spec(
            m.transport_messages,
            'Read JSON mode "stream" or "datagram" and chunks containing at most 1000 strings, with total length at most 10000. Stream mode treats newline as the message delimiter, returns every completed message without newline, and retains the suffix as pending. Datagram mode returns chunks unchanged as messages and empty pending. This is a text-boundary model, not a socket implementation.',
            [
                ({"mode": "stream", "chunks": ["ab", "c\nx", "\ny"]}, {"messages": ["abc", "x"], "pending": "y"}),
                ({"mode": "datagram", "chunks": ["ab", "c\nx"]}, {"messages": ["ab", "c\nx"], "pending": ""}),
                ({"mode": "stream", "chunks": []}, {"messages": [], "pending": ""}),
            ],
            [
                [
                    "Join the partial chunks to obtain abc followed by newline, then x newline and suffix y.",
                    "Each delimiter ends a complete record, producing abc and x.",
                    "Retain y because no final delimiter completes it.",
                ],
                [
                    "Datagram mode preserves the first chunk ab as one message.",
                    "The second datagram contains c, a newline and x as one payload.",
                    "Return both original datagrams and no pending stream suffix.",
                ],
            ],
            "O(B+n) text processing for B characters and n chunk references",
            "O(B+n) joined text, returned messages and pending suffix",
            [
                "Joining the chunks copies their B characters.",
                "Delimiter splitting scans those characters and creates the completed message strings.",
                "Datagram mode returns the existing chunks; O(B+n) is the safe output-inclusive bound across the two modes.",
            ],
        ),
        "A byte stream requires an application framing rule to recover messages across arbitrary read boundaries.",
        "Every TCP receive call preserves exactly one sender application write.",
        [TCP, QUIC],
    )
    add(
        "networks-routing",
        "Routing tables and longest-prefix forwarding",
        "intermediate",
        [
            "IP forwarding chooses a next hop for a destination using the installed forwarding table. When several prefixes contain the address, longest-prefix match selects the most specific prefix. Routing protocols and policy determine which routes enter that table; packet lookup is a different operation from computing those routes.",
            "A default route offers a broad fallback, while specific prefixes override it for selected destinations. This hierarchy supports aggregation without losing necessary exceptions. A router still needs a usable next hop and local-link resolution; matching a prefix alone cannot establish that the path will deliver a packet.",
            "The model parses each prefix, checks address-family compatibility and tests destination membership. It retains the matching prefix with the greatest length, using input order for equal lengths. The implementation scans all routes for clarity; real forwarding systems commonly use specialized tries or hardware structures.",
            "Use longest-prefix lookup to audit destination behavior in a known forwarding table. Distance-vector and link-state protocols exchange or derive reachability differently, while BGP includes interdomain policy. The installed result can reflect administrative preference and policy rather than a globally shortest physical path.",
            "Aggregation saves table entries but may hide more-specific differences in reachability or policy. Additional specific routes restore exceptions at a state and update cost. A software linear scan is easy to verify, but its O(r) lookup cost is unsuitable for claiming the behavior of a high-speed forwarding engine.",
            "A binary prefix trie follows address bits; compressed tries reduce redundant structure; caching can reuse recent lookup results. Control-plane shortest-path computation uses graph algorithms over topology and weights. Compare these operations separately so that a Dijkstra complexity claim is not incorrectly applied to every forwarded packet.",
            "Do not choose the first matching route unless the table has been ordered by a verified rule. A /24 beats a matching /16 regardless of input order in this model. Equal-length ties use the stipulated first entry; production systems may use additional route preference or multipath policy.",
            "Cloud route tables, VPNs and multihomed networks depend on consistent prefix and policy handling. Diagnosis should inspect the actual installed route, next-hop reachability and return path. A correct outbound match does not prove that a reverse route, firewall or endpoint service is configured correctly.",
            "Trace a destination matching default, aggregate and specific routes, then justify the winner. Distinguish forwarding, route computation and interdomain policy. Explain how a trie changes lookup work and why a matching route is necessary evidence rather than a proof of end-to-end success.",
        ],
        spec(
            m.longest_prefix,
            "Read JSON routes (at most 1000 [CIDR_prefix,next_hop_string] entries) and addresses (at most 1000 IPv4/IPv6 addresses). Return the most-specific matching next hop for each destination, or null when none matches. Ignore other address families. Equal prefix lengths use the earliest route. Prefix host bits are masked on parsing.",
            [
                (
                    {
                        "routes": [["0.0.0.0/0", "default"], ["10.0.0.0/8", "private"], ["10.1.0.0/16", "specific"]],
                        "addresses": ["10.1.2.3", "10.2.1.1", "192.0.2.1"],
                    },
                    ["specific", "private", "default"],
                ),
                ({"routes": [["2001:db8::/32", "v6"]], "addresses": ["2001:db8::1", "192.0.2.1"]}, ["v6", None]),
                ({"routes": [], "addresses": ["192.0.2.1"]}, [None]),
            ],
            [
                [
                    "The first address matches /0, /8 and /16, so select specific.",
                    "The second matches /0 and /8, so select private.",
                    "The third matches only the default route.",
                ],
                [
                    "The IPv6 destination belongs to the configured /32.",
                    "The IPv4 destination cannot match an IPv6 prefix.",
                    "Return v6 for the first address and null for the second.",
                ],
            ],
            "O(r*a) fixed-width membership tests for r routes and a addresses",
            "O(r+a) parsed routes and returned next hops",
            [
                "Parse the r route prefixes once into fixed-width address structures.",
                "For each of a destinations, scan all r routes and compare matching prefix lengths.",
                "The nested scan gives O(r*a) work plus O(r+a) retained input-derived and output records.",
            ],
        ),
        "Longest-prefix forwarding selects the most specific installed prefix containing the destination.",
        "The first matching route always wins even when a later matching route has a longer prefix.",
        [IP],
    )
    add(
        "networks-congestion-control",
        "Congestion windows and additive-increase models",
        "intermediate",
        [
            "Congestion control adjusts a sender’s offered load according to evidence about the network path. It is distinct from flow control, which protects a receiver’s available capacity. A congestion window bounds outstanding work according to the sender’s congestion algorithm; its update rules depend on the actual transport and algorithm.",
            "If many senders inject traffic without responding to congestion, queues can grow, losses can rise and useful throughput can deteriorate. Feedback-based control attempts to share finite capacity while adapting to change. The goal is useful delivery under resource limits, not simply maximizing the number of packets sent.",
            "The exercise uses a deliberately simplified AIMD round model: each successful round increases an integer window by one, while a loss round halves it with floor rounding and a minimum of one. A round is not an individual TCP acknowledgment. Slow start, RTT estimation and actual TCP congestion algorithms are outside this model.",
            "Use the trace to study qualitative increase/decrease behavior and the effect of loss placement. For a real transport identify the implemented algorithm, units, acknowledgment rules and loss or delay signals. A window alone does not specify pacing, retransmission timing or fairness under heterogeneous round-trip times.",
            "Aggressive increase can fill capacity quickly but overshoot queues; strong decrease reacts to loss but may underutilize a path temporarily. Queueing delay, packet loss and RTT bias influence practical results. A favorable finite trace does not establish a universal fairness or throughput guarantee.",
            "Delay-based controllers respond to latency signals; model-based controllers estimate path properties; active queue management can mark or drop packets before buffers fill. Pacing spreads transmissions in time. These mechanisms can interact, so naming AIMD is only the beginning of a congestion-control analysis.",
            "Do not apply a per-round additive rule once per acknowledgment and then call it the same algorithm. Preserve the minimum window and update from the latest state after each event. Congestion-window reduction must not be confused with a receiver advertising a smaller receive window.",
            "Transport telemetry often includes in-flight bytes, delivery rate, RTT, loss and queue behavior. Applications that send over UDP still need appropriate congestion-aware behavior. An offline window trace illustrates state transitions while leaving real timers, retransmissions and network fairness unmeasured.",
            "Trace several success rounds around a loss and derive the resulting sawtooth behavior. Separate flow control from congestion control, state the event granularity, and explain what additional measurements are needed before claiming that one sender’s algorithm is fair or efficient.",
        ],
        spec(
            m.aimd_rounds,
            'Read JSON initial (integer window 1..10000) and rounds (at most 1000 "success" or "loss" events). A success round adds one; a loss round sets max(1,floor(window/2)). Return final window and the window after each event. Events are abstract control rounds, not individual TCP ACKs; no slow-start or real-network timing is simulated.',
            [
                ({"initial": 4, "rounds": ["success", "success", "loss"]}, {"window": 3, "trace": [5, 6, 3]}),
                ({"initial": 1, "rounds": ["loss", "success"]}, {"window": 2, "trace": [1, 2]}),
                ({"initial": 3, "rounds": []}, {"window": 3, "trace": []}),
            ],
            [
                [
                    "A success round increases four to five.",
                    "The next successful round increases five to six.",
                    "The loss round halves six to three.",
                ],
                [
                    "Halving one would give zero, so enforce the minimum of one.",
                    "The following success round increases the window to two.",
                    "Return the two recorded window values [1,2].",
                ],
            ],
            "O(n) bounded state transitions",
            "O(n) returned trace; O(1) live window state",
            [
                "Each event performs one bounded addition or halving operation.",
                "The window state is overwritten rather than retaining intermediate structures.",
                "The n emitted window values account for the linear output storage.",
            ],
        ),
        "The meaning and frequency of a congestion-control event are part of the algorithm’s contract.",
        "An abstract once-per-round additive update is identical to increasing by one on every TCP ACK.",
        [TCP, QUIC],
    )
    add(
        "networks-network-programming",
        "Partial reads and bounded length-prefix parsers",
        "intermediate",
        [
            "Socket programming uses operating-system interfaces to exchange data, but successful reads and writes can be partial. A stream parser must preserve incomplete input and distinguish an incomplete record from malformed input. Length-prefixed framing reserves a defined number of bytes to announce the size of the following payload.",
            "Receivers cannot infer message boundaries from how many bytes one read happened to return. A size prefix enables arbitrary payload bytes without a reserved delimiter, but it also gives an untrusted peer a way to advertise excessive lengths. Enforcing a maximum before allocating the announced payload protects parser resources.",
            "The model uses a two-byte unsigned big-endian payload length. It checks whether a complete prefix exists, rejects lengths above max_length, and emits a payload only when all announced bytes are present. A trailing partial prefix or payload is returned as pending so that later input could complete it.",
            "Use this parser contract for a small binary protocol and test every boundary between prefix and payload. A production incremental parser should bound retained bytes, define EOF behavior and apply timeouts without discarding valid partial state accidentally. Protocol versioning and authentication remain additional responsibilities.",
            "Explicit lengths allow binary data and fast boundary calculation, while corrupted or malicious lengths can desynchronize or exhaust an unchecked parser. Buffering simplifies parsing but increases memory use. A parser that waits forever for a promised payload can still consume connection resources even when its byte allocation is bounded.",
            "Delimiter framing needs escaping or payload restrictions; fixed-size framing offers simpler boundaries; self-describing formats still require transport-level record rules or an incremental decoder. Compare payload flexibility, error recovery and resource bounds before choosing a framing method.",
            "Interpret the prefix in the specified byte order and exclude its own two bytes from payload length. A zero-length frame is complete once its prefix arrives. Never emit an incomplete payload, and do not discard a lone prefix byte when input ends before a full header is available.",
            "RPC systems and binary application protocols routinely combine partial reads, cancellation and deadlines. Testing should split prefixes and payloads at every position and combine several frames in one read. The offline model joins supplied chunks for clarity while preserving the same complete-frame and pending-suffix contract.",
            "Walk a prefix split across reads, a complete empty frame and an incomplete final payload. Explain when to validate the length and which bytes remain pending. Then distinguish a read timeout from EOF and from a protocol violation rather than treating all three as an empty message.",
        ],
        spec(
            m.length_frames,
            'Read JSON chunks (arrays of byte integers 0..255, at most 10000 bytes total) and optional max_length (0..1000, default 1000). A frame is a two-byte unsigned big-endian payload length followed by that many bytes. Return completed payload byte arrays as frames and all unconsumed trailing bytes as pending. Announced lengths over the maximum return {"error":"frame too large"}.',
            [
                ({"chunks": [[0], [3, 65], [66, 67, 0, 2, 88]]}, {"frames": [[65, 66, 67]], "pending": [0, 2, 88]}),
                ({"chunks": [[0, 0, 0, 1, 9]]}, {"frames": [[], [9]], "pending": []}),
                ({"chunks": [[0, 2]], "max_length": 1}, {"error": "frame too large"}),
            ],
            [
                [
                    "Combine the split prefix [0,3] and collect its three payload bytes 65,66,67.",
                    "Emit that complete frame without its length prefix.",
                    "The following [0,2,88] lacks one payload byte and remains pending.",
                ],
                [
                    "The prefix [0,0] completes an empty payload immediately.",
                    "The next prefix [0,1] announces one byte, which is present as 9.",
                    "Emit two frames, [] and [9], with no pending suffix.",
                ],
            ],
            "O(B) byte processing and copying for B supplied bytes",
            "O(B) joined buffer, emitted payloads and pending bytes",
            [
                "Joining the supplied chunks copies each of B bytes once.",
                "The cursor advances by a whole completed frame and each payload is copied once into output.",
                "Pending bytes are copied once after scanning, so aggregate input and output work remains O(B).",
            ],
        ),
        "An incomplete frame must retain its unconsumed prefix and payload bytes for the next read.",
        "A stream read always returns a whole length-prefixed application frame.",
        [TCP],
    )
    add(
        "networks-http-evolution",
        "HTTP multiplexing and transport ordering",
        "advanced",
        [
            "HTTP versions preserve a common set of request and response meanings while changing how exchanges are represented and transported. HTTP/2 multiplexes framed exchanges over a connection, commonly using TCP. HTTP/3 maps HTTP semantics onto QUIC streams. Multiplexing concerns several logical exchanges sharing a connection rather than making every exchange independent of all shared resources.",
            "A page or service may need several concurrent responses. Multiplexing can reduce the need for separate connections and permit interleaving work. Yet the ordering service below the application determines which received bytes become available after loss, so application-level concurrency does not remove every lower-layer dependency.",
            "The exercise contrasts a shared ordered transport with per-stream ordering. Its TCP option releases only a contiguous sequence of numbered connection units from zero; the QUIC option makes received units available to their stream. Within each stream, text is delivered only from contiguous offsets starting at zero. These artificial units illustrate ordering and are not actual TCP segments or QUIC packet formats.",
            "Use this model to explain one loss-related head-of-line dependency. A real HTTP/3 connection still shares congestion control and may have additional application dependencies, including header compression dependencies. Protocol support, path behavior and implementation choices affect whether a workload benefits from a newer transport.",
            "Fewer connections can reduce handshake and state overhead, while concentrating work can share failure and congestion effects. Removing cross-stream transport ordering does not eliminate within-stream ordering or every source of blocking. A missing byte in the same logical stream still prevents delivering later contiguous application text in that stream.",
            "Several HTTP/1.1 connections can provide concurrency with additional connection state. HTTP/2 prioritization and framing manage exchanges above an ordered connection, while QUIC provides transport-level streams. Compare the exact ordering boundary, handshake requirements and measured workload rather than assigning a universal speed ranking to version numbers.",
            "Do not claim that HTTP/2 serializes all application requests merely because TCP is ordered. Conversely, do not claim HTTP/3 removes all head-of-line blocking. The exercise requires nonempty unique-offset pieces so that advancing an offset always makes progress; real protocols also define duplicate, overlap and malformed-frame behavior.",
            "Browser performance depends on resource dependencies, server scheduling, caching and network conditions as well as transport ordering. A capture of one lost packet can support a specific blocking explanation, but a whole-page benchmark needs the full request graph. Application dependencies can still serialize useful work even across independent streams.",
            "Trace a lost early connection unit and compare delivery on two streams. Identify which stream can progress and which offset gap remains. Then distinguish HTTP semantics, application framing and transport ordering, and name shared resources that remain after cross-stream ordering dependencies are reduced.",
        ],
        spec(
            m.stream_delivery,
            'Read JSON transport "tcp" or "quic" and frames (at most 1000 [connection_unit,stream_id,stream_offset,text] entries). Unit IDs are distinct nonnegative integers, and nonempty text pieces within each stream have unique nonoverlapping character offsets. TCP exposes only consecutive units from zero; QUIC exposes all received units. Return each stream’s nonempty contiguous text from offset zero, keyed by string stream ID. This is an ordering model, not wire-protocol decoding.',
            [
                ({"transport": "tcp", "frames": [[1, 2, 0, "B"]]}, {}),
                ({"transport": "quic", "frames": [[1, 2, 0, "B"]]}, {"2": "B"}),
                ({"transport": "quic", "frames": [[0, 1, 1, "x"], [2, 2, 0, "ok"]]}, {"2": "ok"}),
            ],
            [
                [
                    "Only connection unit one has arrived.",
                    "The TCP-style ordered boundary is waiting for unit zero.",
                    "No stream text is exposed through that boundary yet.",
                ],
                [
                    "The received unit carries stream two at offset zero.",
                    "Per-stream delivery does not require connection unit zero in this model.",
                    "Return stream two’s complete contiguous text B.",
                ],
            ],
            "O(n log n+B) sorting and text assembly for n received units and B text characters",
            "O(n+B) indexed pieces and delivered text",
            [
                "Sorting n connection units takes O(n log n) comparisons.",
                "Each accepted unit is indexed once, and each contiguous text piece is consumed once.",
                "Joining the delivered strings copies at most B characters; retained indexes and output use O(n+B) space.",
            ],
        ),
        "Multiplexed exchanges still depend on the ordering contract of their underlying transport.",
        "HTTP/3 guarantees that no application or stream can ever experience head-of-line blocking.",
        [
            QUIC,
            {"title": "RFC 9113: HTTP/2", "url": "https://www.rfc-editor.org/rfc/rfc9113.html"},
            {"title": "RFC 9114: HTTP/3", "url": "https://www.rfc-editor.org/rfc/rfc9114.html"},
        ],
    )
    add(
        "networks-network-security",
        "TLS identity checks and layered network policy",
        "advanced",
        [
            "Network security separates confidentiality, integrity, authentication and authorization. TLS can protect a connection and authenticate peers according to its configuration, while a firewall enforces a traffic policy at a selected boundary. An encrypted connection does not automatically authorize an application action or establish that an endpoint is trustworthy for every purpose.",
            "A client needs evidence that it reached the intended service rather than merely some host capable of responding. Certificate validation combines trust, identity and validity requirements. Disabling validation to remove a connection error discards the property the client intended to obtain; the correct response is to determine which requirement failed.",
            "The exercise accepts pre-evaluated chain trust, an explicit validity interval and a list of exact DNS names. It reports independent failures for untrusted chain, out-of-interval time and hostname mismatch. It does not parse certificates, verify signatures, implement wildcard rules, check revocation or perform a TLS handshake.",
            "Use the model to reason about the conjunction of identity-policy checks. Use a maintained platform TLS implementation for actual connections and its documented verification behavior. Firewalls can constrain reachable ports or flows, but application authentication and authorization must still decide who may perform an operation.",
            "Encryption protects data in transit within its endpoint assumptions while adding handshake and cryptographic work. Termination at a proxy moves the protected boundary and requires a policy for the onward connection. Certificate automation improves rotation, but operational errors in time, names or trust distribution can still interrupt service.",
            "Mutual TLS authenticates both sides according to configured identities; application tokens carry separate claims; network segmentation limits reachable paths. These controls address different questions. A private network address does not replace peer authentication, and possession of a valid certificate does not grant every application permission.",
            "Check the intended hostname, not merely whether any certificate was presented. A trusted chain with a name mismatch still fails this policy. Keep the toy model’s exact-name rule separate from real certificate name matching, and never treat a true model output as cryptographic verification of an unexamined certificate.",
            "Service-to-service systems often combine TLS, identity-based authorization, network policy and audit records. Diagnosis should retain which check failed without logging private keys or sensitive tokens. A connection accepted by a transport security layer may still correctly receive an application-level authorization rejection.",
            "Explain each check independently, trace multiple simultaneous failures and locate the TLS termination boundary. Distinguish authentication from authorization and a firewall rule from an encrypted channel. State which verification steps are supplied as assumptions in the exercise and which a production TLS stack must actually perform.",
        ],
        spec(
            m.certificate_policy,
            "Read JSON hostname, names (at most 100 exact DNS names), chain_valid boolean, and bounded integer not_before, not_after, now with not_before<=not_after. Case-insensitive exact-name matching only; no wildcards. Accept only if chain_valid, hostname appears in names, and not_before<=now<=not_after. Return accepted and errors in chain, time, name order. This policy simulator performs no certificate cryptography.",
            [
                (
                    {
                        "hostname": "api.example",
                        "names": ["API.EXAMPLE"],
                        "chain_valid": True,
                        "not_before": 10,
                        "not_after": 20,
                        "now": 15,
                    },
                    {"accepted": True, "errors": []},
                ),
                (
                    {
                        "hostname": "api.example",
                        "names": ["other.example"],
                        "chain_valid": False,
                        "not_before": 10,
                        "not_after": 20,
                        "now": 21,
                    },
                    {"accepted": False, "errors": ["untrusted-chain", "outside-validity", "hostname-mismatch"]},
                ),
                (
                    {"hostname": "x", "names": ["x"], "chain_valid": True, "not_before": 0, "not_after": 1, "now": 1},
                    {"accepted": True, "errors": []},
                ),
            ],
            [
                [
                    "The assumed chain trust result is true.",
                    "Time fifteen lies within ten through twenty.",
                    "Exact DNS names compare case-insensitively, so the policy accepts.",
                ],
                [
                    "The chain-trust assumption is false, producing the first error.",
                    "Time twenty-one exceeds the allowed interval.",
                    "The configured name differs, so append hostname-mismatch and reject.",
                ],
            ],
            "O(B) character processing across B supplied hostname characters",
            "O(B) normalized name set and O(1) possible error categories",
            [
                "Lowercasing and inserting the configured exact names processes their characters.",
                "The time and chain checks have bounded scalar cost.",
                "The number of error categories is fixed, while normalized name storage scales with total supplied name text.",
            ],
        ),
        "Peer identity policy requires all configured trust, time and name checks to succeed.",
        "A trusted certificate chain alone makes a hostname mismatch acceptable.",
        [{"title": "RFC 8446: TLS 1.3", "url": "https://www.rfc-editor.org/rfc/rfc8446.html"}],
    )
    add(
        "networks-load-balancing",
        "Healthy endpoint selection and round-robin state",
        "advanced",
        [
            "A load balancer selects a backend for traffic according to a policy and a view of endpoint health. Layer-four selection commonly works with transport-level flows; layer-seven selection can inspect application-level information. The selected granularity matters because an existing connection and a new HTTP request need not be reassigned in the same way.",
            "Spreading work can improve capacity use and allow a service to continue when one endpoint is unavailable. Yet the balancer’s health information can lag actual failures, and equal request counts do not guarantee equal work. A long-running request may consume far more capacity than a short one.",
            "The exercise filters the configured server order by a supplied health map, then cycles through the remaining names from index zero. Each abstract request selects the next healthy endpoint. The health snapshot is fixed for the batch, and a missing or false health entry excludes that server; no probes or network requests are performed.",
            "Use round-robin when roughly comparable backends and request costs make its simple distribution useful. Add a clear policy for connection affinity or session state before moving requests between servers. Health checks should test the service property that matters without creating excessive load or masking partial failures.",
            "Round-robin has low selection overhead and predictable counts, but ignores current queue length and request cost. Affinity can preserve local state or cache reuse while causing imbalance. Reassigning a request after a failure may duplicate side effects unless the application defines retry and idempotency semantics.",
            "Least-connections uses a concurrency signal; weighted selection reflects heterogeneous capacity; consistent hashing limits remapping when membership changes. A queue or admission controller can reject overload before selection. Compare each policy’s state, feedback delay and workload assumptions instead of assuming equal counts imply equal latency.",
            "Remove unhealthy endpoints before calculating modulo or an empty set can cause a division-by-zero error. Preserve the configured order so tests are reproducible. Returning null when no backend is healthy is a selection result in this exercise, not a claim that silently dropping real requests is an appropriate API behavior.",
            "Service proxies combine routing rules, timeouts, connection pools and endpoint discovery. Observability needs per-backend queueing and latency in addition to a global request rate. A backend passing a narrow health probe can still fail a particular dependency or tenant request, so interpret health as a measured predicate.",
            "Trace selection after one endpoint becomes unavailable and explain the all-unhealthy case. Compare request-level and connection-level balancing and discuss affinity. Then propose a workload where round-robin produces equal counts but poor latency because request cost or backend capacity differs.",
        ],
        spec(
            m.round_robin,
            "Read JSON servers (at most 100 unique server names), healthy mapping names to booleans, and requests (0..1000). Keep only explicitly true health entries, preserve servers order, and assign requests cyclically starting at the first retained server. Return one server name per request, or null per request if none is healthy. The health snapshot is fixed.",
            [
                (
                    {"servers": ["a", "b", "c"], "healthy": {"a": True, "b": False, "c": True}, "requests": 5},
                    ["a", "c", "a", "c", "a"],
                ),
                ({"servers": ["a"], "healthy": {"a": False}, "requests": 2}, [None, None]),
                ({"servers": [], "healthy": {}, "requests": 0}, []),
            ],
            [
                [
                    "Filter b because its health entry is false.",
                    "Cycle through the retained order a,c.",
                    "Five requests receive a,c,a,c,a.",
                ],
                [
                    "The only configured server is unhealthy.",
                    "The retained endpoint list is empty.",
                    "Return null for both requests without performing modulo zero.",
                ],
            ],
            "O(s+n) expected work for s servers and n requests",
            "O(s+n) healthy endpoint list and assignments",
            [
                "Filtering s configured servers performs one expected health-map lookup per name.",
                "Each of n selections uses a bounded index calculation or the empty-set branch.",
                "The retained endpoint array and returned assignment array require O(s+n) space.",
            ],
        ),
        "Round-robin distributes selections across the currently eligible endpoint set in a defined order.",
        "Equal request counts guarantee equal backend work and equal response latency.",
    )
    add(
        "networks-network-measurement",
        "Latency distributions, jitter definitions and throughput units",
        "advanced",
        [
            "Network measurements describe an observation method and a sample set. Latency concerns delay for an event; throughput concerns data delivered per time interval. Jitter has several definitions, so a reported value must name its formula. Percentiles describe an ordered distribution and depend on the estimator and sample population.",
            "An average can hide rare but important delays. Measuring a latency distribution and useful-byte rate helps distinguish consistent slowdown from outliers or throughput saturation. Comparing two results requires the same units, observation boundary and workload rather than treating similarly named dashboard numbers as interchangeable.",
            "The model sorts latency samples and chooses the nearest-rank p95 at index ceil(0.95*n)−1. It also calculates the arithmetic mean and mean absolute difference between consecutive samples in original observation order. Bytes per second equals transferred bytes times 1000 divided by elapsed milliseconds; the jitter statistic is explicitly this formula, not every protocol’s jitter estimator.",
            "Use these calculations to audit a small measured sample and its units. Decide whether bytes are application payload, IP traffic or link traffic before comparing rates. Samples from successful requests alone can conceal failures, and small populations make high percentiles coarse; state the count and sampling method with the result.",
            "More detailed measurement improves visibility but adds instrumentation and retention cost. Percentiles do not compose by averaging per-instance percentile values. Ordered sample collection is needed for this successive-difference statistic, while a histogram can estimate quantiles with a separate accuracy and bucket tradeoff.",
            "Packet captures expose selected packets; active probes test a path under artificial traffic; application traces show observed request work. Histograms approximate distributions without retaining every sample. Compare each method’s boundary, clock assumptions and sampling bias before using it to explain a production symptom.",
            "Do not confuse bits with bytes or milliseconds with seconds. Sorting before calculating consecutive-sample differences would change this jitter definition. Handle an empty latency set with null mean and percentile, while a positive elapsed interval is still required to calculate throughput.",
            "Performance investigations combine rates, distributions, errors and workload context. A high throughput reading can coexist with poor tail latency when queues grow. A capture at one host does not observe every internal queue or every path, so a causal explanation needs corroborating evidence from the relevant boundary.",
            "Calculate p95 with the stated nearest-rank rule, compute the order-sensitive difference statistic and convert bytes per millisecond to bytes per second. Explain how a small sample affects percentile interpretation and why averaging two server p95 values does not produce a valid combined p95.",
        ],
        spec(
            m.network_metrics,
            "Read JSON samples (0..1000 nonnegative integer latency samples in observation order), bytes_transferred (0..1000000), elapsed_ms (positive integer <=1000000). Return nearest-rank p95 or null, mean or null, mean_absolute_successive_difference (zero for fewer than two samples), and bytes_per_second. Return floating means and rates using ordinary JSON number serialization without explicit decimal rounding.",
            [
                (
                    {"samples": [10, 20, 10], "bytes_transferred": 1000, "elapsed_ms": 500},
                    {
                        "p95": 20,
                        "mean": 40 / 3,
                        "mean_absolute_successive_difference": 10.0,
                        "bytes_per_second": 2000.0,
                    },
                ),
                (
                    {"samples": [4], "bytes_transferred": 0, "elapsed_ms": 100},
                    {"p95": 4, "mean": 4.0, "mean_absolute_successive_difference": 0, "bytes_per_second": 0.0},
                ),
                (
                    {"samples": [], "bytes_transferred": 10, "elapsed_ms": 1000},
                    {"p95": None, "mean": None, "mean_absolute_successive_difference": 0, "bytes_per_second": 10.0},
                ),
            ],
            [
                [
                    "Sort [10,20,10] to [10,10,20] and choose rank ceil(2.85)=3, giving p95 twenty.",
                    "The original consecutive differences are ten and ten, averaging ten.",
                    "One thousand bytes over half a second gives two thousand bytes per second.",
                ],
                [
                    "One latency sample makes both its mean and p95 equal four.",
                    "There is no successive pair, so the defined difference statistic is zero.",
                    "Zero transferred bytes produce zero throughput over the positive interval.",
                ],
            ],
            "O(n log n) comparison work for n latency samples",
            "O(n) sorted sample copy and O(1) aggregate outputs",
            [
                "Sorting dominates at O(n log n) comparisons.",
                "Mean and consecutive-difference scans each visit O(n) samples.",
                "The sorted copy retains n values while the reported statistics have a fixed number of fields.",
            ],
        ),
        "A measurement value needs its units, observation boundary and estimator definition to be interpretable.",
        "The average of independent server p95 values is always the p95 of their combined requests.",
    )
    add(
        "networks-datacenter-networking",
        "Overlay identity and tenant-scoped endpoint forwarding",
        "expert",
        [
            "A datacenter overlay carries a logical network across an underlying physical network. A tunnel endpoint encapsulates traffic for transport through the underlay and restores it at another endpoint. Overlay identifiers separate logical forwarding contexts, while the underlay still needs working reachability and a sufficient packet-size budget.",
            "Several tenants may use overlapping private addresses without intending to share a network. Scoping lookup by a trusted tenant context prevents an address from being resolved in the wrong tenant’s table. The operational challenge includes distributing endpoint state, enforcing membership and keeping the physical transport available.",
            "The model maps an authenticated edge tenant label to a configured virtual-network identifier, then looks up the destination only in that identifier’s endpoint table. An unknown tenant or destination yields null. The model assumes tenant identity is already trusted and performs no tunnel encoding, cryptographic authentication or control-plane distribution.",
            "Use tenant-scoped lookup to reason about overlapping address spaces and configuration errors. A real overlay needs explicit rules for endpoint learning, moves, flooding and authorization. An identifier carried in a packet is not inherently trustworthy: the edge must enforce which sources may use each context.",
            "Overlays decouple logical allocation from physical topology but add encapsulation overhead and another diagnostic layer. A correct overlay route can still fail because its underlay endpoint is unreachable or packets exceed a bottleneck MTU. More identifiers provide namespace separation without automatically providing confidentiality.",
            "VLANs partition link domains within their deployment limits; VRFs separate routing contexts; overlays such as VXLAN transport a virtual link over a routed network. Software-defined networking concerns programmable control of forwarding behavior. These mechanisms can cooperate rather than representing interchangeable names for one function.",
            "Do not perform destination lookup in a global table before applying tenant scope. The same destination label can validly select different endpoints in different contexts. A missing mapping should not fall back to another tenant’s endpoint, and a packet-supplied identifier must not replace trusted edge authorization.",
            "Multi-tenant clusters and cloud networks combine discovery, health, policy and overlay state. Diagnosis should correlate logical destination, tunnel endpoint and underlay path. Service discovery may change membership while a cached endpoint table still contains old data, so versioning and convergence matter alongside correct single-lookup code.",
            "Trace identical destination addresses for two tenants and show the independent next-hop results. Identify the trusted source of tenant identity, calculate encapsulation effects on MTU and explain how to separate an overlay configuration fault from an underlay reachability fault.",
        ],
        spec(
            m.tenant_forwarding,
            "Read JSON tenants mapping tenant names to integer virtual-network IDs, endpoints mapping string IDs to destination-to-endpoint objects, and packets (at most 1000 [tenant,destination] pairs). Return an endpoint string per packet, or null if tenant/context/destination is unknown. The tenant label is assumed to be authenticated by the edge; this model does not authenticate or encapsulate packets.",
            [
                (
                    {
                        "tenants": {"red": 10, "blue": 20},
                        "endpoints": {"10": {"10.0.0.1": "edge-a"}, "20": {"10.0.0.1": "edge-b"}},
                        "packets": [["red", "10.0.0.1"], ["blue", "10.0.0.1"]],
                    },
                    ["edge-a", "edge-b"],
                ),
                (
                    {
                        "tenants": {"red": 10},
                        "endpoints": {"10": {"x": "a"}},
                        "packets": [["unknown", "x"], ["red", "missing"]],
                    },
                    [None, None],
                ),
                ({"tenants": {}, "endpoints": {}, "packets": []}, []),
            ],
            [
                [
                    "Resolve red to context ten and blue to context twenty.",
                    "Look up the same destination separately in each context.",
                    "Return edge-a for red and edge-b for blue without cross-context fallback.",
                ],
                [
                    "An unknown tenant cannot obtain a virtual-network context.",
                    "The known red context lacks the requested destination.",
                    "Return null for both packets instead of searching another context.",
                ],
            ],
            "O(n) expected scoped lookup work for n packets",
            "O(n) returned endpoints beyond the supplied configuration",
            [
                "Each packet performs a bounded number of expected constant-time mapping lookups.",
                "No global endpoint scan or table copy is required.",
                "The returned endpoint list retains one reference or null per packet, producing O(n) output space.",
            ],
        ),
        "Endpoint lookup must occur within the context selected by trusted tenant identity.",
        "An unknown destination may safely fall back to an endpoint from another tenant’s network.",
        [{"title": "RFC 7348: VXLAN overlay framework", "url": "https://www.rfc-editor.org/rfc/rfc7348.html"}],
    )
    add(
        "networks-transport-internals",
        "Flow control, congestion control and in-flight accounting",
        "expert",
        [
            "Flow control limits a sender according to the receiver’s advertised capacity, while congestion control limits it according to the path-control algorithm. In a simplified byte-window view, a sender must respect both. Bytes already in flight consume allowance, so a large window is not the same as permission to send that many additional bytes immediately.",
            "A fast sender can overrun a receiver’s buffers even on an uncongested path. Conversely, a receiver with abundant buffer space does not make the path uncongested. Separating the two controls helps explain why increasing one limit may leave throughput unchanged when the other remains the active constraint.",
            "The exercise computes the effective limit as min(congestion_window,receive_window), then subtracts in_flight and clamps additional allowance at zero. It assumes nonnegative bounded byte counts and excludes sequence-number wrap, retransmission accounting, window scaling, pacing and transport-specific exceptions.",
            "Use the arithmetic to audit a simplified send decision. A real implementation must track acknowledged ranges, retransmissions and the protocol’s precise advertised-window interpretation. TCP and QUIC differ in their sequence and flow-control structures, so this common accounting analogy must not be substituted for their full state machines.",
            "Larger receive buffers can support high bandwidth-delay paths but consume memory and may increase queued data. A congestion limit reacts to a different resource boundary. Keeping excessive data in flight can worsen delay; keeping too little may underutilize capacity. Useful throughput also depends on application readiness and acknowledgment timing.",
            "Pacing regulates when allowed bytes are transmitted, while admission control decides whether to accept work upstream. Per-stream and connection-level credits can add further constraints. A hierarchy of limits requires respecting all relevant boundaries rather than choosing whichever currently gives the largest allowance.",
            "Subtract existing in-flight bytes after taking the minimum limit. Never return a negative additional allowance when flight already exceeds a newly reduced window. A zero receive window reflects flow-control state; it does not by itself establish packet loss, congestion or a failed peer.",
            "Transport traces often expose receiver windows, congestion windows, flight size and acknowledgment progress. Comparing them can identify the current limiting boundary, but packet-level evidence and implementation details are needed for a full explanation. An application stalled before producing bytes may not be transport-limited at all.",
            "Calculate the effective window and remaining allowance for receiver-limited and congestion-limited cases. Explain a window reduction below current flight and distinguish pacing from eligibility. Then state which sequence and retransmission rules the simple byte-count model leaves out.",
        ],
        spec(
            m.send_allowance,
            "Read JSON congestion_window, receive_window and in_flight as nonnegative integer byte counts at most 1000000. Return window=min(congestion_window,receive_window) and allowed=max(0,window−in_flight). This is a simplified additional-send accounting model, excluding retransmission, scaling, pacing and sequence-number rules.",
            [
                ({"congestion_window": 10, "receive_window": 6, "in_flight": 4}, {"window": 6, "allowed": 2}),
                ({"congestion_window": 3, "receive_window": 9, "in_flight": 5}, {"window": 3, "allowed": 0}),
                ({"congestion_window": 7, "receive_window": 0, "in_flight": 0}, {"window": 0, "allowed": 0}),
            ],
            [
                [
                    "The receiver advertises six bytes while congestion control permits ten.",
                    "The effective window is the smaller value six.",
                    "Four bytes are already in flight, leaving two additional bytes.",
                ],
                [
                    "Congestion control provides the smaller limit of three.",
                    "Five bytes remain in flight, exceeding that current limit.",
                    "Clamp the additional allowance to zero rather than returning negative two.",
                ],
            ],
            "O(1) bounded comparisons and arithmetic",
            "O(1) scalar state and output",
            [
                "Choose the smaller of two bounded integer windows.",
                "Subtract the in-flight byte count once.",
                "Apply one zero clamp and return two scalar fields, independent of the represented byte volume.",
            ],
        ),
        "Additional sending must respect both the effective window and bytes already in flight.",
        "A large receive window makes congestion control irrelevant to the sender.",
        [TCP, QUIC],
    )
    add(
        "networks-resilient-protocols",
        "Retries, idempotency keys and ambiguous outcomes",
        "expert",
        [
            "A network timeout means a caller did not obtain the expected result in time; it does not prove that the remote operation never happened. Retrying a side-effecting operation can therefore apply it twice. An idempotency protocol identifies repeated attempts at one logical operation and defines how their payloads and results relate.",
            "Ambiguous outcomes are normal when a request can be processed before its response is lost. A caller needs a way to retry safely or query the result. Backoff and jitter reduce synchronized retry pressure, while attempt budgets and deadlines prevent retries from creating unbounded additional work during an outage.",
            "The exercise records each operation key with its requested credit amount. A new key applies the credit once; the same key and amount replays without changing the balance; the same key with a different amount reports conflict. The model assumes serialized atomic storage and unlimited key retention, so it isolates the deduplication invariant.",
            "Use idempotency keys for a clearly scoped logical operation whose repeated attempts should share a result. Persist the key and side effect atomically or an intervening crash can reopen a duplicate-application window. Define retention and tenant scope explicitly, and require the caller to reuse a key only for the same operation.",
            "Deduplication adds storage and lookup work, and finite retention limits the interval over which the guarantee holds. Retries can improve success probability under transient failure while amplifying overload. A failure detector based on timeouts offers suspicion, not certainty that a remote process is permanently dead.",
            "Naturally idempotent state assignment, conditional updates with versions, durable operation logs and reconciliation offer different ways to handle repeats. Exactly-once claims require a defined boundary and failure model. Choosing a transport with reliable bytes does not automatically make an application side effect exactly once.",
            "Do not apply the amount before checking the key, and do not accept a changed payload under a reused key. Recording a key separately from the state update is insufficient under crashes unless the storage protocol makes the pair atomic. The exercise’s in-memory serialized assumption must be replaced by durable transactional behavior where required.",
            "Job APIs, provisioning systems and remote command protocols often store operation IDs and results for later lookup. Telemetry should distinguish original attempts from retries so that a rising request count is not mistaken for useful throughput. Recovery design includes result replay, retention expiry and reconciliation after uncertain failures.",
            "Trace a duplicate request and a conflicting key reuse, then describe a crash between deduplication and side effect. Explain why a timeout is ambiguous, choose a bounded retry policy and state the scope in which the application can honestly claim duplicate suppression.",
        ],
        spec(
            m.idempotent_credits,
            'Read JSON events containing at most 1000 [operation_key,nonnegative_integer_amount] requests, with amounts <=1000000. Process in order, starting balance zero. A new key applies its amount; an identical key/amount replays without a change; a different amount under the same key conflicts without a change. Return balance and replies "applied", "replayed" or "conflict". Storage is assumed atomic, serialized and retained for the entire batch.',
            [
                (
                    {"events": [["a", 5], ["a", 5], ["a", 7], ["b", 2]]},
                    {"balance": 7, "replies": ["applied", "replayed", "conflict", "applied"]},
                ),
                ({"events": [["zero", 0], ["zero", 0]]}, {"balance": 0, "replies": ["applied", "replayed"]}),
                ({"events": []}, {"balance": 0, "replies": []}),
            ],
            [
                [
                    "Apply key a once for five; its repeated identical request only replays.",
                    "Reject the changed amount seven under key a as a conflict.",
                    "Apply independent key b for two, producing balance seven.",
                ],
                [
                    "A new zero-amount operation is still recorded as applied.",
                    "The same key and zero amount identifies the same logical operation.",
                    "Replay it without another state change and keep the balance zero.",
                ],
            ],
            "O(n) expected deduplication work for n requests",
            "O(u+n) retained unique keys and returned reply trace",
            [
                "Each request checks its key with expected constant-time dictionary access.",
                "At most one record is stored for each of u unique keys.",
                "Returning n classifications adds linear output space; no retry timer or actual network work is simulated.",
            ],
        ),
        "A retry can represent an already-applied operation, so duplicate suppression must cover the side effect atomically.",
        "A client timeout proves the remote side effect did not happen.",
        [HTTP],
    )
    add(
        "networks-network-diagnosis",
        "Path MTU budgets and evidence-driven diagnosis",
        "expert",
        [
            "A path’s maximum transmission unit is constrained by the smallest relevant link MTU along that path. Packets larger than the path budget need appropriate sender or protocol handling; behavior depends on the address family and fragmentation rules. A packet-size mismatch is one possible explanation for failures that affect large transfers while small probes succeed.",
            "Encapsulation can reduce the inner packet budget even when every physical link retains its original MTU. If discovery signals are blocked or mishandled, a sender can continue attempting packets too large for the path. Diagnosis must distinguish this hypothesis from DNS failures, connection refusal, retransmission caused by congestion and application timeouts.",
            "The exercise takes explicit link MTUs, selects their minimum and reports which full packet sizes exceed it. Equality fits the stipulated budget. It does not calculate fragment counts, send probes, inspect ICMP messages or diagnose a live path; its output is evidence about the supplied accounting assumptions only.",
            "Use a path-budget calculation when a known route or tunnel overhead makes packet size a plausible issue. Real investigation should identify the measurement boundary and the actual protocol behavior before changing interface settings. Small successful requests do not establish that all packet sizes or all return paths work.",
            "Reducing packet size can avoid one bottleneck but increases per-payload packet overhead and may conceal a discovery problem. Larger MTUs can improve efficiency on supported paths while creating interoperability and operational constraints. A setting that works within one datacenter segment may not fit an external or tunneled path.",
            "Packetization-layer path MTU discovery tests delivery at the transport or application boundary; classical mechanisms use network feedback according to protocol rules. Packet captures, interface counters and controlled size probes provide different observations. Triangulate evidence rather than assuming every retransmission proves an MTU black hole.",
            "Compare full packet sizes at the same layer as the MTU, not application payload bytes against a link budget without adding headers. Use the minimum across the path, preserve packet indices in the report and treat an exactly equal size as fitting. This exercise requires a nonempty path so that the bottleneck is defined.",
            "Incident analysis should proceed through name resolution, route and link reachability, transport establishment, security negotiation and application behavior as evidence warrants. A failed later stage can coexist with a working earlier stage. Keep the observed symptom, the proposed mechanism and the verification experiment distinct.",
            "Calculate the bottleneck for a tunneled path and identify oversized packets. Explain which additional observations would support or refute an MTU hypothesis, distinguish IPv4 and IPv6 fragmentation responsibilities, and avoid presenting a synthetic calculation as a completed diagnosis of an actual network.",
        ],
        spec(
            m.mtu_analysis,
            "Read JSON path_mtus (1..100 positive integer MTUs) and packet_sizes (0..1000 nonnegative full packet sizes at the same accounting layer). Return path_mtu as the minimum link MTU and oversized as zero-based indices whose size is strictly larger. Header and tunnel overhead must already be included in packet_sizes or reflected in the supplied MTU values. No fragmentation or live probing is simulated.",
            [
                (
                    {"path_mtus": [1500, 1400, 9000], "packet_sizes": [1400, 1401, 100]},
                    {"path_mtu": 1400, "oversized": [1]},
                ),
                ({"path_mtus": [1280], "packet_sizes": [1280, 1281, 0]}, {"path_mtu": 1280, "oversized": [1]}),
                ({"path_mtus": [1500], "packet_sizes": []}, {"path_mtu": 1500, "oversized": []}),
            ],
            [
                [
                    "Compare all link budgets and find the minimum 1400.",
                    "A packet of 1400 fits exactly while 1401 exceeds the path budget.",
                    "Report only packet index one as oversized.",
                ],
                [
                    "The sole path budget is 1280.",
                    "An exactly 1280-byte packet fits and a 1281-byte packet does not.",
                    "The zero-byte accounting entry also fits, leaving oversized index one.",
                ],
            ],
            "O(r+n) comparisons for r path links and n packets",
            "O(n) worst-case oversized-index output; O(1) live minimum",
            [
                "Finding the minimum scans each of r link MTUs once.",
                "Testing all packet sizes performs n comparisons against that minimum.",
                "At most n indices are retained, so total work is O(r+n) with output space O(n).",
            ],
        ),
        "The smallest relevant path budget determines whether a supplied full packet size fits without additional handling.",
        "If a small packet succeeds, packet size cannot explain any larger transfer failure.",
        [IP, {"title": "RFC 1191: path MTU discovery", "url": "https://www.rfc-editor.org/rfc/rfc1191.html"}],
    )
    return out
