"""Minimum spanning tree blitz: exact MST weight, fast.

Input: "n m", then m lines "u v w" (undirected, 0-based, loops and
repeated edges allowed, 0 <= w < 2**62, n <= 50000, m <= 100000).
Read from /input/<id>.in in grading, or stdin for local checks.
Output: one integer, the exact MST total weight (it can pass 2**63),
or -1 when the graph is not connected. One vertex answers 0.

Method: Kruskal. All integers are parsed in one C-speed pass, then
edges are sorted by weight with the built-in sort and a union-find
(path halving, union by size, finds inlined) accepts edges until the
tree is complete. With giant weights each edge is packed into one int,
(w << 32) | (u << 16) | v -- vertex ids fit in 16 bits at n <= 50000 --
so the sort compares single ints instead of tuples; with small weights
(many equal) plain (w, u, v) tuples sorted by weight win instead,
because the scan then unpacks for free. Either way weights stay exact
Python ints, so values near 2**62 sort and sum precisely where
float64 would merge them, and the total may pass 2**63.
"""

import os
import sys
from operator import itemgetter


def solve(data: bytes) -> bytes:
    nums = list(map(int, data.split()))
    if len(nums) < 2:
        return b""
    n, m = nums[0], nums[1]
    if n <= 1:
        return b"0\n"
    if m < n - 1:
        return b"-1\n"
    us = nums[2::3]
    vs = nums[3::3]
    ws = nums[4::3]
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1

    if n <= 65535 and ws and max(ws) >= 1 << 20:
        edges = [(w << 32) | (u << 16) | v
                 for u, v, w in zip(us, vs, ws) if u != v]
        edges.sort()
        for e in edges:
            ru = (e >> 16) & 65535
            rv = e & 65535
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += e >> 32
                taken += 1
                if taken == need:
                    break
    else:
        edges = [(w, u, v) for u, v, w in zip(us, vs, ws) if u != v]
        edges.sort(key=itemgetter(0))
        for w, u, v in edges:
            ru = u
            rv = v
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += w
                taken += 1
                if taken == need:
                    break
    if taken != need:
        return b"-1\n"
    return (str(total) + "\n").encode()


def main() -> None:
    if os.path.isdir("/input"):
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
        if names:
            os.makedirs("/output", exist_ok=True)
            for name in names:
                with open(os.path.join("/input", name), "rb") as f:
                    data = f.read()
                with open(os.path.join("/output", name[:-3] + ".out"), "wb") as f:
                    f.write(solve(data))
            return
    sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
