"""Small relational exercises executed in the isolated Python/SQLite runtime."""


def relational_constraints(departments, employees):
    import sqlite3

    db = sqlite3.connect(":memory:")
    try:
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("CREATE TABLE departments(id INTEGER PRIMARY KEY)")
        db.execute(
            "CREATE TABLE employees(id INTEGER PRIMARY KEY, department INTEGER NOT NULL REFERENCES departments(id))"
        )
        try:
            db.executemany("INSERT INTO departments VALUES (?)", [(value,) for value in departments])
            db.executemany("INSERT INTO employees VALUES (?,?)", employees)
        except sqlite3.IntegrityError:
            return {"valid": False}
        return {"valid": True}
    finally:
        db.close()


def joined_rows(left, right, mode="inner"):
    import sqlite3

    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE l(id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
        db.execute("CREATE TABLE r(id INTEGER PRIMARY KEY, owner INTEGER NOT NULL, amount INTEGER)")
        db.executemany("INSERT INTO l VALUES (?,?)", left)
        db.executemany("INSERT INTO r VALUES (?,?,?)", right)
        if mode not in ("inner", "left"):
            raise ValueError("unknown join mode")
        join = "JOIN" if mode == "inner" else "LEFT JOIN"
        return [
            list(row)
            for row in db.execute(
                "SELECT l.id,l.name,r.amount FROM l " + join + " r ON r.owner=l.id ORDER BY l.id,r.id"
            )
        ]
    finally:
        db.close()


def modify_rows(initial, operations):
    import sqlite3

    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE people(id INTEGER PRIMARY KEY, name TEXT NOT NULL)")
        db.executemany("INSERT INTO people VALUES (?,?)", initial)
        rejected = 0
        for operation in operations:
            db.execute("SAVEPOINT request")
            try:
                if operation[0] == "insert":
                    db.execute("INSERT INTO people VALUES (?,?)", operation[1:])
                elif operation[0] == "update":
                    db.execute("UPDATE people SET name=? WHERE id=?", (operation[2], operation[1]))
                elif operation[0] == "delete":
                    db.execute("DELETE FROM people WHERE id=?", (operation[1],))
                else:
                    raise ValueError("unknown operation")
            except sqlite3.IntegrityError:
                db.execute("ROLLBACK TO request")
                rejected += 1
            finally:
                db.execute("RELEASE request")
        return {
            "rows": [list(row) for row in db.execute("SELECT id,name FROM people ORDER BY id")],
            "rejected": rejected,
        }
    finally:
        db.close()


def dependency_closure(attributes, dependencies):
    closure = set(attributes)
    changed = True
    while changed:
        changed = False
        for left, right in dependencies:
            if set(left) <= closure:
                before = len(closure)
                closure.update(right)
                changed = changed or len(closure) > before
    return sorted(closure)


def transaction_balance(initial, events):
    committed = initial
    pending = None
    for event in events:
        operation = event[0]
        if operation == "begin":
            if pending is not None:
                raise ValueError("transaction already active")
            pending = committed
        elif operation == "add":
            if pending is None:
                raise ValueError("no active transaction")
            pending += event[1]
        elif operation == "commit":
            if pending is None:
                raise ValueError("no active transaction")
            committed = pending
            pending = None
        elif operation in ("rollback", "crash"):
            pending = None
        else:
            raise ValueError("unknown transaction event")
    return {"balance": committed, "pending": pending}


def grouped_values(rows):
    import sqlite3

    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE measurements(category TEXT,value INTEGER)")
        db.executemany("INSERT INTO measurements VALUES (?,?)", rows)
        return [
            list(row)
            for row in db.execute(
                "SELECT category,COUNT(*),COUNT(value),SUM(value) FROM measurements GROUP BY category ORDER BY category"
            )
        ]
    finally:
        db.close()


def recursive_reachability(edges, start):
    import sqlite3

    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE edges(source INTEGER,destination INTEGER)")
        db.executemany("INSERT INTO edges VALUES (?,?)", edges)
        query = """WITH RECURSIVE reachable(vertex) AS (
          VALUES (?) UNION
          SELECT e.destination FROM edges e JOIN reachable r ON e.source=r.vertex
        ) SELECT vertex FROM reachable ORDER BY vertex"""
        return [row[0] for row in db.execute(query, (start,))]
    finally:
        db.close()


def window_ranks(rows):
    import sqlite3

    db = sqlite3.connect(":memory:")
    try:
        db.execute("CREATE TABLE scores(id INTEGER PRIMARY KEY,cohort TEXT,score INTEGER)")
        db.executemany("INSERT INTO scores VALUES (?,?,?)", rows)
        query = """SELECT id,
          RANK() OVER(PARTITION BY cohort ORDER BY score DESC),
          DENSE_RANK() OVER(PARTITION BY cohort ORDER BY score DESC),
          ROW_NUMBER() OVER(PARTITION BY cohort ORDER BY score DESC,id)
          FROM scores ORDER BY id"""
        return [list(row) for row in db.execute(query)]
    finally:
        db.close()


def composite_ranges(rows, queries):
    from bisect import bisect_left, bisect_right

    keys = sorted((category, score, identity) for identity, category, score in rows)
    output = []
    for category, low, high in queries:
        begin = bisect_left(keys, (category, low, -1))
        end = bisect_right(keys, (category, high, 10001))
        output.append([identity for _, _, identity in keys[begin:end]])
    return output


def equality_join_cost(left, right):
    from collections import Counter

    frequencies = Counter(right)
    return {
        "matches": sum(frequencies[value] for value in left),
        "nested_pair_checks": len(left) * len(right),
        "hash_build_and_probe_visits": len(left) + len(right),
    }


def snapshot_reads(versions, queries):
    output = []
    for snapshot, requested_key in queries:
        latest = -1
        result = None
        for committed_at, key, value in versions:
            if key == requested_key and latest < committed_at <= snapshot:
                latest = committed_at
                result = value
        output.append(result)
    return output


def committed_redo(initial, log):
    state = dict(initial)
    pending = {}
    for record in log:
        if record[0] == "put":
            _, transaction, key, value = record
            pending.setdefault(transaction, {})[key] = value
        elif record[0] == "commit":
            state.update(pending.pop(record[1], {}))
        else:
            raise ValueError("unknown log record")
    return {"state": state, "discarded": sorted(pending)}


def prepare_decision(participants, votes):
    if any(votes.get(name) not in (None, "yes", "no") for name in participants):
        raise ValueError("unknown vote")
    if any(votes.get(name) == "no" for name in participants):
        return "abort"
    if all(votes.get(name) == "yes" for name in participants):
        return "commit"
    return "undecided"


def replica_reads(primary, replicas, requests):
    nodes = {**replicas, "primary": primary}
    output = []
    for node, minimum_version in requests:
        record = nodes.get(node)
        if record is None:
            output.append({"status": "unavailable", "value": None})
        elif record["version"] < minimum_version:
            output.append({"status": "stale", "value": None})
        else:
            output.append({"status": "ok", "value": record["value"]})
    return output


def compact_runs(runs):
    newest = {}
    for run in runs:
        for key, value in run:
            if key not in newest:
                newest[key] = value
    return [[key, value] for key, value in sorted(newest.items()) if value is not None]


def tag_associations(documents):
    entries = {(tag, document["_id"]) for document in documents for tag in document.get("tags", [])}
    return [[tag, identity] for tag, identity in sorted(entries)]


def restore_rehearsal(rows, updates):
    import sqlite3

    source = sqlite3.connect(":memory:")
    snapshot = sqlite3.connect(":memory:")
    recovered = sqlite3.connect(":memory:")
    try:
        source.execute("CREATE TABLE records(id INTEGER PRIMARY KEY,value INTEGER NOT NULL)")
        source.executemany("INSERT INTO records VALUES (?,?)", rows)
        source.commit()
        before = [list(row) for row in source.execute("SELECT id,value FROM records ORDER BY id")]
        source.backup(snapshot)
        for identity, value in updates:
            source.execute("UPDATE records SET value=? WHERE id=?", (value, identity))
        source.commit()
        after = [list(row) for row in source.execute("SELECT id,value FROM records ORDER BY id")]
        snapshot.backup(recovered)
        restored = [list(row) for row in recovered.execute("SELECT id,value FROM records ORDER BY id")]
        return {"before": before, "after_mutation": after, "restored": restored}
    finally:
        recovered.close()
        snapshot.close()
        source.close()
