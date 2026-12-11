"""Entry point: read the board batch, solve every board, write the answers.

The grader runs this file with Python 3.13. It reads ``/input/<id>.in`` and
writes ``/output/<id>.out``: one line per board, in input order, holding the
canonical shortest move string (D, L, R, U), empty for a solved board.

For local runs ``--input DIR --output DIR`` overrides those paths.
"""

import os
import sys

# The grader runs ``python3 -P -s``, which keeps the script's folder off the
# import path, so the solver's modules are added here.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from search import solve


def read_boards(path):
    with open(path, "rb") as handle:
        data = handle.read()
    values = [int(token) for token in data.split()]
    return [values[i:i + 16] for i in range(0, len(values), 16)]


def main(argv):
    # In the grader's container the two folders are mounted at /input and
    # /output. A sandbox outside a container names them in the environment.
    in_path = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_path = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    for i, arg in enumerate(argv):
        if arg == "--input" and i + 1 < len(argv):
            in_path = argv[i + 1]
        elif arg == "--output" and i + 1 < len(argv):
            out_path = argv[i + 1]

    name = next(entry for entry in os.listdir(in_path) if entry.endswith(".in"))
    boards = read_boards(os.path.join(in_path, name))

    cache = {}
    lines = []
    for board in boards:
        k = tuple(board)
        answer = cache.get(k)
        if answer is None:
            answer = solve(board)
            cache[k] = answer
        lines.append(answer)

    with open(os.path.join(out_path, name[:-3] + ".out"), "w") as handle:
        handle.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    main(sys.argv[1:])
    # Skip interpreter teardown: no work is left, and it is billed to us.
    os._exit(0)
