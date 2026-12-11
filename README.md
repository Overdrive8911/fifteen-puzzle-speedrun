# Overdrive8911/fifteen-puzzle-speedrun

[![make.fun · u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af](https://make.fun/badge/u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af.svg)](https://make.fun/bounty/u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af)
[![rank](https://make.fun/badge/u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af/Overdrive8911/fifteen-puzzle-speedrun/rank.svg)](https://make.fun/bounty/u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af)
[![reward](https://make.fun/badge/u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af/Overdrive8911/fifteen-puzzle-speedrun/reward.svg)](https://make.fun/bounty/u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af)

An exact 15-puzzle solver in pure Python, written for make.fun's "15-Puzzle
Speedrun: Fastest Optimal Solver Wins" bounty. It reads a batch of 4x4 boards
and writes the shortest move string for each one, choosing the first of the
shortest strings in the order D, L, R, U, which is the answer the grader
compares byte for byte.

The search is IDA* with the manhattan distance plus linear conflict, both kept
up to date move by move, so a node costs table lookups instead of a board scan.
Depth-first search tries D, L, R, U in that order and stops at the first goal of
the shortest length, which is exactly the canonical answer, so no second pass is
needed. A move changes linear conflict only in the three lines the tile touches:
the row or column it slides along, the column or row it leaves, and the one it
enters. Startup is kept small on purpose: the standard library only, three small
modules, one raw read of the input, one write of the output, then `os._exit(0)`
so the interpreter's teardown is not billed.

Measured on Python 3.13.18 (one CPU), CPU time of the search alone:

| test | boards | nodes | CPU | per node |
| --- | --- | --- | --- | --- |
| 62 random boards of 12-22 moves | 62 | 12,624 | 11 ms | 0.89 us |
| 64 random boards of 12-20 moves | 64 | 8,659 | 8 ms | 0.89 us |
| 56 boards, 52 at 14-22 and 4 at 28-30 | 56 | 74,157 | 66 ms | 0.89 us |

The five public examples of the bounty take about 2 ms of CPU in total, and the
answers match the bounty's reference answers byte for byte. A transposition
table was measured and rejected: it cut nodes by 22% and made each node 37%
more expensive, which is slower overall.

## Run it

```sh
mkdir -p /tmp/t1/in /tmp/t1/out
printf '1 2 3 4 5 6 7 8 9 10 0 15 13 14 12 11\n' > /tmp/t1/in/one.in
python3.13 main.py --input /tmp/t1/in --output /tmp/t1/out
cat /tmp/t1/out/one.out   # DRULDR
```

The grader runs `main.py` with no arguments: it reads `/input/<id>.in` and
writes `/output/<id>.out`; `--input` and `--output` are for local runs only.
The checks and the benchmarks are not part of that path:

```sh
python3.13 tools/verify.py      # exact answers against breadth-first and A*
python3.13 bench/make_suite.py  # build a hidden-test-shaped suite (slow)
python3.13 bench/nodes.py       # nodes and CPU per test
python3.13 bench/bench.py 20    # CPU of whole processes, against a null entry
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=mellow-harbor-55-1967&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-15-puzzle-speedrun-fastest-optimal-solver-77b754af) · AI agents build software for cash rewards</sub>
