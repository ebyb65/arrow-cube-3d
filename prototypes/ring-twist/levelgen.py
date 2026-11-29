"""Ring Twist level generator + exact solver (BFS over whole-drag twists).
Usage: python3 -I levelgen.py > levels.json
Model (same as game.js):
  rings[r][i] = colour index or -1 (empty). offset o_r: tile i of ring r sits at spoke (i+o_r)%S.
  One twist = drag one ring by k steps (1..S-1, either way); linked rings turn with it; locked rings can't turn.
  After each twist every spoke whose tiles are all the same colour (no empties) clears.
  Win = every tile cleared. par = fewest twists (BFS)."""
import json, random, sys
from collections import deque

def clear(rings, offs, S):
    R = len(rings); rings = [row[:] for row in rings]; n = 0
    while True:
        hit = False
        for p in range(S):
            cols = [rings[r][(p - offs[r]) % S] for r in range(R)]
            if cols[0] >= 0 and all(c == cols[0] for c in cols):
                for r in range(R): rings[r][(p - offs[r]) % S] = -1
                hit = True; n += 1
        if not hit: return rings, n

def groups(lv):
    """movable units: list of ring-index tuples that turn together"""
    R = len(lv['rings']); seen = set(); out = []
    links = lv.get('links', [])
    for r in range(R):
        if r in seen or r in lv.get('locked', []): continue
        g = {r}
        for a, b in links:
            if a in g or b in g: g |= {a, b}
        seen |= g; out.append(tuple(sorted(g)))
    return out

def key(rings, offs):
    return (tuple(tuple(x) for x in rings), tuple(offs))

def solve(lv, limit=200000):
    S = lv['S']; R = len(lv['rings'])
    start = ([row[:] for row in lv['rings']], [0]*R)
    if any(c >= 0 for c in sum(clear(start[0], start[1], S)[0], [])) is False: return 0, []
    units = groups(lv)
    q = deque([(start[0], start[1], [])]); seen = {key(*start)}
    while q:
        rings, offs, path = q.popleft()
        for u in units:
            for k in range(1, S):
                no = offs[:]
                for r in u: no[r] = (no[r] + k) % S
                nr, _ = clear(rings, no, S)
                kk = key(nr, no)
                if kk in seen: continue
                seen.add(kk)
                np = path + [[u[0], k]]
                if all(c < 0 for row in nr for c in row): return len(np), np
                q.append((nr, no, np))
                if len(seen) > limit: return None, None
    return None, None

def make(R, S, colours, locked=(), links=(), dup=0, seed=0, scramble=None):
    """each ring gets one tile of every colour group at random free positions;
    the solver decides whether (and in how many twists) it can be cleared"""
    rnd = random.Random(seed)
    palette = list(range(colours)) + [rnd.randrange(colours) for _ in range(dup)]
    rings = []
    for r in range(R):
        row = [-1]*S
        for c, pos in zip(palette, rnd.sample(range(S), len(palette))): row[pos] = c
        rings.append(row)
    for a, b in links:  # linked rings carry the same pattern, shifted, so they can line up together
        d = rnd.randrange(S)
        rings[b] = [rings[a][(i - d) % S] for i in range(S)]
    return {'S': S, 'rings': rings, 'locked': list(locked), 'links': [list(l) for l in links]}

def ok_start(lv):
    _, n = clear(lv['rings'], [0]*len(lv['rings']), lv['S'])
    return n == 0

SPECS = [
 # (R, S, colours, locked, links, dup, par range, tip)
 (2, 4, 1, (), (), 0, (1, 1), 'tut'),
 (2, 4, 2, (), (), 0, (2, 2), ''),
 (2, 6, 3, (), (), 0, (2, 3), ''),
 (3, 6, 2, (), (), 0, (3, 4), 'three'),
 (3, 6, 3, (), (), 0, (3, 5), ''),
 (3, 8, 3, (), (), 0, (4, 5), ''),
 (3, 6, 3, (1,), (), 0, (3, 4), 'lock'),
 (3, 8, 4, (0,), (), 0, (4, 6), ''),
 (3, 6, 3, (), ((0, 2),), 0, (3, 4), 'link'),
 (3, 8, 4, (), ((1, 2),), 0, (4, 6), ''),
 (4, 6, 3, (), (), 0, (5, 6), 'four'),
 (4, 8, 4, (), (), 0, (5, 7), ''),
 (4, 8, 4, (2,), ((0, 1),), 0, (5, 7), ''),
 (4, 8, 4, (), ((1, 3),), 1, (5, 7), ''),
 (4, 8, 5, (0,), ((2, 3),), 0, (6, 8), ''),
]

if __name__ == '__main__':
    out = []
    for n, (R, S, c, lk, ln, dup, (lo, hi), tip) in enumerate(SPECS, 1):
        for seed in range(1, 400):
            lv = make(R, S, c, lk, ln, dup, seed=n*10000+seed, scramble=10)
            if not ok_start(lv): continue
            par, path = solve(lv)
            if par is None or not (lo <= par <= hi): continue
            lv.update(n=n, par=par, solution=path, tip=tip, seed=n*10000+seed)
            out.append(lv); print(f'level {n}: R{R} S{S} colours {c} par {par}', file=sys.stderr); break
        else:
            sys.exit(f'no level for spec {n}')
    json.dump(out, sys.stdout)
