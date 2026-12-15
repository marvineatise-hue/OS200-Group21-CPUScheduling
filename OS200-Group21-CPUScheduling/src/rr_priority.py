


"""
Module 2: Round Robin (settable quantum) and Priority scheduling with aging.
Module owner: Hilary Gabriela Tagoe (225CS02000234)

Conventions:
- Lower priority number = higher priority (0 is the highest).
- Priority scheduling here is PREEMPTIVE and simulated one time unit per tick.
- Aging: every `aging_interval` time units a process waits in the ready queue,
  its priority number drops by 1 (never below 0). aging_interval=0 turns aging off.
- Round Robin: processes that arrive during a time slice join the queue
  BEFORE the preempted process is put back.
"""
from collections import deque
from dataclasses import dataclass, field


@dataclass
class Process:
    pid: str
    arrival: int
    burst: int
    priority: int = 0
    remaining: int = field(init=False)
    completion: int = field(init=False, default=-1)
    first_run: int = field(init=False, default=-1)

    def __post_init__(self):
        self.remaining = self.burst






def _clone(procs):
    """Fresh copies so each algorithm runs on identical, untouched input."""
    return sorted((Process(p.pid, p.arrival, p.burst, p.priority) for p in procs),
                  key=lambda p: (p.arrival, p.pid))


def _merge(gantt):
    """Merge back-to-back segments of the same process: (A,0,1),(A,1,2) -> (A,0,2)."""
    merged = []
    for pid, s, e in gantt:
        if merged and merged[-1][0] == pid and merged[-1][2] == s:
            merged[-1] = (pid, merged[-1][1], e)
        else:
            merged.append((pid, s, e))
    return merged




def round_robin(procs, quantum):
    """Returns (gantt, finished_processes)."""
    if quantum <= 0:
        raise ValueError("quantum must be a positive integer")
    ps = _clone(procs)
    n, i, t = len(ps), 0, 0
    queue, gantt = deque(), []

    while i < n or queue:
        if not queue:                          # CPU idle: jump to next arrival
            t = max(t, ps[i].arrival)
        while i < n and ps[i].arrival <= t:
            queue.append(ps[i]); i += 1
        p = queue.popleft()
        if p.first_run < 0:
            p.first_run = t
        run = min(quantum, p.remaining)
        gantt.append((p.pid, t, t + run))
        t += run
        p.remaining -= run
        while i < n and ps[i].arrival <= t:    # new arrivals first...
            queue.append(ps[i]); i += 1
        if p.remaining > 0:
            queue.append(p)                    # ...then the preempted process
        else:
            p.completion = t
    return _merge(gantt), ps


def metrics(finished, gantt):
    """Per-process and average metrics for the comparison table."""
    rows = []
    for p in sorted(finished, key=lambda p: p.pid):
        tat = p.completion - p.arrival
        rows.append({"pid": p.pid, "completion": p.completion,
                     "turnaround": tat, "waiting": tat - p.burst,
                     "response": p.first_run - p.arrival})
    k = len(rows)
    return {
        "per_process": rows,
        "avg_waiting": sum(r["waiting"] for r in rows) / k,
        "avg_turnaround": sum(r["turnaround"] for r in rows) / k,
        "avg_response": sum(r["response"] for r in rows) / k,
        "context_switches": max(0, len(gantt) - 1),
    }



def priority_aging(procs, aging_interval=5):
    """Preemptive priority scheduling, one time unit per tick.
    Returns (gantt, finished_processes)."""
    if aging_interval < 0:
        raise ValueError("aging_interval must be >= 0")
    ps = _clone(procs)
    n, i, t, done = len(ps), 0, 0, 0
    eff = {p.pid: p.priority for p in ps}      # effective (aged) priority
    waited = {p.pid: 0 for p in ps}            # ticks waited since last aged or run
    ready, gantt = [], []

    while done < n:
        while i < n and ps[i].arrival <= t:
            ready.append(ps[i]); i += 1
        if not ready:                          # CPU idle: jump to next arrival
            t = ps[i].arrival
            continue
        cur = min(ready, key=lambda p: (eff[p.pid], p.arrival, p.pid))
        if cur.first_run < 0:
            cur.first_run = t
        gantt.append((cur.pid, t, t + 1))
        cur.remaining -= 1
        t += 1
        waited[cur.pid] = 0
        for p in ready:                        # everyone else waited one tick
            if p is cur:
                continue
            waited[p.pid] += 1
            if aging_interval > 0 and waited[p.pid] >= aging_interval:
                eff[p.pid] = max(0, eff[p.pid] - 1)
                waited[p.pid] = 0
        if cur.remaining == 0:
            cur.completion = t
            ready.remove(cur)
            done += 1
    return _merge(gantt), ps

    

