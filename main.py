"""Exact minimum cover by branching on the least-supported uncovered item."""
import os


def solve(n, sets):
    full = (1 << n) - 1
    union = 0
    rows = []
    for row in sorted(set(sets), key=int.bit_count, reverse=True):
        if row and not any(row & other == row for other in rows):
            rows.append(row)
            union |= row
    if union != full:
        return -1

    groups = []
    for i in range(n):
        bit = 1 << i
        choices = [row for row in rows if row & bit]
        together = 0
        for row in choices:
            together |= row
        groups.append((bit, choices, together))
    groups.sort(key=lambda pair: len(pair[1]))

    remaining = full
    best = 0
    while remaining:
        take = max(rows, key=lambda row: (row & remaining).bit_count())
        remaining &= ~take
        best += 1

    seen = {}

    def search(mask, depth):
        nonlocal best
        if not mask:
            best = min(best, depth)
            return
        slots = best - depth - 1
        if slots <= 0 or seen.get(mask, n + 1) <= depth:
            return
        seen[mask] = depth
        if mask.bit_count() > slots * rows[0].bit_count():
            return
        # Packed items cannot share a row, so each needs a separate slot.
        available = mask
        choices = None
        for bit, candidates, together in groups:
            if available & bit:
                if choices is None:
                    choices = candidates
                available &= ~together
                slots -= 1
                if slots < 0:
                    return
                if not available:
                    break
        successors = {mask & ~row for row in choices}
        if 0 in successors:
            best = depth + 1
            return
        for rest in sorted(successors, key=int.bit_count):
            search(rest, depth + 1)

    search(full, 0)
    return best


def run():
    folder = os.getenv('MAKEFUN_INPUT_DIR', '/input')
    name = os.listdir(folder)[0]
    with open(os.path.join(folder, name), 'rb') as stream:
        values = iter(map(int, stream.read().split()))
    results = []
    for _ in range(next(values)):
        n, count = next(values), next(values)
        sets = []
        for _ in range(count):
            row = 0
            for _ in range(next(values)):
                row |= 1 << next(values)
            sets.append(row)
        results.append(str(solve(n, sets)))
    dest = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    with open(os.path.join(dest, name[:-3] + '.out'), 'w', newline='\n') as stream:
        stream.write('\n'.join(results) + '\n')


if __name__ == '__main__':
    run()
