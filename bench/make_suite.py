"""Build a benchmark suite shaped like the hidden tests (build time only).

Every test is one file of boards: a batch as the rules describe, with boards of
a chosen optimal length. Boards are found by walking the blank at random and
keeping the walk only when a search says the optimal length is the one wanted.

Usage: python3.13 bench/make_suite.py [out_dir]
"""

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from search import solve
from tables import GOAL_BOARD, MOVES_FROM, OPPOSITE


def walk(length, rng):
    board = list(GOAL_BOARD)
    blank = 15
    last = -1
    for _ in range(length):
        options = [(m, nxt) for nxt, m, _ in MOVES_FROM[blank] if m != last]
        move, nxt = rng.choice(options)
        board[blank], board[nxt] = board[nxt], board[blank]
        blank = nxt
        last = OPPOSITE[move]
    return board


def board_of_length(want, rng, tries=400):
    for _ in range(tries):
        board = walk(rng.randint(want, want + 10), rng)
        if len(solve(board)) == want:
            return board
    raise RuntimeError("no board of length %d found" % want)


def batch(lengths, rng, tries=400):
    return [board_of_length(n, rng, tries) for n in lengths]


def main():
    out_dir = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "suite")
    os.makedirs(out_dir, exist_ok=True)
    rng = random.Random(20261211)

    tests = {}
    tests["h01"] = batch([rng.randint(14, 22) for _ in range(52)] + [28, 29, 30, 30], rng)
    tests["h02"] = batch([rng.randint(20, 25) for _ in range(16)], rng)
    tests["h03"] = batch([rng.randint(12, 22) for _ in range(62)], rng)
    tests["h04"] = batch([30], rng)
    tests["h05"] = batch([rng.randint(25, 28) for _ in range(5)], rng)
    tests["h06"] = batch([rng.randint(20, 24) for _ in range(18)], rng)
    tests["h07"] = batch([rng.randint(12, 20) for _ in range(64)], rng)
    tests["h08"] = batch([rng.randint(5, 27) for _ in range(12)], rng)
    tests["h09"] = batch([rng.randint(10, 18) for _ in range(40)], rng)
    tests["h10"] = batch([rng.randint(16, 22) for _ in range(48)], rng)

    for name, boards in tests.items():
        with open(os.path.join(out_dir, name + ".in"), "w") as handle:
            for board in boards:
                handle.write(" ".join(str(v) for v in board) + "\n")
    print("wrote %d tests to %s" % (len(tests), out_dir))


if __name__ == "__main__":
    main()
