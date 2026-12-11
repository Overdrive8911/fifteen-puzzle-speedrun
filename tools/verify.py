"""Correctness checks (not run by the grader).

1. Every shortest board (distance <= 6) matches a breadth-first reference,
   path for path, so the canonical rule is checked exactly.
2. Random boards are solved by two independent searches - this one and a plain
   A* with the manhattan distance - and the lengths must agree while every
   answer must be a valid path that ends on the goal.
"""

import sys
from collections import deque

sys.path.insert(0, ".")

from search import solve
from tables import GOAL_BOARD, MOVES_FROM, OPPOSITE


def bfs_reference(max_depth=6):
    dist = {GOAL_BOARD: 0}
    queue = deque([GOAL_BOARD])
    while queue:
        board = queue.popleft()
        d = dist[board]
        if d >= max_depth:
            continue
        blank = board.index(0)
        for nxt, _, _ in MOVES_FROM[blank]:
            child = list(board)
            child[blank], child[nxt] = child[nxt], child[blank]
            child = tuple(child)
            if child not in dist:
                dist[child] = d + 1
                queue.append(child)
    return dist


def canonical_by_reference(board, dist):
    """Walk from the board to the goal taking the first D,L,R,U move that keeps
    the exact remaining distance, using the breadth-first distances."""
    left = dist[board]
    out = []
    while left:
        blank = board.index(0)
        for nxt, move, _ in MOVES_FROM[blank]:
            child = list(board)
            child[blank], child[nxt] = child[nxt], child[blank]
            child = tuple(child)
            if dist.get(child) == left - 1:
                out.append("DLRU"[move])
                board = child
                left -= 1
                break
        else:
            raise AssertionError("reference walk stuck")
    return "".join(out)


def apply_path(board, text):
    board = list(board)
    blank = board.index(0)
    for ch in text:
        move = "DLRU".index(ch)
        for nxt, m, _ in MOVES_FROM[blank]:
            if m == move:
                board[blank], board[nxt] = board[nxt], board[blank]
                blank = nxt
                break
        else:
            raise AssertionError("illegal move %r" % ch)
    return tuple(board)


def manhattan(board):
    from tables import MANHATTAN

    total = 0
    for cell, t in enumerate(board):
        total += MANHATTAN[(t << 4) | cell]
    return total


def astar_length(board):
    """Independent shortest length: A* with the manhattan distance."""
    import heapq

    start = tuple(board)
    if start == GOAL_BOARD:
        return 0
    best = {start: 0}
    heap = [(manhattan(start), 0, start)]
    while heap:
        _, g, state = heapq.heappop(heap)
        if best.get(state, 1 << 30) < g:
            continue
        if state == GOAL_BOARD:
            return g
        blank = state.index(0)
        for nxt, _, _ in MOVES_FROM[blank]:
            child = list(state)
            child[blank], child[nxt] = child[nxt], child[blank]
            child = tuple(child)
            if best.get(child, 1 << 30) <= g + 1:
                continue
            best[child] = g + 1
            heapq.heappush(heap, (g + 1 + manhattan(child), g + 1, child))
    raise AssertionError("astar found nothing")


def random_boards(count, seed=12345):
    import random

    rng = random.Random(seed)
    out = []
    for _ in range(count):
        board = list(GOAL_BOARD)
        blank = 15
        last = -1
        for _ in range(rng.randint(4, 14)):
            options = [(m, nxt) for nxt, m, _ in MOVES_FROM[blank] if m != last]
            m, nxt = rng.choice(options)
            board[blank], board[nxt] = board[nxt], board[blank]
            blank = nxt
            last = OPPOSITE[m]
        out.append(board)
    return out


def main():
    failures = 0

    dist = bfs_reference(6)
    print("reference states at depth <= 6: %d" % len(dist))
    for board in dist:
        answer = solve(board)
        want = canonical_by_reference(board, dist)
        if answer != want:
            failures += 1
            print("MISMATCH", board, answer, want)
        if len(answer) != dist[board]:
            failures += 1
            print("LENGTH", board, answer, dist[board])
    print("checked %d short boards against breadth-first" % len(dist))

    boards = random_boards(24)
    for board in boards:
        answer = solve(board)
        if apply_path(board, answer) != GOAL_BOARD:
            failures += 1
            print("BAD PATH", board, answer)
        length = astar_length(board)
        if len(answer) != length:
            failures += 1
            print("NOT SHORTEST", board, answer, length)
    print("checked %d random boards against A*" % len(boards))

    if failures:
        print("FAILURES:", failures)
        return 1
    print("all checks pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
