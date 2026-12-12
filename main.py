"""64-Maze Blitz: fastest Python 3.13 exact shortest-path solver.

Reads a batch of 2D grid mazes from /input/<id>.in (the only file in /input)
and writes one line per maze to /output/<id>.out: the minimum number of
4-directional steps from 'S' to 'E', or -1 when unreachable.

Two strategies, chosen per maze:
  * bit-parallel BFS -- the whole grid is one Python int (one bit per cell, one
    wall column of padding per row so the four shift directions never wrap).
    A whole BFS layer is four shifts + mask + OR, all in C, so it wins on open,
    short-path grids where a scalar BFS would fan out over thousands of cells.
  * plain deque BFS on a flat, border-padded grid -- visits each open cell once,
    so it wins on long, thin corridor mazes where a bitset BFS would spend one
    full layer per corridor step.

The choice is made on the open-cell fraction: dense grids take the bitset, thin
ones the deque.
"""

import sys
import os
import glob
from collections import deque

# Translation tables (built once):
#   _TRANS: '#' (35) -> ASCII '0', everything else -> ASCII '1'  (for int(..., 2))
#   _TBL2 : '#' (35) -> byte 0,      everything else -> byte 1   (for the flat grid)
_TRANS = bytearray([49]) * 256
_TRANS[35] = 48
_TRANS = bytes(_TRANS)
_TBL2 = bytearray([1]) * 256
_TBL2[35] = 0
_TBL2 = bytes(_TBL2)

_S = 83  # ord('S')
_E = 69  # ord('E')

# Bit-parallel BFS gives up after this many layers; a maze whose shortest path
# is longer is corridor-shaped and goes to the deque solver instead.
_CAP = 1024


def _bitset_bfs(open_mask, s, e, W):
    """Exact shortest path via bit-parallel BFS, or None past _CAP layers."""
    goal = 1 << e
    cur = 1 << s
    if cur == goal:
        return 0
    visited = cur
    for steps in range(1, _CAP + 1):
        nxt = ((cur << 1) | (cur >> 1) | (cur << W) | (cur >> W)) & open_mask & ~visited
        if nxt & goal:
            return steps
        if nxt == 0:
            return -1
        visited |= nxt
        cur = nxt
    return None


def _deque_bfs(g, s, e, W):
    """Plain BFS on the flat, border-padded grid `g` (1=open, 0=wall)."""
    if s == e:
        return 0
    n = len(g)
    dist = [-1] * n
    dist[s] = 0
    dq = deque([s])
    while dq:
        u = dq.popleft()
        if u == e:
            return dist[u]
        du = dist[u] + 1
        v = u - 1
        if g[v] and dist[v] < 0:
            dist[v] = du
            dq.append(v)
        v = u + 1
        if g[v] and dist[v] < 0:
            dist[v] = du
            dq.append(v)
        v = u - W
        if g[v] and dist[v] < 0:
            dist[v] = du
            dq.append(v)
        v = u + W
        if g[v] and dist[v] < 0:
            dist[v] = du
            dq.append(v)
    return -1


def solve(data):
    """Parse one batch (T mazes) and return a list of T answers."""
    toks = data.split()
    T = int(toks[0])
    out = []
    idx = 1
    for _ in range(T):
        R = int(toks[idx])
        C = int(toks[idx + 1])
        idx += 2
        Wp = C + 1        # bitset row width: one padding wall column
        Wpad = C + 2      # flat-grid row width: border wall on both sides
        open_mask = 0
        sbit = ebit = -1
        spad = epad = -1
        g = bytearray((R + 2) * Wpad)
        for r in range(R):
            row = toks[idx + r]
            base = r * Wp
            pbase = (r + 1) * Wpad + 1
            cs = row.find(_S)
            ce = row.find(_E)
            if cs >= 0:
                sbit = base + cs
                spad = pbase + cs
            if ce >= 0:
                ebit = base + ce
                epad = pbase + ce
            open_mask |= int(row.translate(_TRANS)[::-1], 2) << base
            g[pbase:pbase + C] = row.translate(_TBL2)
        idx += R

        if sbit < 0 or ebit < 0:
            # Defensive: a maze with no 'S' or 'E' is trivially unsolvable.
            ans = -1
        elif open_mask.bit_count() * 3 > R * C * 2:
            # Dense grid (more than ~2/3 open): shortest paths are short, the
            # bitset wins.  Corridor mazes sit near half-open and go to deque.
            ans = _bitset_bfs(open_mask, sbit, ebit, Wp)
            if ans is None:
                ans = _deque_bfs(g, spad, epad, Wpad)
        else:
            ans = _deque_bfs(g, spad, epad, Wpad)
        out.append(ans)
    return out


def _main():
    files = glob.glob('/input/*') or glob.glob('input/*')
    if files:
        for inpath in files:
            with open(inpath, 'rb') as f:
                data = f.read()
            out = solve(data)
            blob = ''.join(str(v) + '\n' for v in out).encode('utf-8')
            if inpath.startswith('/input/'):
                outpath = '/output/' + inpath[len('/input/'):]
            elif inpath.startswith('input/'):
                outpath = 'output/' + inpath[len('input/'):]
            else:
                outpath = os.path.join(os.path.dirname(inpath), 'output.out')
            if outpath.endswith('.in'):
                outpath = outpath[:-3] + '.out'
            elif not outpath.endswith('.out'):
                outpath += '.out'
            outdir = os.path.dirname(outpath)
            if outdir:
                os.makedirs(outdir, exist_ok=True)
            with open(outpath, 'wb') as f:
                f.write(blob)
    else:
        data = sys.stdin.buffer.read()
        if data:
            out = solve(data)
            sys.stdout.buffer.write(''.join(str(v) + '\n' for v in out).encode('utf-8'))
            sys.stdout.buffer.flush()


if __name__ == '__main__':
    _main()
