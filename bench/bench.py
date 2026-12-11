"""CPU-time benchmark, measured the way the grader measures it.

Each case runs ``main.py`` as a separate process; the parent reads
``resource.getrusage(RUSAGE_CHILDREN)`` before and after each run and takes the
user plus system time. A do-nothing program is timed beside it, and the median
null-entry time is taken off every case, as the grader does. The reported
figure is the trimmed mean over the timed runs.

Usage: python3.13 bench/bench.py [runs] [case_dir]
"""

import os
import resource
import shutil
import statistics
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

NULL_ENTRY = "import os\nos._exit(0)\n"


def child_cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def run_once(entry, in_dir, out_dir, python):
    start = child_cpu()
    subprocess.run([python, entry, "--input", in_dir, "--output", out_dir],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
    return (child_cpu() - start) * 1000.0


def prepare(case_files, work):
    cases = []
    for path in case_files:
        name = os.path.basename(path)
        in_dir = os.path.join(work, name, "in")
        out_dir = os.path.join(work, name, "out")
        os.makedirs(in_dir)
        os.makedirs(out_dir)
        shutil.copy(path, in_dir)
        cases.append((name, in_dir, out_dir))
    return cases


def trimmed_mean(values):
    values = sorted(values)
    if len(values) >= 6:
        values = values[1:-1]
    return sum(values) / len(values)


def main():
    runs = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    source = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "suite")
    python = sys.executable
    work = tempfile.mkdtemp(prefix="bench-")

    inputs = sorted(os.path.join(source, f) for f in os.listdir(source)
                    if f.endswith(".in"))
    cases = prepare(inputs, work)

    null_entry = os.path.join(work, "null.py")
    with open(null_entry, "w") as handle:
        handle.write(NULL_ENTRY)

    null_times = [run_once(null_entry, cases[0][1], cases[0][2], python)
                  for _ in range(runs)]
    null_median = statistics.median(null_times)

    entry = os.path.join(ROOT, "main.py")
    print("null entry (do-nothing) median: %.2f ms over %d runs"
          % (null_median, len(null_times)))
    total = 0.0
    for name, in_dir, out_dir in cases:
        times = [run_once(entry, in_dir, out_dir, python) for _ in range(runs)]
        net = trimmed_mean(times) - null_median
        total += net
        print("%-10s net %6.2f ms   (trimmed %.2f, median %.2f, min %.2f)"
              % (name[:-3], net, trimmed_mean(times), statistics.median(times),
                 min(times)))
    print("total net CPU over %d cases: %.2f ms" % (len(cases), total))

    shutil.rmtree(work)


if __name__ == "__main__":
    main()
