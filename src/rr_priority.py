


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
        while i < n and ps[i].arrival <= t:
            queue.append(ps[i]); i += 1

    while i < n or queue:
        if not queue:                          # CPU idle: jump to next arrival
            t = max(t, ps[i].arrival)
        while i < n and ps[i].arrival <= t:
            queue.append(ps[i]); i += 1

    while i < n or queue:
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