def print_gantt(gantt):
    print(" ".join(f"[{pid} {s}-{e}]" for pid, s, e in gantt))


def plot_gantt(gantt, title="Gantt chart"):
    import matplotlib.pyplot as plt
    pids = sorted({g[0] for g in gantt})
    fig, ax = plt.subplots(figsize=(9, 2 + 0.4 * len(pids)))
    for pid, s, e in gantt:
        ax.broken_barh([(s, e - s)], (pids.index(pid) - 0.4, 0.8))
    ax.set_yticks(range(len(pids)))
    ax.set_yticklabels(pids)
    ax.set_xlabel("Time")
    ax.set_title(title)
    ax.grid(axis="x", alpha=0.3)
    return fig


def print_gantt(gantt):
    print(" ".join(f"[{pid} {s}-{e}]" for pid, s, e in gantt))


def plot_gantt(gantt, title="Gantt chart"):
    import matplotlib.pyplot as plt
    pids = sorted({g[0] for g in gantt})
    fig, ax = plt.subplots(figsize=(9, 2 + 0.4 * len(pids)))
    for pid, s, e in gantt:
        ax.broken_barh([(s, e - s)], (pids.index(pid) - 0.4, 0.8))
    ax.set_yticks(range(len(pids)))
    ax.set_yticklabels(pids)
    ax.set_xlabel("Time")
    ax.set_title(title)
    ax.grid(axis="x", alpha=0.3)
    return fig


def load_processes(path):
    """Read a CSV with columns pid,arrival,burst,priority into Process objects."""
    import csv
    procs = []
    with open(path, newline="", encoding="utf-8-sig") as fh:
        for n, row in enumerate(csv.DictReader(fh), start=2):
            try:
                p = Process(row["pid"].strip(), int(row["arrival"]),
                            int(row["burst"]), int(row.get("priority") or 0))
            except (KeyError, ValueError) as exc:
                raise ValueError(f"{path}, line {n}: bad row {row}") from exc
            if p.burst <= 0 or p.arrival < 0:
                raise ValueError(f"{path}, line {n}: burst must be > 0 and arrival >= 0")
            procs.append(p)
    if not procs:
        raise ValueError(f"{path}: no processes found")
    if len({p.pid for p in procs}) != len(procs):
        raise ValueError(f"{path}: duplicate pid")
    return procs


def print_comparison(results):
    header = f"{'Algorithm':<30}{'Avg wait':>10}{'Avg TAT':>10}{'Avg resp':>10}{'Switches':>10}"
    print(header)
    print("-" * len(header))
    for name, m in results.items():
        print(f"{name:<30}{m['avg_waiting']:>10.2f}{m['avg_turnaround']:>10.2f}"
              f"{m['avg_response']:>10.2f}{m['context_switches']:>10d}")


def main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description="Round Robin vs Priority with aging")
    ap.add_argument("file", help="CSV with columns pid,arrival,burst,priority")
    ap.add_argument("--quantum", type=int, default=2, help="Round Robin time quantum")
    ap.add_argument("--aging", type=int, default=5, help="aging interval (0 = off)")
    ap.add_argument("--plot", action="store_true", help="save a Gantt PNG per algorithm")
    args = ap.parse_args(argv)

    procs = load_processes(args.file)
    runs = {
        f"Round Robin (q={args.quantum})": round_robin(procs, args.quantum),
        "Priority (no aging)": priority_aging(procs, 0),
        f"Priority (aging every {args.aging})": priority_aging(procs, args.aging),
    }
    results = {}
    for k, (name, (gantt, fin)) in enumerate(runs.items(), start=1):
        print(f"\n{name}")
        print_gantt(gantt)
        results[name] = metrics(fin, gantt)
        if args.plot:
            plot_gantt(gantt, name).savefig(f"gantt_{k}.png")
    print()
    print_comparison(results)


if __name__ == "__main__":
    main()
