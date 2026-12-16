"""Compare the team's algorithms on the same processes.

Example:  python compare.py --file data/test1_classic.csv --cs 1
"""
import argparse

from common import CS
from mlfq import mlfq
from module1_fcfs_sjf import _finish, _merge, print_comparison, run_all
from process_loader import load_processes


def mlfq_result(procs, quanta, cost):
    """Run MLFQ and convert it to the same result format as Module 1."""
    timeline, _, _ = mlfq(procs, quanta, switch_cost=cost)
    # Switching time is not useful work, so count it like idle time
    gantt = _merge([("IDLE" if name == CS else name, start, end)
                    for name, start, end, _ in timeline])
    return _finish(f"MLFQ cs={cost}", procs, gantt)


def main():
    ap = argparse.ArgumentParser(description="Compare scheduling algorithms")
    ap.add_argument("--file", default="processes.csv")
    ap.add_argument("--quanta", default="2,4,8", help="MLFQ time quanta")
    ap.add_argument("--cs", type=int, default=1, help="MLFQ switch cost")
    args = ap.parse_args()

    procs = load_processes(args.file)
    quanta = tuple(int(q) for q in args.quanta.split(","))

    results = run_all(procs)                  # FCFS, SJF, SRTF (no switch cost)
    results.append(mlfq_result(procs, quanta, 0))
    if args.cs:
        results.append(mlfq_result(procs, quanta, args.cs))
    print_comparison(results)


if __name__ == "__main__":
    main()