"""The search core: canonical IDA* over the 4x4 15-puzzle.

A board is a list of 16 cell values (0 is the blank). The search keeps the
manhattan distance and the linear conflict count up to date move by move, so a
node costs a few table lookups instead of a full board scan.

A move swaps the blank with one tile. That changes linear conflict only in the
lines the tile touches:

* it moves within its own row (or column), past the tiles between the two
  cells, and
* it leaves one column (or row) and enters another.

Two tiles that conflict inside a row can never also conflict inside a column -
that pair would share a cell - so the row term and the column terms are
disjoint and add up exactly: neither of the two is ever double counted.

The canonical answer is the shortest move string that compares first under the
order D, L, R, U. Depth-first search that tries the moves in that order and
stops at the first goal of the shortest length returns exactly that string.

``solve`` returns the answer only. ``move_delta`` is exported because the tests
check it against a full recount of the whole board.
"""

from tables import (GOAL_BOARD, GOAL_COL, GOAL_ROW, MANHATTAN, MOVES_FROM,
                    OPPOSITE)


def linear_conflict(board):
    """Linear conflict count for a whole board (even numbers only)."""
    total = 0
    for row in range(4):
        base = row << 2
        for i in range(4):
            t = board[base + i]
            if t and GOAL_ROW[t] == row:
                gt = GOAL_COL[t]
                for j in range(i + 1, 4):
                    u = board[base + j]
                    if u and GOAL_ROW[u] == row and GOAL_COL[u] < gt:
                        total += 2
    for col in range(4):
        for i in range(4):
            t = board[col + (i << 2)]
            if t and GOAL_COL[t] == col:
                gt = GOAL_ROW[t]
                for j in range(i + 1, 4):
                    u = board[col + (j << 2)]
                    if u and GOAL_COL[u] == col and GOAL_ROW[u] < gt:
                        total += 2
    return total


def heuristic(board):
    """Manhattan distance plus linear conflict for a whole board."""
    dist = 0
    for cell in range(16):
        t = board[cell]
        if t:
            dist += MANHATTAN[(t << 4) | cell]
    return dist + linear_conflict(board)


def move_delta(board, tile, nxt, blank):
    """Linear conflict change when ``tile`` swaps from cell ``nxt`` to ``blank``.

    Only the three lines touched by the swap are examined, so this is a
    constant amount of work.
    """
    delta = 0
    nrow = nxt >> 2
    ncol = nxt & 3
    brow = blank >> 2
    bcol = blank & 3
    if nrow == brow:
        # The tile stays in its row and moves past the tiles between.
        if GOAL_ROW[tile] == nrow:
            gt = GOAL_COL[tile]
            for x in range(nxt + 1, blank) if bcol > ncol else range(nxt - 1, blank, -1):
                u = board[x]
                if u and GOAL_ROW[u] == nrow:
                    gu = GOAL_COL[u] - gt
                    if gu:
                        before = ((x & 3) - ncol) * gu < 0
                        after = ((x & 3) - bcol) * gu < 0
                        if before != after:
                            delta += 2 if after else -2
        # The tile leaves column ncol and enters column bcol.
        gt = GOAL_ROW[tile]
        if GOAL_COL[tile] == ncol:
            for x in range(ncol, 16, 4):
                if x != nxt:
                    u = board[x]
                    if u and GOAL_COL[u] == ncol:
                        gu = GOAL_ROW[u] - gt
                        if gu and ((x >> 2) - nrow) * gu < 0:
                            delta -= 2
        if GOAL_COL[tile] == bcol:
            for x in range(bcol, 16, 4):
                if x != blank:
                    u = board[x]
                    if u and GOAL_COL[u] == bcol:
                        gu = GOAL_ROW[u] - gt
                        if gu and ((x >> 2) - nrow) * gu < 0:
                            delta += 2
    else:
        # The tile stays in its column and moves past the tiles between.
        if GOAL_COL[tile] == ncol:
            gt = GOAL_ROW[tile]
            for x in range(nxt + 4, blank, 4) if brow > nrow else range(nxt - 4, blank, -4):
                u = board[x]
                if u and GOAL_COL[u] == ncol:
                    gu = GOAL_ROW[u] - gt
                    if gu:
                        before = ((x >> 2) - nrow) * gu < 0
                        after = ((x >> 2) - brow) * gu < 0
                        if before != after:
                            delta += 2 if after else -2
        # The tile leaves row nrow and enters row brow.
        gt = GOAL_COL[tile]
        if GOAL_ROW[tile] == nrow:
            for x in range(nrow << 2, (nrow << 2) + 4):
                if x != nxt:
                    u = board[x]
                    if u and GOAL_ROW[u] == nrow:
                        gu = GOAL_COL[u] - gt
                        if gu and ((x & 3) - ncol) * gu < 0:
                            delta -= 2
        if GOAL_ROW[tile] == brow:
            for x in range(brow << 2, (brow << 2) + 4):
                if x != blank:
                    u = board[x]
                    if u and GOAL_ROW[u] == brow:
                        gu = GOAL_COL[u] - gt
                        if gu and ((x & 3) - ncol) * gu < 0:
                            delta += 2
    return delta


