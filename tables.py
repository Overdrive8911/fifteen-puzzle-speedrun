"""Static tables for the 4x4 15-puzzle.

Cell numbering is row-major: cell 0 is the top-left, cell 15 the bottom-right.
The goal board is 1..15 followed by the blank, so tile ``t`` (1..15) belongs on
cell ``t - 1`` and the blank belongs on cell 15.

Everything here is built once at import time and never changes afterwards: the
manhattan distance of every tile for every cell, and for every cell the moves
the blank can make, in the canonical order D, L, R, U.
"""

#: Canonical move order. ``MOVES[i]`` is the letter for move index ``i``.
MOVES = "DLRU"

#: Index of the opposite move: D<->U, L<->R.
OPPOSITE = (3, 2, 1, 0)

#: Goal cell of every tile; the blank (tile 0) belongs on cell 15.
GOAL_CELL = [15] + [t - 1 for t in range(1, 16)]
GOAL_ROW = [c >> 2 for c in GOAL_CELL]
GOAL_COL = [c & 3 for c in GOAL_CELL]

#: Manhattan distance, indexed ``(tile << 4) | cell``.
MANHATTAN = [0] * 256
for _c in range(16):
    for _t in range(16):
        MANHATTAN[(_t << 4) | _c] = abs((_c >> 2) - GOAL_ROW[_t]) + abs((_c & 3) - GOAL_COL[_t])
del _c, _t

#: ``MOVES_FROM[cell]`` holds ``(next_cell, move_index, opposite_index)`` for
#: every move the blank can make from ``cell``, in canonical order.
MOVES_FROM = []
for _cell in range(16):
    _row, _col = _cell >> 2, _cell & 3
    _moves = []
    if _row < 3:
        _moves.append((_cell + 4, 0, 3))
    if _col > 0:
        _moves.append((_cell - 1, 1, 2))
    if _col < 3:
        _moves.append((_cell + 1, 2, 1))
    if _row > 0:
        _moves.append((_cell - 4, 3, 0))
    MOVES_FROM.append(tuple(_moves))
del _cell, _row, _col, _moves

GOAL_BOARD = tuple(list(range(1, 16)) + [0])
