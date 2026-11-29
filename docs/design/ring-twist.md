# Ring Twist: one-page design (game #3, prototype stage)

Owner: Lena (design, QA, ideas) · 29 Nov 2026 · CEO approved the pick 28 Nov.
Status: private web prototype only. Real development starts after Arrow Cube 3D reaches production (one game at a time).

## The rule in one sentence
**Twist the rings until one colour lines up from the edge to the middle, and that line clears. Clear every tile to win.**

The bar is "readable in one glance" (Block Escape 3D was parked because rolling over edges was confusing). Everything is flat 2D: concentric rings around a hub, the hub shows how many tiles are left.

## Board
- 2 to 4 rings around a centre hub; each ring is split into 4, 6 or 8 slots ("spokes").
- A slot is empty or holds a coloured tile. Every colour has one tile per ring, so it can always become a full line.
- Each colour also has a white shape (circle, square, triangle, diamond, star) so colour-blind players can match by shape.
- A **line** is one spoke: the slot under each other from the outer edge to the hub. When every ring shows the same colour on a spoke, the line flashes and clears (tiles become empty).

## Controls (touch-first)
- **Drag** a ring around the centre to turn it; it snaps to the nearest slot when you let go. One drag = one twist, however far.
- **Tap** a ring = turn it one slot clockwise (helps on small phones).
- While dragging, tiles that would clear get a white outline (preview), so the result is visible before you let go.
- Undo (unlimited, free), Restart, Levels. No timer, no lives, no fail state.

## Scoring
- Twists counter vs **par** (the fewest twists possible, found by a solver for every level).
- 3 stars = par, 2 stars = par + 1 or 2, 1 star = anything else. Stars are the only pressure.

## Two extra pieces (introduced one at a time)
- **Locked ring** (grey, padlock): cannot turn; line the others up with it. Tapping it shakes and says "Locked ring".
- **Linked rings** (gold): turning one turns the other gold ring by the same amount.
No other mechanics in the prototype. Ideas for later: one-way rings, ring with two colours per slot, a "daily ring" seeded puzzle.

## Level ramp (prototype, 15 levels, all solver-checked)
| Lv | Rings × slots | Colours | New thing | Par |
|---|---|---|---|---|
| 1 | 2 × 4 | 1 | Tutorial: drag a ring (animated hint) | 1 |
| 2 | 2 × 4 | 2 | | 2 |
| 3 | 2 × 6 | 3 | | 3 |
| 4 | 3 × 6 | 2 | Third ring | 3 |
| 5 | 3 × 6 | 3 | | 5 |
| 6 | 3 × 8 | 3 | 8 slots | 4 |
| 7 | 3 × 6 | 3 | Locked ring | 3 |
| 8 | 3 × 8 | 4 | | 5 |
| 9 | 3 × 6 | 3 | Linked rings | 3 |
| 10 | 3 × 8 | 4 | | 4 |
| 11 | 4 × 6 | 3 | Fourth ring | 5 |
| 12 | 4 × 8 | 4 | | 7 |
| 13 | 4 × 8 | 4 | Lock + link together | 6 |
| 14 | 4 × 8 | 4 (+1 repeated colour) | | 6 |
| 15 | 4 × 8 | 5 | Lock + link | 7 |

Levels come from `prototypes/ring-twist/levelgen.py`: random tile placement per ring (linked rings share a shifted pattern so they can line up), rejected if a line is already full at the start, then an exact breadth-first solver finds par; a level is kept only if par falls in the ramp's range.

## Money (later, not in the prototype)
Same as our other games: interstitial only **between** levels (after some wins, never during a level), small banner below the board, optional rewarded video for a hint ("show the next best twist"). Never a twist limit, lives or paywall.

## Risks and honest notes
- **Not a new mechanic.** Several "Rotate the Rings" / "Rotate Rings - Circle Puzzle" apps exist. Our angle is clarity: whole-line clears, a par solver, shapes for colour-blind players, no fail state. We must not copy any of their names, icons or looks.
- **Name:** "Ringtwist: IQ Logic Puzzle" exists on the App Store, so "Ring Twist" stays a working title only. Pick a new store name before any public step (Maya checks Play search, CEO approves).
- **Depth:** with free rotation every level is always solvable; the puzzle is doing it in par. If the CEO finds it too easy, the levers are locked/linked rings earlier and 8-slot boards sooner.
- **Gold linked rings vs yellow tiles:** readable in testing thanks to the white shapes and slot gaps; re-check on a real phone in sunlight.

## Prototype
- Code: `prototypes/ring-twist/` (`game.html` + `levels.json` → `python3 -I build.py` → `index.html`, one self-contained page, no ads, no network calls).
- QA: `qa/ring_twist_proto.py` plays all 15 levels to the win card with real drags at 360x740 and 412x915, checks par = solver, tap, undo, locked ring, no JS errors, no overflow (46/46 on 29 Nov).
- Shared with the CEO as a private Claude artifact (29 Nov): https://claude.ai/artifact/NEj4UVFudXPqgzGV8DPgVA. Decision: Approve / Not now / Reply.
