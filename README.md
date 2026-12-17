# Fastest Python 3.13 Maze Shortest-Path Solver

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

`main.py` reads the one file in `/input` (or `$MAKEFUN_INPUT_DIR`), solves
every maze in it, and writes one answer line per maze to `/output`
(or `$MAKEFUN_OUTPUT_DIR`): the number of moves in a shortest S-to-E
path, or -1 when E is unreachable. Standard library only, one import
(`os`), no arguments.

Three searches, picked per maze from its size, wall share and shape:

- Bit-set BFS for open, random-wall and lattice grids. The maze text
  becomes one Python integer, one bit per byte, newline bytes acting as
  the wall column. Each BFS level is four shifts and a mask over that
  integer, so a 550x550 open grid (1,098 levels) solves in about 50 ms
  locally instead of the roughly 107 ms a per-cell queue needs. When S
  sits in the second half of the text the maze is mirrored first, so
  the remaining-cells integer shrinks as the search advances.
- Per-cell level BFS for perfect mazes, serpentines and dense walls,
  where the path runs to tens of thousands of levels and the frontier
  stays a few cells wide. The grid is a flat `bytearray`; visited cells
  are overwritten with `#`, and a padding row of walls absorbs moves
  off the top and left edges, so the inner loop has no bounds checks.
  A 551x551 perfect maze with a 36,808-move answer takes about 42 ms
  locally; the bit-set search needs over a second on it.
- Bidirectional BFS for looped mazes. The per-cell search probes its
  own frontier at level 64: a frontier of 16 or more cells on a large
  maze means loops and a wide front, so it restarts from both ends,
  expanding the smaller frontier. On the practice test's 573x285
  looped maze that cuts about 26 ms to about 19 ms locally.

The bit-set search also bails out to per-cell BFS if it runs far past
the Manhattan distance with a frontier under 48 cells, which is the
signature of a long narrow corridor it misjudged. Adjacent S/E and a
walled-in S or E answer immediately without a search.

Checked against a naive deque BFS on 3,910 random small mazes (wall
shares 0 to 65%, sizes down to 1x2 and 2x1) plus open, random-wall,
perfect, serpentine and lattice mazes up to 201x201, with no
mismatches, and against all three public examples from the kit
(answers 2/-1/6, the 16 edge mazes, and the practice test's
-1/37/-1/5170/521/1341). Local timings above are from the build
machine under Python 3.12 and only chose between variants; they say
nothing about the board.

<!-- Referral code e576rhpe from Make.fun profile (@genkko-pro), verified Dec 8. -->
<sub>Entered on [make.fun](https://make.fun/?ref=e576rhpe&utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
