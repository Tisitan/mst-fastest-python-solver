"""Minimum spanning tree weights for one make.fun batch."""

import gc
import os
from _collections import defaultdict, deque
from _operator import ge, is_not, ne
from itertools import compress, repeat


# Reuse edge indices across graphs. Each map or compress consuming this
# list also has an input of length m, so it stops at the current graph.
INDICES = []


def edge_order(n, m, raw, left, right, groups):
    """Yield index batches with either one shared weight or a weight array."""
    step = max(1, m // 256)
    sample = raw[::step]
    distinct = len(set(sample))
    if distinct == 1 and raw.count(raw[0]) == m:
        yield range(m), int(raw[0]), None
        return
    if len(INDICES) < m:
        INDICES.extend(range(len(INDICES), m))
    if distinct * 4 < len(sample) * 3:
        # Group equal decimals before converting to integers. Consume the
        # appends in C without retaining their return values.
        buckets = defaultdict(list)
        targets = map(buckets.__getitem__, raw)
        deque(map(list.append, targets, INDICES), maxlen=0)
        for w in sorted(buckets, key=int):
            yield buckets[w], int(w), None
        return

    weights = list(map(int, raw))
    if m >= 4 * n:
        # The sample determines only the partition, never which edges to keep.
        sample = sorted(weights[::step])
        target = 5 * n // 4 if m < 7 * n else 2 * n
        pivot = sample[len(sample) * target // m]
        light = list(compress(INDICES, map(ge, repeat(pivot), weights)))
        light.sort(key=weights.__getitem__)
        yield light, 0, weights
        # Every processed edge is now internal. Distinct defaults retain
        # edges between unseen vertices, including harmless self-loops.
        get = groups.get
        crossing = map(is_not, map(get, left), map(get, right, repeat(False)))
        heavy = list(compress(INDICES, crossing))
        heavy.sort(key=weights.__getitem__)
        yield heavy, 0, weights
    else:
        order = INDICES[:m]
        order.sort(key=weights.__getitem__)
        yield order, 0, weights


def merge_groups(n, m, fields):
    # Decimal vertex names are canonical. Map each directly to its component.
    left = fields[::3]
    right = fields[1::3]
    groups = {}
    get = groups.get
    total = 0
    # Missing entries represent singletons until their first real union.
    for order, value, weights in edge_order(n, m, fields[2::3], left, right, groups):
        for i in order:
            u = left[i]
            v = right[i]
            a = get(u)
            b = get(v)
            if a is None:
                if u == v:
                    continue
                if b is None:
                    groups[u] = groups[v] = a = [u, v]
                else:
                    groups[u] = a = b
                    b.append(u)
            elif a is b:
                continue
            elif b is None:
                groups[v] = a
                a.append(v)
            else:
                # Relabel the smaller component. Each moved vertex at
                # least doubles the size of its component.
                if len(a) < len(b):
                    a, b = b, a
                a.extend(b)
                for vertex in b:
                    groups[vertex] = a
            total += value if weights is None else weights[i]
            if len(a) == n:
                return total
    return -1


def mst(n, m, fields):
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    if n == 2:
        crossing = map(ne, fields[::3], fields[1::3])
        return min(map(int, compress(fields[2::3], crossing)), default=-1)
    if m >= n:
        return merge_groups(n, m, fields)

    # At n-1 edges, any cycle rules out a tree. Otherwise all edges count.
    left = map(int, fields[::3])
    right = map(int, fields[1::3])
    # All links come from this one list, so each vertex has a unique
    # representative object. Shorten paths by skipping alternate parents.
    parent = list(range(n))
    for u, v in zip(left, right):
        u = parent[u]
        v = parent[v]
        while (a := parent[u]) is not u:
            parent[u] = parent[a]
            u = parent[u]
        while (b := parent[v]) is not v:
            parent[v] = parent[b]
            v = parent[v]
        if u is v:
            return -1
        parent[u] = v
    return sum(map(int, fields[2::3]))


def solve(source):
    count = int(source.readline())
    answers = []
    pending = b""
    for _ in range(count):
        if not pending:
            pending = source.readline()
        header, _, pending = pending.partition(b"\n")
        n, m = map(int, header.split())
        # A contest edge occupies at most 21 bytes. Read through a newline
        # so the unsplit suffix always contains complete lines.
        if len(pending) < 21 * m:
            pending += source.read(21 * m - len(pending)) + source.readline()
        fields = pending.split(None, 3 * m)
        if len(fields) < 3 * m:
            # Longer decimal weights outside the contest bounds.
            fields = (pending + source.read()).split(None, 3 * m)
        pending = fields.pop() if len(fields) > 3 * m else b""
        answers.append(str(mst(n, m, fields)))
        del fields
    return "\n".join(answers) + "\n"


def main():
    gc.disable()  # All per-graph structures are acyclic.
    inputs = os.getenv("MAKEFUN_INPUT_DIR", "/input")
    outputs = os.getenv("MAKEFUN_OUTPUT_DIR", "/output")
    name, = os.listdir(inputs)
    with open(os.path.join(inputs, name), "rb") as source:
        result = solve(source)
    with open(os.path.join(outputs, name[:-3] + ".out"), "w", encoding="utf-8") as dest:
        dest.write(result)


if __name__ == "__main__":
    main()
