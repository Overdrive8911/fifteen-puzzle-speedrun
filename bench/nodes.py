"""In-process cost of the search: nodes and CPU time per test, no startup.

Startup is the same for every entry and the grader takes the do-nothing control
off every result, so what decides the ranking is this: the search itself.

Usage: python3.13 bench/nodes.py [suite_dir]
"""

import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from search import solve  # noqa: E402


def main():
    suite = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "suite")
    names = sorted(os.listdir(suite))
    total_cpu = 0.0
    total_nodes = 0
    for name in names:
        if not name.endswith(".in"):
            continue
        with open(os.path.join(suite, name)) as handle:
            boards = [list(map(int, line.split())) for line in handle if line.strip()]
        counter = [0]
        start = time.process_time()
        for board in boards:
            solve(board, counter)
        used = time.process_time() - start
        total_cpu += used
        total_nodes += counter[0]
        print("%-10s boards %2d  nodes %7d  cpu %6.2f ms  %.2f us/node"
              % (name[:-3], len(boards), counter[0], used * 1000.0,
                 1e6 * used / max(1, counter[0])))
    print("TOTAL nodes %d  cpu %.2f ms" % (total_nodes, total_cpu * 1000.0))


if __name__ == "__main__":
    main()
