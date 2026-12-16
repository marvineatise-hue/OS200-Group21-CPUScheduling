"""Command-line runner.  Example:  python run_mlfq.py --cs 1 --quanta 2,4,8"""
import argparse
import csv

from common import Process, gantt
from mlfq import mlfq

SAMPLE = [Process("P1", 0, 8), Process("P2", 1, 4),
          Process("P3", 2, 9), Process("P4", 3, 5)]


def load(path):
    with open(path, newline="") as f:
        return [Process(r["pid"].strip(), int(r["arrival"]), int(r["burst"]))
                for r in csv.DictReader(f)]


def main():
    ap = argparse.ArgumentParser(description="MLFQ scheduling simulator")
    ap.add_argument("--file", help="CSV with columns pid,arrival,burst")
    ap.add_argument("--quanta", default="2,4,8", help="one per queue, e.g. 2,4,8")
    ap.add_argument("--cs", type=int, default=1, help="context-switch cost")
    ap.add_argument("--boost", type=int, default=0, help="boost period, 0 = off")
    args = ap.parse_args()

    try:
        processes = load(args.file) if args.file else SAMPLE
        quanta = tuple(int(q) for q in args.quanta.split(","))
        timeline, rows, s = mlfq(processes, quanta, args.cs, args.boost)
    except (ValueError, KeyError, OSError) as e:
        ap.error(str(e))

    print(f"MLFQ  quanta={quanta}  switch cost={args.cs}  boost={args.boost}\n")
    print(gantt(timeline))
    cols = ["pid", "arrival", "burst", "completion", "turnaround",
            "waiting", "response"]
    print("\n" + "".join(c.ljust(12) for c in cols))
    for r in rows:
        print("".join(str(r[c]).ljust(12) for c in cols))
    print(f"\nAverage waiting:    {s['avg_waiting']:.2f}")
    print(f"Average turnaround: {s['avg_turnaround']:.2f}")
    print(f"Average response:   {s['avg_response']:.2f}")
    print(f"Context switches:   {s['context_switches']} "
          f"({s['switch_time']} time units lost)")
    print(f"CPU utilization:    {s['cpu_utilization']:.1f}%")
    print(f"Throughput:         {s['throughput']:.3f} processes/unit")

    print("\nEffect of context-switch cost (same processes)")
    print("cost  avg_wait  avg_turnaround  lost_time  utilization")
    for cost in (0, 1, 2, 3):
        x = mlfq(processes, quanta, cost, args.boost)[2]
        print(f"{cost:<6}{x['avg_waiting']:<10.2f}{x['avg_turnaround']:<16.2f}"
              f"{x['switch_time']:<11}{x['cpu_utilization']:.1f}%")


if __name__ == "__main__":
    main()