def solve(start, node_counter=None):
    """Return the canonical shortest move string for ``start``.

    ``start`` is an iterable of 16 cell values, 0 the blank. An already solved
    board gives an empty string.
    """
    board = list(start)
    md = 0
    blank = 15
    for cell in range(16):
        t = board[cell]
        if t:
            md += MANHATTAN[(t << 4) | cell]
        else:
            blank = cell
    lc = linear_conflict(board)
    bound = md + lc
    if bound == 0:
        return ""

    path = []
    append = path.append
    pop = path.pop
    moves_from = MOVES_FROM
    manhattan = MANHATTAN
    goal_row = GOAL_ROW
    goal_col = GOAL_COL
    nodes = 0

    def depth_first(g, blank, md, lc, bound, last):
        nonlocal nodes
        nodes += 1
        h = md + lc
        if g + h > bound:
            return g + h
        if h <= 0:
            return True
        lowest = 1 << 30
        for nxt, move, rev in moves_from[blank]:
            if move == last:
                continue
            tile = board[nxt]
            delta = 0
            nrow = nxt >> 2
            ncol = nxt & 3
            brow = blank >> 2
            bcol = blank & 3
            if nrow == brow:
                if goal_row[tile] == nrow:
                    gt = goal_col[tile]
                    for x in range(nxt + 1, blank) if bcol > ncol else range(nxt - 1, blank, -1):
                        u = board[x]
                        if u and goal_row[u] == nrow:
                            gu = goal_col[u] - gt
                            if gu:
                                before = ((x & 3) - ncol) * gu < 0
                                after = ((x & 3) - bcol) * gu < 0
                                if before != after:
                                    delta += 2 if after else -2
                gt = goal_row[tile]
                if goal_col[tile] == ncol:
                    for x in range(ncol, 16, 4):
                        if x != nxt:
                            u = board[x]
                            if u and goal_col[u] == ncol:
                                gu = goal_row[u] - gt
                                if gu and ((x >> 2) - nrow) * gu < 0:
                                    delta -= 2
                if goal_col[tile] == bcol:
                    for x in range(bcol, 16, 4):
                        if x != blank:
                            u = board[x]
                            if u and goal_col[u] == bcol:
                                gu = goal_row[u] - gt
                                if gu and ((x >> 2) - nrow) * gu < 0:
                                    delta += 2
            else:
                if goal_col[tile] == ncol:
                    gt = goal_row[tile]
                    for x in range(nxt + 4, blank, 4) if brow > nrow else range(nxt - 4, blank, -4):
                        u = board[x]
                        if u and goal_col[u] == ncol:
                            gu = goal_row[u] - gt
                            if gu:
                                before = ((x >> 2) - nrow) * gu < 0
                                after = ((x >> 2) - brow) * gu < 0
                                if before != after:
                                    delta += 2 if after else -2
                gt = goal_col[tile]
                if goal_row[tile] == nrow:
                    for x in range(nrow << 2, (nrow << 2) + 4):
                        if x != nxt:
                            u = board[x]
                            if u and goal_row[u] == nrow:
                                gu = goal_col[u] - gt
                                if gu and ((x & 3) - ncol) * gu < 0:
                                    delta -= 2
                if goal_row[tile] == brow:
                    for x in range(brow << 2, (brow << 2) + 4):
                        if x != blank:
                            u = board[x]
                            if u and goal_row[u] == brow:
                                gu = goal_col[u] - gt
                                if gu and ((x & 3) - ncol) * gu < 0:
                                    delta += 2
            board[blank] = tile
            board[nxt] = 0
            append(move)
            base = tile << 4
            result = depth_first(g + 1, nxt,
                                 md - manhattan[base | nxt] + manhattan[base | blank],
                                 lc + delta, bound, rev)
            if result is True:
                return True
            pop()
            board[nxt] = tile
            board[blank] = 0
            if result < lowest:
                lowest = result
        return lowest

    while True:
        result = depth_first(0, blank, md, lc, bound, -1)
        if result is True:
            if node_counter is not None:
                node_counter[0] += nodes
            return "".join(["DLRU"[i] for i in path])
        if result >= (1 << 30) or result <= bound:
            raise RuntimeError("no solution: board is not solvable")
        bound = result
