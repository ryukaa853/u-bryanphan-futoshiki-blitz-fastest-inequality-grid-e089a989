import os
import sys

# Futoshiki solver: bitmask domains (bit v set = value v still possible),
# queue-driven propagation (singletons leave their row/column; an inequality
# a < b trims b above min(a) and a below max(b)), hidden-single closure over
# only the rows/columns touched by a shrink, then MRV branching with an
# inequality-degree tie-break. Deterministic; values tried smallest first.

# For a < b: b keeps only values > min(a); a keeps only values < max(b).
GT_MASK = [~((1 << (v + 1)) - 1) for v in range(10)]  # keep > v
LT_MASK = [(1 << v) - 1 for v in range(10)]           # keep < v
STR = [str(i) for i in range(10)]

_STRUCTURE = {}


def structure(n):
    s = _STRUCTURE.get(n)
    if s is None:
        peers = [tuple([r * n + cc for cc in range(n) if cc != c]
                       + [rr * n + c for rr in range(n) if rr != r])
                 for r in range(n) for c in range(n)]
        units = ([tuple(r * n + c for c in range(n)) for r in range(n)]
                 + [tuple(r * n + c for r in range(n)) for c in range(n)])
        row_of = [i // n for i in range(n * n)]
        col_of = [n + i % n for i in range(n * n)]
        s = (peers, units, row_of, col_of)
        _STRUCTURE[n] = s
    return s


def solve(n, givens, ineq):
    """givens: N*N ints (0=empty). ineq: (a, b) cell indices with a < b."""
    m = n * n
    peers, units, row_of, col_of = structure(n)
    gt = [[] for _ in range(m)]  # gt[a]: cells that must exceed a
    lt = [[] for _ in range(m)]  # lt[b]: cells that must be below b
    deg = [0] * m
    for a, b in ineq:
        gt[a].append(b)
        lt[b].append(a)
        deg[a] += 1
        deg[b] += 1
    gt = [tuple(x) for x in gt]
    lt = [tuple(x) for x in lt]
    full = (1 << (n + 1)) - 2  # bits 1..n
    dom0 = [full] * m
    for i, v in enumerate(givens):
        if v:
            dom0[i] = 1 << v

    def prop(dom, stack, mark, pending):
        # Shrink domains; mark rows/columns of shrunk cells for the
        # hidden-single scan (pending holds each marked unit once).
        while stack:
            i = stack.pop()
            d = dom[i]
            if d == 0:
                return False
            if d & (d - 1) == 0:  # singleton leaves its row and column
                for p in peers[i]:
                    dp = dom[p]
                    if dp & d:
                        dp &= ~d
                        if dp == 0:
                            return False
                        dom[p] = dp
                        stack.append(p)
                        u = row_of[p]
                        if not mark[u]:
                            mark[u] = 1
                            pending.append(u)
                        u = col_of[p]
                        if not mark[u]:
                            mark[u] = 1
                            pending.append(u)
            g = gt[i]
            if g:
                keep = GT_MASK[(d & -d).bit_length() - 1]
                for nb in g:
                    nd = dom[nb] & keep
                    if nd != dom[nb]:
                        if nd == 0:
                            return False
                        dom[nb] = nd
                        stack.append(nb)
                        u = row_of[nb]
                        if not mark[u]:
                            mark[u] = 1
                            pending.append(u)
                        u = col_of[nb]
                        if not mark[u]:
                            mark[u] = 1
                            pending.append(u)
            l = lt[i]
            if l:
                keep = LT_MASK[d.bit_length() - 1]
                for nb in l:
                    nd = dom[nb] & keep
                    if nd != dom[nb]:
                        if nd == 0:
                            return False
                        dom[nb] = nd
                        stack.append(nb)
                        u = row_of[nb]
                        if not mark[u]:
                            mark[u] = 1
                            pending.append(u)
                        u = col_of[nb]
                        if not mark[u]:
                            mark[u] = 1
                            pending.append(u)
        return True

    def search(dom, seed):
        if seed >= 0:
            mark = bytearray(2 * n)
            pending = [row_of[seed], col_of[seed]]
            mark[pending[0]] = 1
            mark[pending[1]] = 1
            stack = [seed]
        else:
            mark = bytearray(b"\x01" * (2 * n))
            pending = list(range(2 * n))
            stack = list(range(m))
        if not prop(dom, stack, mark, pending):
            return None
        # Hidden singles: a value with one home in a row/column goes there.
        # Only units touched since the parent node can gain one.
        while pending:
            assigned = []
            for uid in pending:
                mark[uid] = 0
                once = 0
                twice = 0
                for i in units[uid]:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                if once != full:  # a value has no home in this unit
                    return None
                singles = once & ~twice
                while singles:
                    bit = singles & -singles
                    singles ^= bit
                    for i in units[uid]:
                        if dom[i] & bit:
                            if dom[i] != bit:
                                dom[i] = bit
                                assigned.append(i)
                                mark[row_of[i]] = 1
                                mark[col_of[i]] = 1
                            break
            if not assigned:
                break
            pending = [u for u in range(2 * n) if mark[u]]
            if not prop(dom, assigned, mark, pending):
                return None
        # MRV branch, inequality degree breaks ties.
        best = -1
        best_cnt = 99
        best_deg = -1
        for i, d in enumerate(dom):
            c = d.bit_count()
            if 1 < c < best_cnt or (c == best_cnt and deg[i] > best_deg):
                best_cnt = c
                best = i
                best_deg = deg[i]
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[best] = bit
            res = search(nd, best)
            if res is not None:
                return res
        return None

    sol = search(dom0, -1)
    return [d.bit_length() - 1 for d in sol]


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out_lines = []
    append = out_lines.append
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        m = n * n
        givens = nums[pos:pos + m]
        pos += m
        ineq = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineq.append((r1 * n + c1, r2 * n + c2))
        grid = solve(n, givens, ineq)
        for r in range(n):
            append(" ".join(map(STR.__getitem__, grid[r * n:(r + 1) * n])))
    return "\n".join(out_lines) + "\n"


def main():
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join("/input", name), "rb") as fh:
            data = fh.read()
        result = run(data)
        os.makedirs("/output", exist_ok=True)
        with open(os.path.join("/output", name[:-3] + ".out"), "w") as fh:
            fh.write(result)
    else:
        sys.stdout.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
