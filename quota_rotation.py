"""Construct exact rotations of workers among capacity-one stations."""

from collections import deque
from collections.abc import Mapping


def _perfect(edges):
    """Iterative alternating-path matching; positions are integer IDs."""
    size = len(edges)
    choice, owner = [-1] * size, [-1] * size
    for start in range(size):
        queue = deque([start])
        predecessor = {}
        while queue:
            worker = queue.popleft()
            for station in edges[worker]:
                if station in predecessor:
                    continue
                predecessor[station] = worker
                if owner[station] >= 0:
                    queue.append(owner[station])
                    continue
                while station >= 0:
                    worker = predecessor[station]
                    old = choice[worker]
                    owner[station] = worker
                    choice[worker] = station
                    station = old
                break
            else:
                continue
            break
        else:
            raise RuntimeError("internal invariant: no supported perfect matching")
    return choice


def rotation(rows, slots):
    """Return (duration, assignment) runs that realize exact integer quotas.

    rows[i] maps station labels to the number of slots required by worker i.
    Every row must sum to slots. Each station can accommodate at most one
    worker in each slot. Use equal-key labels only for the same station.
    """
    if type(slots) is not int or slots < 1:
        raise ValueError("slots must be a positive integer")
    ids, edges, spare = {}, [], []
    for row in rows:
        if not isinstance(row, Mapping):
            raise TypeError("each row must be a mapping")
        demands = {}
        for station, amount in row.items():
            if type(amount) is not int or amount < 0:
                raise ValueError("quotas must be nonnegative integers")
            if amount == 0:
                continue
            if station not in ids:
                ids[station] = len(ids)
                spare.append(slots)
            j = ids[station]
            spare[j] -= amount
            if spare[j] < 0:
                raise ValueError("station exceeds its capacity")
            demands[j] = amount
        if sum(demands.values()) != slots:
            raise ValueError("each worker must be assigned for the whole period")
        edges.append(demands)
    count = len(edges)
    if count == 0:
        return [(slots, ())]
    names = list(ids)
    # Give all unused station time to dummy workers. This makes a square
    # table without introducing fractional quotas or a dense zero matrix.
    j = 0
    while len(edges) < len(names):
        demands = {}
        remaining = slots
        while remaining:
            while spare[j] == 0:
                j += 1
            take = min(remaining, spare[j])
            demands[j] = take
            spare[j] -= take
            remaining -= take
        edges.append(demands)
    result = []
    remaining = slots
    while remaining:
        assigned = _perfect(edges)
        duration = min(row[s] for row, s in zip(edges, assigned))
        choice = tuple(names[j] for j in assigned[:count])
        if result and result[-1][1] == choice:
            result[-1] = (result[-1][0] + duration, choice)
        else:
            result.append((duration, choice))
        for row, s in zip(edges, assigned):
            row[s] -= duration
            if not row[s]:
                del row[s]
        remaining -= duration
    return result
