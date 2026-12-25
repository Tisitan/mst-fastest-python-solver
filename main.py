"""Minimum spanning tree weights for one make.fun batch."""

import gc
import os
from _collections import defaultdict, deque
from _operator import ge, ne
from itertools import compress, repeat


VERTICES = [str(i).encode() for i in range(4000)]


def edge_order(n, m, raw, left, right, groups):
    """Yield index batches with either one shared weight or a weight array."""
    sample = raw[::max(1, m // 384)]
    if len(set(sample)) * 4 < len(sample) * 3:
        # Group equal decimals before converting to integers. Consume the
        # appends in C without retaining their return values.
        buckets = defaultdict(list)
        targets = map(buckets.__getitem__, raw)
        deque(map(list.append, targets, range(m)), maxlen=0)
        for w in sorted(buckets, key=int):
            yield buckets[w], int(w), None
        return

    weights = list(map(int, raw))
    if m >= 4 * n:
        # The sample determines only the partition, never which edges to keep.
        sample = sorted(map(int, sample))
        pivot = sample[len(sample) * 3 * n // (2 * m)]
        light = list(compress(range(m), map(ge, repeat(pivot), weights)))
        light.sort(key=weights.__getitem__)
        yield light, 0, weights
        # After the light edges, only edges crossing components still matter.
        heavy = [i for i, w in enumerate(weights)
                 if w > pivot and groups[left[i]] is not groups[right[i]]]
        heavy.sort(key=weights.__getitem__)
        yield heavy, 0, weights
    else:
        yield sorted(range(m), key=weights.__getitem__), 0, weights


def merge_groups(n, m, fields):
    # Decimal vertex names are canonical. Map each directly to its component.
    left = fields[::3]
    right = fields[1::3]
    groups = {v: [v] for v in VERTICES[:n]}
    total = 0
    for order, value, weights in edge_order(n, m, fields[2::3], left, right, groups):
        for i in order:
            a = groups[left[i]]
            b = groups[right[i]]
            if a is b:
                continue
            # Move only the smaller side. Each moved vertex at least
            # doubles its component size, so it moves at most log2(n) times.
            if len(a) < len(b):
                a, b = b, a
            total += value if weights is None else weights[i]
            a.extend(b)
            if len(a) == n:
                return total
            for v in b:
                groups[v] = a
    return -1


def mst(n, m, fields):
    if n == 1:
        return 0
    if m < n - 1:
        return -1
    if n == 2:
        crossing = map(ne, fields[::3], fields[1::3])
        return min(map(int, compress(fields[2::3], crossing)), default=-1)
    if m >= 2 * n:
        return merge_groups(n, m, fields)

    # With exactly n-1 edges, every edge must be used, in any order.
    weights = list(map(int, fields[2::3]))
    left = list(map(int, fields[::3]))
    right = list(map(int, fields[1::3]))
    order = range(m) if m == n - 1 else sorted(range(m), key=weights.__getitem__)
    # A root stores its negative size. Attaching the smaller tree to the
    # larger bounds the height by floor(log2(n)).
    parent = [-1] * n
    total = 0
    for i in order:
        u = left[i]
        v = right[i]
        while (a := parent[u]) >= 0:
            u = a
        while (b := parent[v]) >= 0:
            v = b
        if u == v:
            continue
        total += weights[i]
        if a + b == -n:
            return total
        if a < b:
            parent[u] = a + b
            parent[v] = u
        else:
            parent[v] = a + b
            parent[u] = v
    return -1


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
