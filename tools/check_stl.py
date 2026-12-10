#!/usr/bin/env python3
"""
Check STL files the way a slicer will read them.

For each file: triangle count, size, whether it sits on the bed (lowest z = 0),
and whether it is watertight - every edge shared by exactly two triangles,
running in opposite directions. "bad edges 0" means a clean, closed solid.

Usage:  .venv/bin/python tools/check_stl.py *.stl
Exit code 1 if any file has bad edges or does not sit on the bed.
"""

import collections   # for counting edges
import struct        # for reading the binary STL format
import sys


def check(path):
    data = open(path, "rb").read()
    n = struct.unpack("<I", data[80:84])[0]
    edges = collections.Counter()
    lo, hi = [float("inf")] * 3, [float("-inf")] * 3
    for i in range(n):
        v = struct.unpack("<12f", data[84 + 50 * i: 84 + 50 * i + 48])
        corners = [v[3 + 3 * j: 6 + 3 * j] for j in range(3)]   # skip the normal
        for p in corners:
            for k in range(3):
                lo[k], hi[k] = min(lo[k], p[k]), max(hi[k], p[k])
        for j in range(3):
            edges[(corners[j], corners[(j + 1) % 3])] += 1
    bad = sum(1 for e, c in edges.items() if c != 1 or edges.get((e[1], e[0])) != 1)
    on_bed = abs(lo[2]) < 1e-3
    size = " x ".join(f"{hi[k] - lo[k]:.0f}" for k in range(3))
    ok = bad == 0 and on_bed
    print(f"{'OK  ' if ok else 'FAIL'} {path}: {n} triangles, {size} mm, "
          f"bad edges {bad}, on bed {on_bed}")
    return ok


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: .venv/bin/python tools/check_stl.py FILE.stl [...]")
    results = [check(p) for p in sys.argv[1:]]
    sys.exit(0 if all(results) else 1)
