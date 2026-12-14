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